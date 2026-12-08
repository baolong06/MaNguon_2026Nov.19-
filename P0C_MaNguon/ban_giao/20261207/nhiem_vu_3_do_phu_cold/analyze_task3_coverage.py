"""Item-category coverage of Natural/Cascade, T1/T2 min_count=5.

The source-compatible table preserves the frozen RR T1 snapshot. Sensitivity
tables instead rebuild RR snapshots at each branch's own cutoff, for both
past-only and future-fallback policies. No source module is modified.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import platform
import sys

import numpy as np
import pandas as pd


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--duckdb-packages', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(args.repo / 'P0C_MaNguon/code_C'))
    from p0c import coldcount, readers, tables
    from p0base import prep
    if args.duckdb_packages:
        sys.path.insert(0, str(args.duckdb_packages))
    import duckdb
    run = args.repo / 'execution_runs/20261129/P0C'
    raw_root = args.repo / 'P0C_MaNguon/code_C/data/raw'
    rr_stats = json.loads((run / 'rr/stats_rr.json').read_text(encoding='utf-8'))
    fixed_cutoff = int(rr_stats['t_cut'])
    properties = [raw_root / f'retailrocket/item_properties_part{i}.csv' for i in (1, 2)]
    raw_reference = json.loads((raw_root / '_provenance/full-dataset-verification.json').read_text(encoding='utf-8'))
    ref_hashes = {row['file']: row['sha256'] for row in raw_reference['raw_files']}
    inputs = []
    for path in [run / 'rr/stats_rr.json', raw_root / 'retailrocket/category_tree.csv',
                 raw_root / '_provenance/full-dataset-verification.json']:
        inputs.append(dict(path=str(path), sha256=sha(path), bytes=path.stat().st_size))
    for path in properties:
        digest = sha(path)
        assert digest == ref_hashes[path.name]
        inputs.append(dict(path=str(path), sha256=digest, bytes=path.stat().st_size))
    con = duckdb.connect()
    con.execute("SET memory_limit='384MB'")
    con.execute('SET threads=1')
    con.execute("""CREATE TABLE props AS SELECT timestamp,itemid,value
      FROM read_csv(?,header=true,columns={'timestamp':'BIGINT','itemid':'BIGINT','property':'VARCHAR','value':'VARCHAR'})
      WHERE property='categoryid'""", [[str(p) for p in properties]])
    prop_frame = con.execute("SELECT timestamp,itemid,'categoryid' AS property,value FROM props").df()
    tree = pd.read_csv(raw_root / 'retailrocket/category_tree.csv')
    tree_codes = set(tree['categoryid'].astype(str))
    output = []
    cases = []
    audits = []
    mappings = []
    checks = []

    def add_rows(dataset, tag, cutoff, map_cutoff, policy, mapping, groups, panel):
        for origin in ['natural', 'cascade']:
            ids = sorted(groups[origin])
            selected = mapping.reindex(ids)
            assert selected.notna().all(), (dataset, tag, policy)
            known = selected.ne('unknown')
            output.append(dict(dataset=dataset, order=tag, min_count=5, panel=panel, policy=policy,
                               branch_cutoff_ms=cutoff, metadata_cutoff_ms=map_cutoff,
                               group=origin, n_items=len(ids), n_known=int(known.sum()),
                               n_unknown=int((~known).sum()), n_categories=int(selected[known].nunique()),
                               coverage_pct=100.0 * float(known.mean()) if len(ids) else None,
                               status='defined' if ids else 'N/A_empty_group'))
            for item, category in selected.items():
                audits.append(dict(dataset=dataset, order=tag, policy=policy, panel=panel,
                                   group=origin, item_raw=int(item), category=str(category),
                                   valid=category != 'unknown', branch_cutoff_ms=cutoff, metadata_cutoff_ms=map_cutoff))

    for ds in ['yc164', 'dg', 'rr']:
        folder = run / ds
        raw_path = folder / f'raw_{ds}.csv'
        inputs.append(dict(path=str(raw_path), sha256=sha(raw_path), bytes=raw_path.stat().st_size))
        raw = pd.read_csv(raw_path, dtype={'cat_raw': 'string'})
        for tag in ['T1_5', 'T2_5']:
            paths = [folder / f'{prefix}_{ds}_{tag}.csv' for prefix in ['clean', 'manifest', 'cold']]
            for path in paths:
                inputs.append(dict(path=str(path), sha256=sha(path), bytes=path.stat().st_size))
            clean = pd.read_csv(paths[0], dtype={'cat_raw': 'string'})
            manifest = pd.read_csv(paths[1])
            cold = pd.read_csv(paths[2])
            cutoff = int(manifest.loc[manifest['fold'].eq('valid'), 'start_ts'].min())
            recomputed = coldcount.count_cold(dict(raw=raw, data=clean, t_cut=cutoff))
            groups = {name: set(cold.loc[cold['origin'].eq(name), 'item_raw']) for name in ['natural', 'cascade', 'lost']}
            for name in groups:
                assert groups[name] == set(recomputed[name]), (ds, tag, name)
            items = sorted(clean['item_raw'].unique())
            valid_codes = prep.VALID_YC_CATS if ds == 'yc164' else None
            mapping, _ = prep.map_category(clean, valid_codes)
            mapping = mapping.astype('string')
            # Independent Python Counter implementation of mode and lexical tie break.
            counts = Counter((int(i), str(c)) for i, c in clean[['item_raw', 'cat_raw']].itertuples(index=False, name=None)
                             if pd.notna(c) and (valid_codes is None or str(c) in valid_codes))
            grouped = {}
            for (i, c), count in counts.items():
                grouped.setdefault(i, []).append((c, count))
            independent = {i: min(grouped.get(i, [('unknown', 0)]), key=lambda x: (-x[1], x[0]))[0] for i in items}
            assert {int(i): str(c) for i, c in mapping.items()} == independent
            label = 'valid_1_to_12_mode' if ds == 'yc164' else 'nonmissing_mode' if ds == 'dg' else 'b_fixed_T1_snapshot'
            add_rows(ds, tag, cutoff, fixed_cutoff if ds == 'rr' else None, label, mapping, groups, 'source_compatible')
            if ds == 'rr':
                for meta_cut, scope in [(fixed_cutoff, 'fixed_T1_cutoff'), (cutoff, 'branch_cutoff')]:
                    sqlmap = con.execute('''WITH past AS(
                      SELECT itemid,value,row_number()OVER(PARTITION BY itemid ORDER BY timestamp DESC,value) rn
                      FROM props WHERE timestamp<=?
                    ), future AS(
                      SELECT itemid,value,row_number()OVER(PARTITION BY itemid ORDER BY timestamp ASC,value) rn
                      FROM props WHERE timestamp>?
                    ) SELECT coalesce(p.itemid,f.itemid) item_raw,p.value category_a,coalesce(p.value,f.value) category_b
                    FROM (SELECT * FROM past WHERE rn=1)p FULL JOIN(SELECT * FROM future WHERE rn=1)f USING(itemid)''',
                                         [meta_cut, meta_cut]).df().set_index('item_raw')
                    b_ref = readers.category_at(prop_frame, meta_cut).reindex(items).astype('string').fillna('unknown')
                    b = sqlmap['category_b'].reindex(items).astype('string').fillna('unknown')
                    a = sqlmap['category_a'].reindex(items).astype('string').fillna('unknown')
                    assert b.equals(b_ref)
                    before = prop_frame[prop_frame['timestamp'].le(meta_cut)].sort_values(['itemid', 'timestamp'], kind='stable')
                    a_ref = before.groupby('itemid')['value'].last().reindex(items).astype('string').fillna('unknown')
                    assert a.equals(a_ref)
                    if scope == 'fixed_T1_cutoff':
                        assert mapping.equals(b)
                    for name, selected in [('a_past_only', a), ('b_future_fallback', b)]:
                        add_rows(ds, tag, cutoff, meta_cut, name, selected, groups, scope)
                        mappings.append(dict(dataset=ds, order=tag, metadata_scope=scope, policy=name,
                                             cutoff_ms=meta_cut, n_items=len(selected),
                                             n_known=int(selected.ne('unknown').sum()),
                                             n_unknown=int(selected.eq('unknown').sum()),
                                             n_categories=int(selected[selected.ne('unknown')].nunique()),
                                             known_outside_tree=int((selected.ne('unknown') & ~selected.isin(tree_codes)).sum())))
            checks.append(dict(dataset=ds, order=tag, cold_lists_recomputed_from_raw=True,
                               all_item_category_mapping_matches_independent_counter=True,
                               data_hash=tables.data_hash(clean)))
            cases.append(dict(dataset=ds, order=tag, cutoff_ms=cutoff, n_events=len(clean), n_items=len(items),
                              natural=len(groups['natural']), cascade=len(groups['cascade'])))
            print(json.dumps(cases[-1]), flush=True)

    con.close()
    frame = pd.DataFrame(output)
    frame['metadata_cutoff_ms'] = pd.array(frame['metadata_cutoff_ms'], dtype='Int64')
    frame.to_csv(args.out / 'coverage_all_policies.csv', index=False, encoding='utf-8-sig')
    frame[frame.panel.eq('source_compatible')].to_csv(args.out / 'coverage_source_compatible.csv', index=False, encoding='utf-8-sig')
    frame[frame.panel.eq('branch_cutoff')].to_csv(args.out / 'coverage_RR_per_branch_cutoff.csv', index=False, encoding='utf-8-sig')
    audit_frame = pd.DataFrame(audits)
    audit_frame['metadata_cutoff_ms'] = pd.array(audit_frame['metadata_cutoff_ms'], dtype='Int64')
    audit_frame.to_csv(args.out / 'cold_item_category_audit.csv', index=False, encoding='utf-8-sig')
    cutoff_checks = []
    for tag in ['T1_5', 'T2_5']:
        for policy in ['a_past_only', 'b_future_fallback']:
            selected = audit_frame[audit_frame.dataset.eq('rr') & audit_frame.order.eq(tag) & audit_frame.policy.eq(policy)]
            fixed = selected[selected.panel.eq('fixed_T1_cutoff')].set_index(['group', 'item_raw']).category.sort_index()
            branch = selected[selected.panel.eq('branch_cutoff')].set_index(['group', 'item_raw']).category.sort_index()
            assert fixed.index.equals(branch.index)
            cutoff_checks.append(dict(order=tag, policy=policy, n_cold_items=len(fixed), mapping_differences=int(fixed.ne(branch).sum())))
    pd.DataFrame(mappings).to_csv(args.out / 'RR_mapping_summaries.csv', index=False, encoding='utf-8-sig')
    result = dict(task=3, date_local='2026-12-07', source_commit='b2c42fd0eb479ed1a906bdbf2b20bd09945aa42c',
                  definition='Coverage of unique Natural/Cascade item IDs in validation union test; empty group is N/A',
                  min_len=2, min_count=5, rho=0, frozen_rr_source_metadata_cutoff=fixed_cutoff,
                  cases=cases, coverage=output, rr_mapping_summaries=mappings, rr_snapshot_cutoff_checks=cutoff_checks, verification=checks,
                  inputs=inputs, source_modified=False,
                  environment=dict(python=platform.python_version(), pandas=pd.__version__, numpy=np.__version__, duckdb=duckdb.__version__))
    (args.out / 'analysis_results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    print(frame.to_string(index=False), flush=True)


if __name__ == '__main__':
    main()

"""Task 2: compare RR category policies on frozen P0C T1/min_count=5 items.

Reads original property CSVs in chunks without monkey-patching P0C. The original
category_at function supplies policy B; policy A removes mappings first observed
after the cutoff. All rows used by those functions are checked independently
against a second full scan of the raw files with DuckDB SQL.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
import time
import zipfile

import numpy as np
import pandas as pd


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')


def mode_per_item(frame):
    counts = frame.groupby(['itemid', 'value']).size().reset_index(name='n')
    return counts.sort_values(['itemid', 'n', 'value'], ascending=[True, False, True], kind='stable').drop_duplicates('itemid').set_index('itemid')['value']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--draft-zip', type=Path, required=True)
    parser.add_argument('--draft-docx', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--duckdb-packages', type=Path, help='Optional local directory containing duckdb; omit when installed with pip')
    args = parser.parse_args()
    started = time.perf_counter()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(args.repo / 'P0C_MaNguon/code_C'))
    from p0c import readers, tables
    from p0base import prep

    raw_root = args.repo / 'P0C_MaNguon/code_C/data/raw'
    run = args.repo / 'execution_runs/20261129/P0C/rr'
    verification = json.loads((raw_root / '_provenance/full-dataset-verification.json').read_text(encoding='utf-8'))
    required_hashes = {row['file']: row['sha256'] for row in verification['raw_files']}
    input_records = []
    properties = []
    input_row_counts = []
    for part in (1, 2):
        path = raw_root / f'retailrocket/item_properties_part{part}.csv'
        digest = sha256(path)
        assert digest == required_hashes[path.name], path
        input_records.append(dict(role='raw_properties', path=str(path), bytes=path.stat().st_size, sha256=digest))
        nrows = 0
        kept = 0
        for chunk in pd.read_csv(path, chunksize=100000, dtype={'property': 'string', 'value': 'string'}):
            nrows += len(chunk)
            selected = chunk.loc[chunk['property'].eq('categoryid'), ['timestamp', 'itemid', 'property', 'value']].copy()
            kept += len(selected)
            properties.append(selected)
        input_row_counts.append(dict(file=path.name, all_property_rows=nrows, category_rows=kept))
        print(json.dumps(input_row_counts[-1]), flush=True)
    props = pd.concat(properties, ignore_index=True)
    del properties
    assert props['value'].notna().all()

    clean_path = run / 'clean_rr_T1_5.csv'
    clean = pd.read_csv(clean_path, dtype={'cat_raw': 'string'})
    stats = json.loads((run / 'stats_rr.json').read_text(encoding='utf-8'))
    cutoff = int(stats['t_cut'])
    items = pd.Index(sorted(clean['item_raw'].unique()), name='item_raw')
    cold = pd.read_csv(run / 'cold_rr_T1_5.csv')
    origins = cold.set_index('item_raw')['origin']
    natural = set(cold.loc[cold['origin'].eq('natural'), 'item_raw'])
    cascade = set(cold.loc[cold['origin'].eq('cascade'), 'item_raw'])
    assert len(items) == stats['C1']['n_items'] == 46739
    assert len(natural) == 643 and len(cascade) == 350
    assert tables.data_hash(clean) == stats['data_hash'] == '310e2345efd00fe4'
    for path, role in [(clean_path, 'frozen_clean'), (run / 'cold_rr_T1_5.csv', 'cold_groups'),
                       (run / 'stats_rr.json', 'reference_stats'), (args.draft_zip, 'draft_archive'),
                       (args.draft_docx, 'draft_document')]:
        input_records.append(dict(role=role, path=str(path), bytes=path.stat().st_size, sha256=sha256(path)))

    first_ts = props.groupby('itemid')['timestamp'].min()
    policy_b = readers.category_at(props, cutoff).reindex(items).astype('string').fillna('unknown')
    policy_a = policy_b.mask(first_ts.reindex(items).gt(cutoff), 'unknown')
    source_map, _ = prep.map_category(clean, None)
    assert policy_b.equals(source_map.astype('string'))
    tree_path = raw_root / 'retailrocket/category_tree.csv'
    assert sha256(tree_path) == required_hashes[tree_path.name]
    tree = pd.read_csv(tree_path)
    tree_codes = set(tree['categoryid'].astype(str))
    outside_tree_codes = sorted(set(props['value']) - tree_codes)

    summary = []
    for label, mapping in [('a_past_only', policy_a), ('b_future_fallback', policy_b)]:
        for name, group in [('all_clean', set(items)), ('natural', natural), ('cascade', cascade)]:
            selected = mapping.reindex(sorted(group))
            known = selected.ne('unknown')
            summary.append(dict(policy=label, group=name, n_items=len(selected), n_known=int(known.sum()),
                                n_unknown=int((~known).sum()), n_categories=int(selected[known].nunique()),
                                coverage_pct=100.0 * known.mean() if len(selected) else None))
    pd.DataFrame(summary).to_csv(out / 'policy_comparison.csv', index=False, encoding='utf-8-sig')
    tree_validity = []
    for label, mapping in [('a_past_only', policy_a), ('b_future_fallback', policy_b)]:
        for name, group in [('all_clean', set(items)), ('natural', natural), ('cascade', cascade)]:
            selected = mapping.reindex(sorted(group))
            valid = selected.isin(tree_codes)
            outside = selected.ne('unknown') & ~valid
            tree_validity.append(dict(policy=label, group=name, n_items=len(selected),
                                      n_valid=int(valid.sum()), n_unknown_or_outside_tree=int((~valid).sum()),
                                      n_nonmissing_outside_tree=int(outside.sum()),
                                      n_valid_categories=int(selected[valid].nunique()),
                                      coverage_pct=100.0 * valid.mean() if len(selected) else None))
    pd.DataFrame(tree_validity).to_csv(out / 'tree_validity_sensitivity.csv', index=False, encoding='utf-8-sig')

    item_audit = pd.DataFrame({'category_a': policy_a, 'category_b': policy_b})
    item_audit['origin'] = origins.reindex(items).fillna('other_clean')
    item_audit['first_category_timestamp_ms'] = first_ts.reindex(items).astype('Int64')
    item_audit['future_fallback'] = policy_a.eq('unknown') & policy_b.ne('unknown')
    item_audit['delay_after_cutoff_ms'] = (item_audit['first_category_timestamp_ms'] - cutoff).clip(lower=0)
    item_audit.reset_index().to_csv(out / 'item_policy_audit.csv', index=False, encoding='utf-8-sig')

    historical_n = props.groupby('itemid')['value'].nunique()
    mult_ids = items[historical_n.reindex(items).fillna(0).gt(1)]
    assert len(mult_ids) == 3035
    multi_props = props.loc[props['itemid'].isin(mult_ids)].sort_values(['itemid', 'timestamp'], kind='stable')
    before = multi_props.loc[multi_props['timestamp'].le(cutoff)]
    multi = item_audit.loc[mult_ids].copy()
    multi['n_codes_history'] = historical_n.reindex(mult_ids)
    multi['n_codes_past'] = before.groupby('itemid')['value'].nunique().reindex(mult_ids).fillna(0).astype(int)
    multi['codes_history'] = multi_props.groupby('itemid')['value'].agg(lambda x: '|'.join(sorted(set(x)))).reindex(mult_ids)
    multi['earliest_history_code'] = multi_props.groupby('itemid')['value'].first().reindex(mult_ids)
    multi['latest_history_code'] = multi_props.groupby('itemid')['value'].last().reindex(mult_ids)
    multi['mode_history_code'] = mode_per_item(multi_props).reindex(mult_ids)
    multi['mode_past_code'] = mode_per_item(before).reindex(mult_ids).fillna('unknown')
    for alternative in ['earliest_history_code', 'latest_history_code', 'mode_history_code', 'mode_past_code']:
        multi[f'diff_a_vs_{alternative}'] = multi['category_a'].ne(multi[alternative])
    multi.reset_index().to_csv(out / 'multi_category_3035_items.csv', index=False, encoding='utf-8-sig')
    multi_props.to_csv(out / 'multi_category_history_rows.csv', index=False, encoding='utf-8-sig')
    conflict_groups = multi_props.groupby(['itemid', 'timestamp'])['value'].nunique()
    conflicts = conflict_groups[conflict_groups.gt(1)]
    chosen_ts = before.groupby('itemid')['timestamp'].max()
    at_snapshot = before.loc[before['timestamp'].eq(before['itemid'].map(chosen_ts))]
    snapshot_conflicts = at_snapshot.groupby('itemid')['value'].nunique().gt(1).sum()
    impact = []
    for alternative in ['earliest_history_code', 'latest_history_code', 'mode_history_code', 'mode_past_code']:
        mask = multi['category_a'].ne('unknown') & multi[alternative].ne('unknown')
        impact.append(dict(alternative=alternative, common_known_items=int(mask.sum()),
                           changed_category_items=int(multi.loc[mask, 'category_a'].ne(multi.loc[mask, alternative]).sum()),
                           all_different_items=int(multi['category_a'].ne(multi[alternative]).sum())))
    multi_summary = dict(full_metadata_multi_category_items=int(historical_n.gt(1).sum()), clean_multi_category_items=len(mult_ids),
                         clean_items=len(items), multi_share_pct=100 * len(mult_ids) / len(items),
                         code_count_distribution={str(k): int(v) for k, v in multi['n_codes_history'].value_counts().sort_index().items()},
                         group_counts=multi['origin'].value_counts().to_dict(),
                         policy_a_known=int(multi['category_a'].ne('unknown').sum()),
                         policy_b_known=int(multi['category_b'].ne('unknown').sum()),
                         future_fallback_items=int(multi['future_fallback'].sum()),
                         known_but_only_one_past_code=int(multi['n_codes_past'].eq(1).sum()),
                         multiple_past_codes=int(multi['n_codes_past'].gt(1).sum()),
                         conflicting_item_timestamp_groups=len(conflicts), snapshot_conflicting_items=int(snapshot_conflicts),
                         historical_alternative_comparisons=impact)
    clean_history = props.loc[props['itemid'].isin(items)]
    valid_historical_n = clean_history.loc[clean_history['value'].isin(tree_codes)].groupby('itemid')['value'].nunique()
    assert set(valid_historical_n[valid_historical_n.gt(1)].index) == set(mult_ids)
    multi_summary['multi_items_reproduced_when_history_codes_must_exist_in_tree'] = True

    with zipfile.ZipFile(args.draft_zip) as archive:
        draft_map = json.loads(archive.read('ket_qua/cat_rr.json'))
        snapshot = json.loads(archive.read('ket_qua/retailrocket_category_snapshot.json'))
        draft_cold = json.loads(archive.read('ket_qua/cold_retailrocket.json'))
        draft_stats = json.loads(archive.read('ket_qua/stats_rr.json'))
        for name in ['ket_qua/C4_category_stats.csv', 'ket_qua/retailrocket_category_snapshot.json']:
            (out / ('draft_' + Path(name).name)).write_bytes(archive.read(name))
    draft_cutoff = int(snapshot['cutoff_ms'])
    draft_series = pd.Series({int(k): str(v) for k, v in draft_map['item_categories'].items()}, dtype='string')
    assert set(draft_series.index) == set(items)
    draft_series = draft_series.reindex(items)
    assert set(map(int, draft_cold['natural_items'])) == natural
    assert set(map(int, draft_cold['cascade_items'])) == cascade
    draft_a = readers.category_at(props, draft_cutoff).reindex(items).astype('string').fillna('unknown')
    draft_a = draft_a.mask(first_ts.reindex(items).gt(draft_cutoff), 'unknown')
    assert draft_a.equals(draft_series)
    assert policy_a.equals(draft_series)
    cats_a = set(policy_a[policy_a.ne('unknown')])
    cats_b = set(policy_b[policy_b.ne('unknown')])
    new_categories = sorted(cats_b - cats_a)
    new_rows = []
    for code in new_categories:
        selected = item_audit.loc[item_audit['category_b'].eq(code)]
        assert selected['future_fallback'].all()
        new_rows.append(dict(category=code, n_items=len(selected), natural_items=int(selected['origin'].eq('natural').sum()),
                             cascade_items=int(selected['origin'].eq('cascade').sum()),
                             first_observed_category_timestamp_ms=int(selected['first_category_timestamp_ms'].min())))
    pd.DataFrame(new_rows).to_csv(out / 'categories_added_by_fallback.csv', index=False, encoding='utf-8-sig')
    reconciliation = dict(draft_cutoff_ms=draft_cutoff, p0c_cutoff_ms=cutoff, cutoff_difference_ms=cutoff - draft_cutoff,
                          property_rows_between_cutoffs=int(props['timestamp'].gt(draft_cutoff).mul(props['timestamp'].le(cutoff)).sum()),
                          cleaned_item_sets_equal=True, natural_and_cascade_sets_equal=True,
                          current_past_policy_vs_draft_item_mapping_differences=int(policy_a.ne(draft_series).sum()),
                          draft_past_policy_reproduced_for_all_items=True,
                          draft_category_count=draft_map['valid_category_count'], policy_a_category_count=len(cats_a),
                          policy_b_category_count=len(cats_b), category_codes_added=new_categories, category_codes_removed=sorted(cats_a - cats_b),
                          affected_fallback_items=int(item_audit['future_fallback'].sum()),
                          fallback_items_in_previously_present_categories=int(item_audit.loc[item_audit['future_fallback'], 'category_b'].isin(cats_a).sum()),
                          fallback_items_in_new_categories=int(item_audit.loc[item_audit['future_fallback'], 'category_b'].isin(new_categories).sum()))
    assert (len(cats_a), len(cats_b)) == (904, 916)

    # SQL implementation provides a complete independent mapping/count comparison.
    if args.duckdb_packages:
        sys.path.insert(0, str(args.duckdb_packages))
    import duckdb
    con = duckdb.connect()
    con.execute("SET memory_limit='384MB'")
    con.execute('SET threads=1')
    con.execute("""CREATE TABLE rr_categories AS SELECT timestamp,itemid,property,value
      FROM read_csv(?,header=true,columns={'timestamp':'BIGINT','itemid':'BIGINT','property':'VARCHAR','value':'VARCHAR'})
      WHERE property='categoryid'""", [[str(raw_root / f'retailrocket/item_properties_part{part}.csv') for part in (1, 2)]])
    con.register('selected_items', pd.DataFrame({'item_raw': items}))
    cached = con.execute('select timestamp,itemid,property,value from rr_categories').df().astype({'property': 'string', 'value': 'string'})
    sort_cols = ['itemid', 'timestamp', 'property', 'value']
    assert props.sort_values(sort_cols).reset_index(drop=True).equals(cached.sort_values(sort_cols).reset_index(drop=True))
    sqlmap = con.execute('''WITH past AS (
      SELECT itemid,value,row_number() OVER(PARTITION BY itemid ORDER BY timestamp DESC,value ASC) n
      FROM rr_categories WHERE timestamp<=?
    ), future AS (
      SELECT itemid,value,row_number() OVER(PARTITION BY itemid ORDER BY timestamp ASC,value ASC) n
      FROM rr_categories WHERE timestamp>?
    ) SELECT i.item_raw,coalesce(p.value,'unknown') category_a,
      coalesce(p.value,f.value,'unknown') category_b FROM selected_items i
      LEFT JOIN past p ON p.itemid=i.item_raw AND p.n=1
      LEFT JOIN future f ON f.itemid=i.item_raw AND f.n=1 ORDER BY i.item_raw''', [cutoff, cutoff]).df().set_index('item_raw')
    assert sqlmap['category_a'].astype('string').equals(policy_a)
    assert sqlmap['category_b'].astype('string').equals(policy_b)
    con.close()

    source_paths = [args.repo / 'P0C_MaNguon/code_C/p0c/readers.py', args.repo / 'P0C_MaNguon/p0base/prep.py']
    report = dict(task='P0C weekly task 2', analysis_date_local='2026-12-07', generated_utc=datetime.now(timezone.utc).isoformat(),
                  scope=dict(dataset='RetailRocket', order='T1 filter_then_split', min_len=2, min_count=5, rho=0,
                             cutoff_ms=cutoff, clean_items=len(items), clean_events=len(clean), data_hash=stats['data_hash'],
                             category_validity='Nonmissing categoryid as original P0C; category_tree membership reported separately without changing the source policy',
                             group_definition='Natural and Cascade item IDs on validation union test, same frozen split for both policies'),
                  policies=summary, tree_validity_sensitivity=tree_validity,
                  outside_tree_codes_in_full_metadata=outside_tree_codes,
                  multi_category=multi_summary, reconciliation_904_916=reconciliation,
                  inputs=input_records, property_rows=input_row_counts,
                  source=dict(commit='b2c42fd0eb479ed1a906bdbf2b20bd09945aa42c',
                              modules=[dict(path=str(p), sha256=sha256(p)) for p in source_paths],
                              original_modules_modified=False, source_functions_monkey_patched=False),
                  independent_verification=dict(full_category_rows_from_raw_equal_independent_sql_rows=True,
                                                sql_mapping_equals_pandas_for_all_46739_items_both_policies=True,
                                                original_policy_b_equals_saved_item_map=True,
                                                original_data_hash_matches=True,
                                                draft_policy_a_all_item_mappings_reproduced=True),
                  environment=dict(python=platform.python_version(), pandas=pd.__version__, numpy=np.__version__, duckdb=duckdb.__version__),
                  elapsed_seconds=round(time.perf_counter() - started, 3))
    write_json(out / 'analysis_results.json', report)
    print(json.dumps({k: report[k] for k in ['policies', 'multi_category', 'reconciliation_904_916', 'independent_verification', 'elapsed_seconds']}, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()

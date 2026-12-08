"""Build frozen Toy20 acceptance answers with a stdlib oracle, then check P0C.

Goldens are derived from the original fixture using csv/datetime/Counter, not
from the implementation under test. P0C is compared against every final event,
fold, cold ID and instance. Trace steps are additionally exported with pandas.
"""
from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys

import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--raw', type=Path, default=Path(__file__).resolve().parent.parent / 'yoochoose-clicks-toy20.dat')
parser.add_argument('--out', type=Path, required=True, help='New reference output directory')
args = parser.parse_args()
RAW = args.raw
OUT = args.out
if (OUT / 'expected/observations.json').exists():
    raise SystemExit('Refusing to overwrite an existing frozen answer file; choose a new --out directory')
NAMES = {214500004: 'A1', 214500005: 'A2', 214500006: 'A3', 214500007: 'X', 214500008: 'A4',
         214500101: 'D1', 214500102: 'D2', 214500103: 'D3', 214500104: 'D4', 214500105: 'N1',
         214500301: 'L1', 214500302: 'L2', 214500303: 'L3'}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'expected').mkdir(exist_ok=True)
(OUT / 'verification').mkdir(exist_ok=True)


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')


def csvfile(path, rows, fields):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def ordered(rows):
    return sorted(rows, key=lambda r: (r['session_raw'], r['ts']))


def counts(rows):
    return dict(n_events=len(rows), n_sessions=len({r['session_raw'] for r in rows}), n_items=len({r['item_raw'] for r in rows}))


with RAW.open(encoding='utf-8', newline='') as stream:
    raw = [dict(session_raw=int(s), ts=round(datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp() * 1000),
                item_raw=int(i), cat_raw=c) for s, t, i, c in csv.reader(stream)]
raw = ordered(raw)
assert counts(raw) == dict(n_events=61, n_sessions=20, n_items=13)


def split(rows):
    starts = {}
    for row in rows:
        starts[row['session_raw']] = min(starts.get(row['session_raw'], row['ts']), row['ts'])
    sessions = sorted(starts, key=lambda s: (starts[s], s))
    n_valid = round(.1 * len(sessions))
    n_test = round(.1 * len(sessions))
    n_train = len(sessions) - n_valid - n_test
    manifest = [dict(session_raw=s, start_ts=starts[s], fold='train' if pos < n_train else 'valid' if pos < n_train + n_valid else 'test')
                for pos, s in enumerate(sessions)]
    lookup = {r['session_raw']: r['fold'] for r in manifest}
    return [dict(r, fold=lookup[r['session_raw']]) for r in rows], manifest


def oracle_case(order, threshold):
    stages = []

    def record(name, rows, iteration=0):
        stages.append(dict(stage=name, iteration=iteration, counts=counts(rows), data=ordered(rows)))

    def filter_loop(rows):
        rows = ordered(rows)
        round_no = 0
        while True:
            round_no += 1
            n0 = len(rows)
            sessions = Counter(r['session_raw'] for r in rows)
            rows = [r for r in rows if sessions[r['session_raw']] >= 2]
            record(f'round_{round_no}_after_short_sessions', rows, round_no)
            items = Counter(r['item_raw'] for r in rows)
            rows = [r for r in rows if items[r['item_raw']] >= threshold]
            record(f'round_{round_no}_after_rare_items', rows, round_no)
            sessions = Counter(r['session_raw'] for r in rows)
            rows = [r for r in rows if sessions[r['session_raw']] >= 2]
            record(f'round_{round_no}_after_short_sessions_again', rows, round_no)
            if len(rows) == n0:
                return rows

    if order == 'T1':
        final, manifest = split(filter_loop(raw))
    else:
        session_lengths = Counter(r['session_raw'] for r in raw)
        base = [r for r in raw if session_lengths[r['session_raw']] >= 2]
        record('before_split_after_short_sessions', base)
        base, manifest = split(base)
        train = [{k: v for k, v in r.items() if k != 'fold'} for r in base if r['fold'] == 'train']
        record('train_before_iterative_filter', train)
        train = filter_loop(train)
        kept = {r['session_raw'] for r in train}
        manifest = [dict(r, fold='train_dropped') if r['fold'] == 'train' and r['session_raw'] not in kept else r for r in manifest]
        final = [dict(r, fold='train') for r in train] + [r for r in base if r['fold'] != 'train']
    final = ordered(final)
    cutoff = min(r['start_ts'] for r in manifest if r['fold'] == 'valid')
    starts = {}
    for r in raw:
        starts[r['session_raw']] = min(starts.get(r['session_raw'], r['ts']), r['ts'])
    raw_train = {r['item_raw'] for r in raw if starts[r['session_raw']] < cutoff}
    raw_eval = {r['item_raw'] for r in raw if starts[r['session_raw']] >= cutoff}
    final_train = {r['item_raw'] for r in final if r['fold'] == 'train'}
    eval_items = {r['item_raw'] for r in final if r['fold'] in ['valid', 'test']}
    cold = dict(natural=sorted(eval_items - raw_train), cascade=sorted((eval_items & raw_train) - final_train),
                lost=sorted(raw_train - final_train - eval_items), natural_raw_removed=sorted(raw_eval - raw_train - eval_items))
    instances = {}
    for fold in ['train', 'valid', 'test']:
        result = []
        for sid in sorted({r['session_raw'] for r in final if r['fold'] == fold}):
            sequence = [r['item_raw'] for r in final if r['session_raw'] == sid]
            for pos in range(1, len(sequence)):
                result.append(dict(session_raw=sid, prefix=sequence[:pos], target=sequence[pos]))
        instances[fold] = result
    return dict(order=order, min_count=threshold, min_len=2, stages=stages, data=final,
                manifest=manifest, t_cut=cutoff, cold=cold, instances=instances,
                summary=dict(counts(final), n_train_sessions=sum(r['fold'] == 'train' for r in manifest),
                             n_valid_sessions=sum(r['fold'] == 'valid' for r in manifest),
                             n_test_sessions=sum(r['fold'] == 'test' for r in manifest),
                             n_train_dropped_sessions=sum(r['fold'] == 'train_dropped' for r in manifest),
                             n_train_instances=len(instances['train']), n_valid_instances=len(instances['valid']), n_test_instances=len(instances['test'])))


golden = dict(schema_version=1, reader=dict(counts=counts(raw), data=raw),
              cases={f'{order}_{th}': oracle_case(order, th) for order in ['T1', 'T2'] for th in [2, 3]})
# Fixed hand-reviewed anchors from the original Toy20 specification.
assert golden['cases']['T1_2']['summary'] == dict(n_events=59, n_sessions=19, n_items=12, n_train_sessions=15,
    n_valid_sessions=2, n_test_sessions=2, n_train_dropped_sessions=0, n_train_instances=30, n_valid_instances=4, n_test_instances=6)
assert golden['cases']['T1_2']['cold']['natural'] == [214500105]
assert golden['cases']['T1_2']['cold']['cascade'] == []
assert golden['cases']['T1_2']['cold']['lost'] == [214500007]
assert golden['cases']['T2_2']['cold']['cascade'] == [214500008]
assert golden['cases']['T1_3']['summary']['n_sessions'] == 17
assert golden['cases']['T2_3']['cold']['cascade'] == [214500004, 214500008, 214500302]
dump(OUT / 'expected/observations.json', golden)
shutil.copy2(RAW, OUT / RAW.name)
csvfile(OUT / 'item_aliases.csv', [dict(item_raw=i, alias=n) for i, n in NAMES.items()], ['item_raw', 'alias'])
stage_rows = [dict(case='reader', stage='reader', iteration=0, **counts(raw))]
all_stages = [dict(case='reader', stage='reader', iteration=0, **r, fold='') for r in raw]
manifest_rows, instance_rows, cold_rows, session_rows = [], [], [], []
for name, case in golden['cases'].items():
    for stage in case['stages']:
        stage_rows.append(dict(case=name, stage=stage['stage'], iteration=stage['iteration'], **stage['counts']))
        all_stages.extend(dict(case=name, stage=stage['stage'], iteration=stage['iteration'], **r, fold='') for r in stage['data'])
    stage_rows.append(dict(case=name, stage='final_after_split_and_filter', iteration=0, **case['summary']))
    all_stages.extend(dict(case=name, stage='final_after_split_and_filter', iteration=0, **r) for r in case['data'])
    manifest_rows.extend(dict(case=name, session_label=f"S{r['session_raw']:02}", **r) for r in case['manifest'])
    for fold, rows in case['instances'].items():
        instance_rows.extend(dict(case=name, fold=fold, session_raw=r['session_raw'], prefix=json.dumps(r['prefix']), target=r['target'],
                                 prefix_alias=' '.join(NAMES[i] for i in r['prefix']), target_alias=NAMES[r['target']]) for r in rows)
    for origin, ids in case['cold'].items():
        cold_rows.extend(dict(case=name, origin=origin, item_raw=i, alias=NAMES[i]) for i in ids)
    for m in case['manifest']:
        seq = [NAMES[r['item_raw']] for r in case['data'] if r['session_raw'] == m['session_raw']]
        session_rows.append(dict(case=name, session_raw=m['session_raw'], session_label=f"S{m['session_raw']:02}", fold=m['fold'], item_alias_sequence=' '.join(seq)))
fields = ['case', 'stage', 'iteration', 'n_events', 'n_sessions', 'n_items', 'n_train_sessions', 'n_valid_sessions', 'n_test_sessions', 'n_train_dropped_sessions', 'n_train_instances', 'n_valid_instances', 'n_test_instances']
csvfile(OUT / 'expected/step_counts.csv', stage_rows, fields)
csvfile(OUT / 'expected/event_snapshots.csv', all_stages, ['case', 'stage', 'iteration', 'session_raw', 'ts', 'item_raw', 'cat_raw', 'fold'])
csvfile(OUT / 'expected/manifests.csv', manifest_rows, ['case', 'session_label', 'session_raw', 'start_ts', 'fold'])
csvfile(OUT / 'expected/instances.csv', instance_rows, ['case', 'fold', 'session_raw', 'prefix', 'target', 'prefix_alias', 'target_alias'])
csvfile(OUT / 'expected/cold_lists.csv', cold_rows, ['case', 'origin', 'item_raw', 'alias'])
csvfile(OUT / 'expected/session_sequences.csv', session_rows, ['case', 'session_raw', 'session_label', 'fold', 'item_alias_sequence'])

print(json.dumps({name: dict(summary=c['summary'], cold={k: [NAMES[i] for i in v] for k, v in c['cold'].items()},
                            stages=[dict(stage=s['stage'], **s['counts']) for s in c['stages']]) for name, c in golden['cases'].items()}, indent=2))

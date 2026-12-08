"""Export the original P0C implementation to the Toy20 acceptance JSON contract.

Final outputs call original P0C functions. As P0C has no trace callback, filter
substages are instrumented with pandas expressions matching the source and each
complete pass is checked against original prep.filter_records(iterative=False).
No frozen expected file is read by this adapter.
"""
import argparse
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--code-dir', type=Path, required=True, help='Original P0C_MaNguon/code_C directory')
    parser.add_argument('--raw', type=Path, default=Path(__file__).resolve().parent / 'yoochoose-clicks-toy20.dat')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.code_dir.resolve()))
    import pandas as pd
    from p0c import readers, clean, coldcount
    from p0base import prep
    raw = readers.read_yoochoose(args.raw)

    def frame_rows(frame):
        return json.loads(frame.sort_values(['session_raw', 'ts'], kind='stable').to_json(orient='records'))

    def counts(frame):
        return dict(n_events=len(frame), n_sessions=int(frame.session_raw.nunique()), n_items=int(frame.item_raw.nunique()))

    result = dict(schema_version=1, reader=dict(counts=counts(raw), data=frame_rows(raw)), cases={})
    for order in ['T1', 'T2']:
        for threshold in [2, 3]:
            source_order = 'filter_then_split' if order == 'T1' else 'split_then_filter'
            actual = clean.run_order(raw, source_order, min_len=2, min_count=threshold)
            data, manifest = actual['data'], actual['manifest']
            stages = []

            def record(name, frame, iteration=0):
                stages.append(dict(stage=name, iteration=iteration, counts=counts(frame), data=frame_rows(frame)))

            if order == 'T1':
                trace = raw.copy()
            else:
                trace = raw[raw.groupby('session_raw').item_raw.transform('size').ge(2)].copy()
                record('before_split_after_short_sessions', trace)
                initial_manifest = clean.temporal_folds(trace)
                train_ids = initial_manifest.loc[initial_manifest['fold'].eq('train'), 'session_raw']
                trace = trace[trace.session_raw.isin(train_ids)].copy()
                record('train_before_iterative_filter', trace)
            iteration = 0
            while True:
                iteration += 1
                n0 = len(trace)
                source_pass, _ = prep.filter_records(trace, min_len=2, min_count=threshold, iterative=False)
                trace = trace[trace.groupby('session_raw').item_raw.transform('size').ge(2)]
                record(f'round_{iteration}_after_short_sessions', trace, iteration)
                trace = trace[trace.groupby('item_raw').session_raw.transform('size').ge(threshold)]
                record(f'round_{iteration}_after_rare_items', trace, iteration)
                trace = trace[trace.groupby('session_raw').item_raw.transform('size').ge(2)]
                record(f'round_{iteration}_after_short_sessions_again', trace, iteration)
                assert frame_rows(trace) == frame_rows(source_pass)
                if len(trace) == n0:
                    break
            final_filter = data.drop(columns='fold') if order == 'T1' else data.loc[data.fold.eq('train')].drop(columns='fold')
            assert frame_rows(trace) == frame_rows(final_filter)
            cold = coldcount.count_cold(actual)
            inst = {}
            for fold in ['train', 'valid', 'test']:
                inst[fold] = [dict(session_raw=int(row.session_raw), prefix=list(row.prefix), target=int(row.target))
                              for row in coldcount.instances(data, fold).itertuples()]
            result['cases'][f'{order}_{threshold}'] = dict(order=order, min_count=threshold, min_len=2,
                stages=stages, data=frame_rows(data), manifest=json.loads(manifest.to_json(orient='records')),
                t_cut=int(actual['t_cut']), cold={k: list(map(int, cold[k])) for k in ['natural', 'cascade', 'lost', 'natural_raw_removed']},
                instances=inst, summary=dict(counts(data),
                    n_train_sessions=int(manifest.fold.eq('train').sum()), n_valid_sessions=int(manifest.fold.eq('valid').sum()),
                    n_test_sessions=int(manifest.fold.eq('test').sum()), n_train_dropped_sessions=int(manifest.fold.eq('train_dropped').sum()),
                    n_train_instances=len(inst['train']), n_valid_instances=len(inst['valid']), n_test_instances=len(inst['test'])))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(args.out)


if __name__ == '__main__':
    main()

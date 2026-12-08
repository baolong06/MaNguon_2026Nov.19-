"""Check decoded session/instance semantics after a converter exports neutral CSV.

sessions CSV: session_raw,fold,item_seq (JSON list of internal item IDs)
instances CSV: session_raw,fold,prefix (JSON list),target (internal item ID)
item-map CSV: item_idx,item_raw (one-to-one; internal ID 0 is padding)
Session IDs in the neutral CSV must already be decoded to raw IDs. Only valid
and test instances are required; every train/valid/test session is required.
"""
import argparse
import csv
import json
from pathlib import Path

from check_acceptance import differences


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=['T1_2', 'T1_3', 'T2_2', 'T2_3'], default='T1_2')
    parser.add_argument('--sessions', type=Path, required=True)
    parser.add_argument('--instances', type=Path, required=True)
    parser.add_argument('--item-map', type=Path, required=True)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    try:
        case = json.loads((Path(__file__).resolve().parent / 'expected/observations.json').read_text(encoding='utf-8'))['cases'][args.case]
        mapping_rows = rows(args.item_map)
        mapping = {str(r['item_idx']): int(r['item_raw']) for r in mapping_rows}
        if len(mapping) != len(mapping_rows) or len(set(mapping.values())) != len(mapping):
            raise ValueError('item map must be one-to-one')

        def decode(value):
            key = str(value)
            if key == '0':
                raise ValueError('remove padding 0 before exporting observations')
            if key not in mapping:
                raise ValueError(f'unknown internal item ID: {key}')
            return mapping[key]

        expected_sessions = []
        for sid in sorted({r['session_raw'] for r in case['data']}):
            group = [r for r in case['data'] if r['session_raw'] == sid]
            expected_sessions.append(dict(session_raw=sid, fold=group[0]['fold'], item_seq=[r['item_raw'] for r in group]))
        actual_sessions = sorted([dict(session_raw=int(r['session_raw']), fold=r['fold'], item_seq=[decode(x) for x in json.loads(r['item_seq'])])
                                  for r in rows(args.sessions)], key=lambda r: r['session_raw'])
        expected_instances = [dict(r, fold=fold) for fold in ['valid', 'test'] for r in case['instances'][fold]]
        actual_instances = [dict(session_raw=int(r['session_raw']), fold=r['fold'], prefix=[decode(x) for x in json.loads(r['prefix'])], target=decode(r['target']))
                            for r in rows(args.instances)]
        order = lambda r: (r['fold'], r['session_raw'], len(r['prefix']), r['prefix'], r['target'])
        errors = differences(expected_sessions, actual_sessions, '$.sessions')
        errors.extend(differences(sorted(expected_instances, key=order), sorted(actual_instances, key=order), '$.instances'))
        result = dict(passed=not errors, case=args.case, n_sessions=len(actual_sessions), n_instances_valid_test=len(actual_instances),
                      differences=errors, scope='ID/sequence/fold/instance round trip; not a neural-model evaluation')
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        result = dict(passed=False, case=args.case, differences=[str(exc)])
    text = json.dumps(result, ensure_ascii=False, indent=2)
    print(text)
    if args.report:
        args.report.write_text(text, encoding='utf-8')
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

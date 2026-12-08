"""Compare an independent implementation's normalized JSON against frozen Toy20 answers.

Only the Python standard library is required. This command never generates or
updates expected answers. Exit 0 means exact agreement, exit 1 a mismatch.
"""
import argparse
import json
from pathlib import Path


def differences(expected, actual, path='$', limit=50):
    result = []
    if type(expected) is not type(actual):
        return [f'{path}: expected type {type(expected).__name__}, got {type(actual).__name__}']
    if isinstance(expected, dict):
        for key in sorted(expected.keys() - actual.keys()):
            result.append(f'{path}.{key}: missing')
        for key in sorted(actual.keys() - expected.keys()):
            result.append(f'{path}.{key}: unexpected')
        for key in sorted(expected.keys() & actual.keys()):
            result.extend(differences(expected[key], actual[key], f'{path}.{key}', limit))
            if len(result) >= limit:
                break
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            result.append(f'{path}: expected {len(expected)} rows, got {len(actual)}')
        for i, (left, right) in enumerate(zip(expected, actual)):
            result.extend(differences(left, right, f'{path}[{i}]', limit))
            if len(result) >= limit:
                break
    elif expected != actual:
        result.append(f'{path}: expected {expected!r}, got {actual!r}')
    return result[:limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--actual', type=Path, required=True)
    parser.add_argument('--expected', type=Path, default=Path(__file__).resolve().parent / 'expected/observations.json')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    expected = json.loads(args.expected.read_text(encoding='utf-8-sig'))
    actual = json.loads(args.actual.read_text(encoding='utf-8-sig'))
    mismatch = differences(expected, actual)
    result = dict(passed=not mismatch, cases=list(expected['cases']), reader_rows=len(expected['reader']['data']),
                  compared='all reader events, filter substages, final events, manifests, cold IDs and instances',
                  differences=mismatch)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    print(text)
    if args.report:
        args.report.write_text(text, encoding='utf-8')
    return 1 if mismatch else 0


if __name__ == '__main__':
    raise SystemExit(main())

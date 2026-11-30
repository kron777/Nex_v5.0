#!/usr/bin/env python3
"""Enumerate every raw JSON difference before any semantic exclusions."""
from pathlib import Path
import argparse
import hashlib
import json


def pointer(parts):
    return '/' + '/'.join(str(part).replace('~', '~0').replace('/', '~1') for part in parts)


def differences(left, right, parts=()):
    if type(left) is not type(right):
        return [{'path': pointer(parts), 'kind': 'type', 'reference': left, 'independent': right}]
    if isinstance(left, dict):
        result = []
        for key in sorted(left.keys() | right.keys()):
            if key not in left or key not in right:
                result.append({'path': pointer(parts + (key,)), 'kind': 'key_presence',
                               'reference_present': key in left, 'independent_present': key in right,
                               'reference': left.get(key), 'independent': right.get(key)})
            else:
                result.extend(differences(left[key], right[key], parts + (key,)))
        return result
    if isinstance(left, list):
        if len(left) != len(right):
            return [{'path': pointer(parts), 'kind': 'list_length',
                     'reference': left, 'independent': right}]
        return [item for index, (a, b) in enumerate(zip(left, right))
                for item in differences(a, b, parts + (index,))]
    if left != right:
        return [{'path': pointer(parts), 'kind': 'value', 'reference': left, 'independent': right}]
    return []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('reference', type=Path)
    parser.add_argument('independent', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    reference, independent = args.reference.read_bytes(), args.independent.read_bytes()
    delta = differences(json.loads(reference), json.loads(independent))
    report = {'artifact': 'Independent complete raw-receipt comparison before normalization',
              'reference_sha256': hashlib.sha256(reference).hexdigest(),
              'independent_sha256': hashlib.sha256(independent).hexdigest(),
              'byte_identical': reference == independent,
              'raw_field_difference_count': len(delta), 'raw_field_differences': delta,
              'scope': 'No fields excluded or normalized; this inventory does not itself claim semantic agreement.'}
    with args.output.open('x') as handle:
        json.dump(report, handle, indent=2)
        handle.write('\n')
    print(json.dumps({'byte_identical': reference == independent, 'difference_count': len(delta),
                      'differing_paths': [item['path'] for item in delta], 'output': str(args.output)}))


if __name__ == '__main__':
    main()

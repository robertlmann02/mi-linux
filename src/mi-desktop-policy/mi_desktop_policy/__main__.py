"""Evaluate one explicitly supplied JSON file; never inspect live activity."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from . import Plan, evaluate_document

MAX_INPUT_BYTES = 1024 * 1024


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON property')
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError('non-finite JSON number')


def main(argv=None):
    parser = argparse.ArgumentParser(description=(
        'Evaluate supplied MI Desktop observations only. No live checks or actions.'))
    parser.add_argument('--input', required=True, type=Path, help='UTF-8 JSON input file')
    args = parser.parse_args(argv)
    try:
        with args.input.open('rb') as handle:
            raw = handle.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input too large')
        document = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object,
                              parse_constant=_reject_constant)
        plan = evaluate_document(document)
    except (OSError, ValueError, TypeError, RecursionError):
        # No input contents, private file paths, or stack traces in output.
        plan = Plan('block', 'invalid_input')
    print(json.dumps(asdict(plan), sort_keys=True, allow_nan=False))
    return 2 if plan.reason == 'invalid_input' else 0


if __name__ == '__main__':
    raise SystemExit(main())

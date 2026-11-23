"""Lossless canonicalization, not a new author attempt or semantic acceptance."""
import json


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key is not lossless: ' + key)
        result[key] = value
    return result


def canonical_claims(text, request_id):
    value = json.loads(text, object_pairs_hook=_unique_object)
    if isinstance(value, list):
        return text
    if (not isinstance(value, dict) or set(value) != {'schema_version', 'request_id', 'claims'}
            or type(value['schema_version']) is not int or value['schema_version'] != 1
            or value['request_id'] != request_id or not isinstance(value['claims'], list)):
        raise ValueError('claims must be a list or the exact request-bound v1 envelope')
    return json.dumps(value['claims'], ensure_ascii=False, indent=2)

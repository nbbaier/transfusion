"""Compare parsed JSON without Python's implicit equality of True, 1 and 1.0."""

import json


def preserve_number_token(token):
    # JSON strings and arrays decode to str and list, never to tuples.
    return ("number", token)


def structural_json(source):
    return json.loads(source, parse_int=preserve_number_token, parse_float=preserve_number_token)


def tagged_nodes(value):
    """Walk JSON containers independently of the Blood traversal."""
    if isinstance(value, dict):
        if isinstance(value.get("t"), str):
            yield value
        for child in value.values():
            yield from tagged_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from tagged_nodes(child)

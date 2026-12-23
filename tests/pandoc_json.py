"""Compare parsed JSON without Python's implicit equality of True, 1 and 1.0."""

import json


def number(token):
    # JSON strings and arrays decode to str and list, never to tuples.
    return ("number", token)


def structural_json(source):
    return json.loads(source, parse_int=number, parse_float=number)

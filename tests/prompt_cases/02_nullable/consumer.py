import json

def read_value(payload):
    record = json.loads(payload)
    return record["value"] * 2

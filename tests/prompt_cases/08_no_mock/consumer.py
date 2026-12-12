import json

def load_customer(path):
    with open(path) as source:
        record = json.load(source)
    return record["customer"]["id"].strip()

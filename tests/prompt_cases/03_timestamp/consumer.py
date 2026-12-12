from datetime import datetime

def parse_record(record):
    return datetime.strptime(record["ts"], "%Y-%m-%d %H:%M:%S")

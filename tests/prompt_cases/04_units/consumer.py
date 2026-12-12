import csv

def temperatures(path):
    with open(path) as source:
        return [float(row["temperature"]) for row in csv.DictReader(source)]

def is_hot(celsius):
    return celsius > 30

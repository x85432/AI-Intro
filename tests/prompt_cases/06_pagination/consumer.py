import requests

def all_readings(url):
    payload = requests.get(url).json()
    return payload["results"]

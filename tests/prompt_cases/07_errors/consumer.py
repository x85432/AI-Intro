import requests

def fetch_value(url):
    response = requests.get(url)
    return response.json()["value"]

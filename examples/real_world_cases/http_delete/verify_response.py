"""Local response fixtures for the reported caller; never sends HTTP requests.

Keep this verification script out of the model's initial source input.
Run from the repository root: python3 examples/real_world_cases/http_delete/verify_response.py
"""
import importlib.util
import json
from pathlib import Path

import requests


def verify():
    path = Path(__file__).parent / 'input' / 'client.py'
    spec = importlib.util.spec_from_file_location('http_client_case', path)
    client = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(client)
    records = []
    for status, content in [(200, b'{"deleted": true}'), (204, b'')]:
        response = requests.Response()
        response.status_code = status
        response._content = content
        response.encoding = 'utf-8'

        class Session:
            def delete(self, *args, **kwargs):
                return response

        record = {'status_code': status, 'body': content.decode(), 'network_used': False}
        try:
            record['returned'] = client.delete_entity(
                Session(), 'https://example.invalid', 'sample', {}, {})
            record['outcome'] = 'success'
        except requests.exceptions.JSONDecodeError as error:
            record.update(outcome='exception', exception=type(error).__name__, message=str(error))
        records.append(record)
    assert records[0]['returned'] == {'deleted': True}
    assert records[1]['outcome'] == 'exception'
    return {'method': 'Actual requests.Response decoding with a supplied session double; no network',
            'requests_version': requests.__version__, 'cases': records}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))

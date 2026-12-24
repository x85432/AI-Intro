"""Two-browser permissions, restart recovery and stale-write protection."""
import importlib.util
import json
from pathlib import Path
import threading
import shutil
import subprocess
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

spec = importlib.util.spec_from_file_location('sharing_server', Path(__file__).parents[1]/'demo/server.py')
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


@pytest.fixture
def http_demo(tmp_path):
    workspace = server.Workspace(tmp_path)
    httpd = server.ThreadingHTTPServer(('127.0.0.1', 0), server.handler(workspace))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{httpd.server_port}'

    def request(path, body=None, token='', origin=None, identity=''):
        headers = {'Content-Type':'application/json', 'Origin':origin or base}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        if identity:
            headers['X-Demo-Identity'] = identity
        req = Request(base+path, data=None if body is None else json.dumps(body).encode(), headers=headers)
        try:
            response = urlopen(req, timeout=10)
        except HTTPError as error:
            response = error
        with response:
            return response.status, json.load(response)

    request.base_url = base
    yield request, workspace
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=5)


def publish(request):
    identity=request('/api/login', {'member':'bonginn'})[1]['login_token']
    status, data = request('/api/scan', {'mode':'fixture'}, identity=identity)
    assert status == 200
    sid, author = data['session'], data['author_token']
    status, reviewed = request('/api/review', {
        'session':sid, 'revision':data['revision'], 'items':data['items'],
        'reviewed_ids':[i['id'] for i in data['items']],
    }, author, identity=identity)
    assert status == 200
    status, shared = request('/api/share', {'session':sid, 'revision':reviewed['revision'],
        'receiver_member':'Cactex'}, author, identity=identity)
    assert status == 200
    return sid, author, shared, identity


def test_second_browser_marks_and_author_sees_result_after_restart(http_demo, tmp_path):
    request, workspace = http_demo
    sid, author, shared, author_identity = publish(request)
    receiver_identity=request('/api/login', {'member':'Cactex'})[1]['login_token']
    receiver = shared['receiver_token']
    status, joined = request('/api/session/'+sid, token=receiver, identity=receiver_identity)
    assert status == 200 and joined['access_role'] == 'receiver'
    assert 'author_token' not in joined and 'receiver_token' not in joined
    assert joined['files'] == shared['files'] and joined['stage'] == 3
    status, marked = request('/api/mark', {
        'session':sid, 'revision':joined['revision'], 'id':joined['items'][0]['id'],
        'status':'mismatch', 'evidence':'Local batch fixture contains 120 records.',
        'evidence_type':'run_check',
    }, receiver, identity=receiver_identity)
    assert status == 200
    status, seen = request('/api/session/'+sid, token=author, identity=author_identity)
    assert status == 200 and seen['items'][0]['status'] == 'mismatch'
    assert '120 records' in seen['markdown']
    assert seen['events'][-1]['role'] == 'receiver'
    restarted = server.Workspace(tmp_path)
    assert restarted.authorize(sid, receiver, 'Cactex') == 'receiver'
    assert restarted.snapshot(sid)['markdown'] == marked['markdown']
    assert restarted.snapshot(sid)['revision'] == marked['revision']
    # Author ownership also survives restart.
    assert restarted.authorize(sid, author, 'bonginn', author_only=True) == 'author'


def test_receiver_cannot_edit_author_items_or_share_and_sid_is_not_access(http_demo):
    request, _ = http_demo
    sid, author, shared, author_identity = publish(request)
    receiver_identity=request('/api/login', {'member':'x85432'})[1]['login_token']
    for token in ('', 'wrong-token'):
        assert request('/api/session/'+sid, token=token, identity=author_identity)[0] == 403
    receiver = shared['receiver_token']
    body = {'session':sid, 'revision':shared['revision'], 'items':[], 'reviewed_ids':[]}
    assert request('/api/session/'+sid, token=receiver, identity=receiver_identity)[0] == 403
    receiver_identity=request('/api/login', {'member':'Cactex'})[1]['login_token']
    assert request('/api/review', body, receiver, identity=receiver_identity)[0] == 403
    assert request('/api/share', body, receiver, identity=receiver_identity)[0] == 403
    assert request('/api/session/'+sid, token=author, identity=author_identity)[1]['items'] == shared['items']


def test_named_recipient_gets_persistent_inbox_item(http_demo):
    request, workspace = http_demo
    sid, _, shared, _ = publish(request)
    recipient=request('/api/login', {'member':'Cactex'})[1]['login_token']
    outsider=request('/api/login', {'member':'x85432'})[1]['login_token']
    status,inbox=request('/api/inbox', token='', identity=recipient)
    assert status == 200 and len(inbox['notifications']) == 1
    note=inbox['notifications'][0]
    assert note['session']==sid and note['recipient']=='Cactex'
    assert note['receiver_token']==shared['receiver_token'] and not note['read']
    assert request('/api/inbox', identity=outsider)[1]['notifications'] == []
    assert request('/api/inbox/read', {'notification':note['id']}, identity=recipient)[0] == 200
    assert request('/api/inbox', identity=recipient)[1]['notifications'][0]['read'] is True
    restarted=server.Workspace(workspace.root)
    assert restarted.inbox('Cactex')['notifications'][0]['read'] is True


def test_cannot_share_unreviewed_or_mark_before_release(http_demo):
    request, _ = http_demo
    identity=request('/api/login', {'member':'bonginn'})[1]['login_token']
    _, data = request('/api/scan', {}, identity=identity)
    body = {'session':data['session'], 'revision':data['revision']}
    body['receiver_member']='Cactex'
    assert request('/api/share', body, data['author_token'], identity=identity)[0] == 400
    body.update(id='A-01', status='verified', evidence='sample checked', evidence_type='run_check')
    assert request('/api/mark', body, data['author_token'], identity=identity)[0] == 400


def test_stale_browser_cannot_overwrite_new_evidence(http_demo):
    request, _ = http_demo
    sid, author, shared, identity = publish(request)
    receiver_identity=request('/api/login', {'member':'Cactex'})[1]['login_token']
    mark = {'session':sid, 'revision':shared['revision'], 'id':'A-01',
            'status':'mismatch', 'evidence':'First receiver result', 'evidence_type':'run_check'}
    assert request('/api/mark', mark, shared['receiver_token'], identity=receiver_identity)[0] == 200
    stale = {'session':sid, 'revision':shared['revision'], 'items':shared['items'],
             'reviewed_ids':[i['id'] for i in shared['items']]}
    assert request('/api/review', stale, author, identity=identity)[0] == 409
    mark['evidence'] = 'Stale overwrite'
    assert request('/api/mark', mark, shared['receiver_token'], identity=receiver_identity)[0] == 409
    seen = request('/api/session/'+sid, token=author, identity=identity)[1]
    assert seen['items'][0]['evidence'] == 'First receiver result'
    assert request('/api/review', {'session':sid, 'items':[]}, author, identity=identity)[0] == 409


def test_author_edits_suspend_receiver_until_reviewed_again(http_demo):
    request, _ = http_demo
    sid, author, shared, identity = publish(request)
    items = shared['items']
    items[0]['assumption'] = 'Changed meaning'
    status, changed = request('/api/review', {'session':sid, 'revision':shared['revision'],
        'items':items, 'reviewed_ids':[]}, author, identity=identity)
    assert status == 200 and changed['stage'] == 2
    receiver_identity=request('/api/login', {'member':'Cactex'})[1]['login_token']
    status, seen = request('/api/session/'+sid, token=shared['receiver_token'], identity=receiver_identity)
    assert status == 200 and not seen['reviewed_ids']
    mark = {'session':sid, 'revision':seen['revision'], 'id':'A-01',
            'status':'verified', 'evidence':'Old meaning', 'evidence_type':'run_check'}
    assert request('/api/mark', mark, shared['receiver_token'], identity=receiver_identity)[0] == 400


def test_cross_origin_request_rejected(http_demo):
    request, _ = http_demo
    assert request('/api/scan', {}, origin='https://other.example')[0] == 403


def test_frontend_two_contexts_with_real_http(http_demo):
    if not shutil.which('node'):
        pytest.skip('Node is required for the frontend logic integration check')
    request, _ = http_demo
    result = subprocess.run(['node', 'tests/demo_sharing_ui.cjs', request.base_url],
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_creation_key_gate_and_configured_origin(tmp_path):
    httpd = server.ThreadingHTTPServer(('127.0.0.1', 0),
        server.handler(server.Workspace(tmp_path), 'https://demo.example', 'test-create-pass'))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        def login():
            req = Request(f'http://127.0.0.1:{httpd.server_port}/api/login',
                data=json.dumps({'member':'bonginn','access_code':'test-create-pass'}).encode(), headers={
                'Host':'demo.example', 'Origin':'https://demo.example', 'Content-Type':'application/json'})
            with urlopen(req, timeout=10) as response:
                return json.load(response)['login_token']
        def post(key):
            req = Request(f'http://127.0.0.1:{httpd.server_port}/api/scan', data=b'{}', headers={
                'Host':'demo.example', 'Origin':'https://demo.example',
                'Content-Type':'application/json', 'X-Create-Key':key,
                **({'X-Demo-Identity':login()} if key=='test-create-pass' else {})})
            try:
                response = urlopen(req, timeout=10)
            except HTTPError as error:
                response = error
            with response:
                return response.status
        assert post('') == 403
        assert post('wrong') == 403
        assert post('test-create-pass') == 200
    finally:
        httpd.shutdown(); httpd.server_close(); thread.join(timeout=5)

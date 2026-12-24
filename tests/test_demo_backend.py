"""Real module integration, including writer round-trip and human mark."""
import importlib.util
from pathlib import Path
import pytest
from handoff import writer

spec = importlib.util.spec_from_file_location('demo_server', Path(__file__).parents[1]/'demo/server.py')
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


def test_scan_review_mark_export_round_trip(tmp_path):
    workspace = server.Workspace(tmp_path)
    data, status = workspace.scan({'mode':'fixture'})
    assert status == 200 and len(data['items']) == 3
    assert data['files'] and data['hits']
    sid = data['session']
    path = tmp_path/sid/'HANDOFF.md'
    assert len(writer.parse(str(path))) == 3
    items = data['items']
    removed = items.pop()
    reviewed = workspace.review({'session':sid,'items':items,'removed':[removed]})
    assert len(reviewed['items']) == 2
    assert (tmp_path/sid/'review.json').exists()
    marked = workspace.mark({'session':sid,'id':items[0]['id'],'status':'mismatch',
                            'evidence':'sample.json contains 120 records','evidence_type':'inspect_sample'})
    assert marked['items'][0]['status'] == 'mismatch'
    assert 'sample.json contains 120 records' in marked['markdown']
    assert writer.parse(str(path))[1].status == 'uncertain'
    items = marked['items']
    items[0]['assumption'] = 'Edited assumption'
    reset = workspace.review({'session':sid,'items':items})
    assert reset['items'][0]['status'] == 'uncertain'
    assert reset['items'][0]['evidence'] == ''


@pytest.mark.parametrize('path',['../outside.py','/tmp/outside.py','a/../../outside.py'])
def test_upload_cannot_escape_workspace(tmp_path,path):
    workspace = server.Workspace(tmp_path)
    with pytest.raises(ValueError):
        workspace.scan({'mode':'gemini','files':[{'path':path,'text':'print(1)'}]})


def test_failed_mark_keeps_file_unchanged(tmp_path):
    workspace = server.Workspace(tmp_path)
    data,_ = workspace.scan({})
    path = tmp_path/data['session']/'HANDOFF.md'
    before = path.read_bytes()
    for item_id,status,evidence in [('A-99','verified','source result'),('A-01','bad','source result'),('A-01','verified',' ')]:
        with pytest.raises(ValueError):
            writer.mark(str(path),item_id,status,evidence)
        assert path.read_bytes() == before


def test_live_mode_filters_secrets_before_drafter(tmp_path, monkeypatch):
    from dataclasses import replace
    from handoff.fakes import FAKE_RESULT
    from handoff.models import DraftResult
    observed = []
    def model(files,hits,fake=False):
        observed.extend(files)
        assert fake is False
        return DraftResult([replace(FAKE_RESULT.items[0], file='safe.py', line=1)])
    monkeypatch.setattr(server.drafter,'draft',model)
    data,status = server.Workspace(tmp_path).scan({'mode':'gemini','files':[
        {'path':'safe.py','text':'print(1)'},
        {'path':'secret.py','text':'API_KEY=synthetic-test-value'}]})
    assert status == 200
    assert [f.path for f in observed] == ['safe.py']
    assert data['skipped'] == ['secret.py']
    assert 'synthetic-test-value' not in data['markdown']


def test_workspace_resolves_symlink_container(tmp_path):
    link = tmp_path/'alias'
    target = tmp_path/'real'
    target.mkdir()
    link.symlink_to(target, target_is_directory=True)
    workspace = server.Workspace(link)
    data,status = workspace.scan({})
    assert status == 200 and len(data['items']) == 3


@pytest.mark.parametrize('inside_project', [True, False])
def test_uploaded_paths_rebased_with_internal_or_external_storage(tmp_path, monkeypatch, inside_project):
    from dataclasses import replace
    from handoff.fakes import FAKE_RESULT
    from handoff.models import DraftResult

    project = tmp_path / 'project'
    project.mkdir()
    monkeypatch.chdir(project)
    root = Path('.handoff-demo-data') if inside_project else tmp_path / 'external-data'
    seen = []

    def draft(files, hits, fake=False):
        assert not fake
        seen.extend(f.path for f in files)
        return DraftResult([replace(FAKE_RESULT.items[0], file='checks/verify_response.py', line=1)])

    monkeypatch.setattr(server.drafter, 'draft', draft)
    workspace = server.Workspace(root)
    data, status = workspace.scan({'mode':'gemini', 'files':[
        {'path':'checks/verify_response.py', 'text':'print(1)'},
        {'path':'.env', 'text':'PRIVATE=synthetic'},
    ]})
    assert status == 200
    assert seen == ['checks/verify_response.py']
    assert data['files'][0]['path'] == 'checks/verify_response.py'
    assert data['skipped'] == ['.env']
    assert not (workspace.root/data['session']/'source'/'.env').exists()
    restored = server.Workspace(root).snapshot(data['session'])
    assert restored['files'] == data['files']


@pytest.mark.parametrize('message,kind',[
    ('GEMINI_API_KEY is not set.','missing_key'),
    ('the Gemini API returned 429: quota details','quota'),
    ('the Gemini API returned 503: busy details','busy'),
    ('the Gemini API returned 504: deadline','timeout'),
    ('the Gemini API returned 403: permission','authentication'),
    ('the Gemini API returned 404: model','model'),
    ('could not reach the Gemini API: timed out','timeout'),
    ("Gemini\'s answer did not match the expected format",'output_format'),
])
def test_draft_failure_reports_safe_reason_and_preserves_hits(tmp_path,monkeypatch,message,kind):
    marker='synthetic-private-prompt-and-key'
    def fail(*args,**kwargs):
        raise server.drafter.DrafterError(message+' '+marker)
    monkeypatch.setattr(server.drafter,'draft',fail)
    workspace=server.Workspace(tmp_path)
    data,status=workspace.scan({'mode':'gemini'})
    assert status==502 and data['error_kind']==kind
    assert marker not in str(data)
    assert data['hits']
    assert not list(tmp_path.rglob('HANDOFF.md'))
    assert not workspace.sessions


def test_503_retry_once_keeps_uploaded_sources_and_final_reason(tmp_path,monkeypatch):
    calls=[]
    def busy(files,*args,**kwargs):
        calls.append(files)
        raise server.drafter.DrafterError('the Gemini API returned 503: unavailable')
    monkeypatch.setattr(server.drafter,'draft',busy)
    monkeypatch.setattr(server.time,'sleep',lambda _:None)
    data,status=server.Workspace(tmp_path).scan({'mode':'gemini','files':[{'path':'actual.py','text':'print(1)'}]})
    assert status==502 and data['attempts']==2 and len(calls)==2
    assert data['api_status']==503 and data['error_kind']=='busy'
    assert [f['path'] for f in data['files']]==['actual.py']
    assert not list(tmp_path.rglob('HANDOFF.md'))


def test_503_retry_can_recover(tmp_path,monkeypatch):
    from handoff.fakes import FAKE_RESULT
    from copy import deepcopy
    calls=[]
    def recover(*args,**kwargs):
        calls.append(1)
        if len(calls)==1:
            raise server.drafter.DrafterError('the Gemini API returned 503: unavailable')
        return deepcopy(FAKE_RESULT)
    monkeypatch.setattr(server.drafter,'draft',recover)
    monkeypatch.setattr(server.time,'sleep',lambda _:None)
    data,status=server.Workspace(tmp_path).scan({'mode':'gemini'})
    assert status==200 and len(calls)==2 and data['items']

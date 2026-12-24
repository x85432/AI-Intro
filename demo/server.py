"""Shared handoff demo adapter. Run one process with a persistent data directory."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
from pathlib import Path, PurePosixPath
import sys
import os
import secrets
from urllib.parse import urlsplit
import threading
import uuid
import time
import random

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from handoff import detector, drafter, filters, inputs, writer
from handoff.fakes import FAKE_FILES
from handoff.models import Assumption, DraftResult, SourceFile, MockHit, CoverageCell


def draft_failure(error):
    """Classify failures without echoing SDK messages, prompts or credentials."""
    message = str(error).lower()
    match = re.search(r'gemini api returned (\d{3})', message)
    code = int(match.group(1)) if match else None
    if 'is not set' in message:
        kind, detail = 'missing_key', '後端未設定 GEMINI_API_KEY 或 GOOGLE_API_KEY；設定後重新啟動後端。'
    elif code in (401, 403):
        kind, detail = 'authentication', 'API 驗證或權限被拒絕；請確認 key 與專案權限。'
    elif code == 429:
        kind, detail = 'quota', 'API 速率或配額限制；請稍後重試或確認專案配額。'
    elif code == 404:
        kind, detail = 'model', '找不到指定模型；請確認 HANDOFF_MODEL 與 key 可用的模型。'
    elif code == 503:
        kind, detail = 'busy', '模型服務暫時忙碌；請稍後重試。'
    elif code == 504 or 'timeout' in message or 'timed out' in message:
        kind, detail = 'timeout', '模型回應逾時；可減少輸入檔案後重試。'
    elif code == 400:
        kind, detail = 'request', 'API 拒絕這次請求；請確認模型支援目前的 structured-output 設定。'
    elif 'expected format' in message:
        kind, detail = 'output_format', '模型回傳內容不符合預期 JSON 格式；請重試或縮小輸入。'
    elif 'cut off' in message:
        kind, detail = 'truncated', '模型輸出被截斷；請減少輸入檔案後重試。'
    elif 'refused' in message:
        kind, detail = 'refused', '模型拒絕分析這次輸入；請檢查並縮小檔案範圍。'
    elif 'no answer' in message or 'empty answer' in message:
        kind, detail = 'empty_output', '模型沒有回傳內容；請稍後重試。'
    elif 'too large' in message:
        kind, detail = 'input_size', '輸入超過 drafter 大小限制；請減少檔案。'
    elif 'could not reach' in message:
        kind, detail = 'network', '無法連到 Gemini；請檢查網路或代理連線。'
    elif 'not installed' in message:
        kind, detail = 'dependency', '後端缺少 google-genai；請安裝 requirements.txt。'
    else:
        kind, detail = 'unknown', '草稿產生失敗，原因尚未分類；請檢查後端與輸入後重試。'
    return {'error': detail + ' 沒有寫入部分 HANDOFF.md。', 'error_kind': kind,
            'api_status': code}


class Workspace:
    MEMBERS = {
        'x85432': '吳弘叡',
        'bonginn': '鐘邦郡',
        'DanielTeng0811': '鄧皓澤',
        'Cactex': '方騏為',
    }

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.sessions = {}
        self.lock = threading.RLock()
        self.identity_tokens = {}
        self.identity_file = self.root/'demo-identities.json'
        self.notification_file = self.root/'demo-notifications.json'
        self.notifications = []
        try:
            saved = json.loads(self.identity_file.read_text(encoding='utf-8'))
            self.identity_tokens = {token: member for token, member in saved.items()
                                    if member in self.MEMBERS and isinstance(token, str)}
        except (FileNotFoundError, ValueError, OSError):
            pass
        try:
            saved_notifications = json.loads(self.notification_file.read_text(encoding='utf-8'))
            if isinstance(saved_notifications, list):
                self.notifications = [item for item in saved_notifications if isinstance(item, dict)]
        except (FileNotFoundError, ValueError, OSError):
            pass

    def login(self, member, access_code, create_key):
        if member not in self.MEMBERS:
            raise PermissionError('請選擇有效的組員帳號。')
        if create_key and (not isinstance(access_code, str)
                           or not secrets.compare_digest(access_code, create_key)):
            raise PermissionError('登入存取碼不正確。')
        token = secrets.token_urlsafe(32)
        self.identity_tokens[token] = member
        writer._atomic_write(str(self.identity_file), json.dumps(self.identity_tokens))
        os.chmod(self.identity_file, 0o600)
        return {'login_token': token, 'member': member, 'name': self.MEMBERS[member],
                'members': [{'id': key, 'name': value} for key, value in self.MEMBERS.items()]}

    def accept_invite(self, sid, invite_token):
        s = self._get(sid)
        if (not s.get('receiver_token') or not isinstance(invite_token, str)
                or not secrets.compare_digest(invite_token, s['receiver_token'])):
            raise PermissionError('這個交接邀請無效或已被作者重新指定。')
        member = s.get('receiver_member')
        if member not in self.MEMBERS:
            raise PermissionError('這份交接尚未指定接收者。')
        token = secrets.token_urlsafe(32)
        self.identity_tokens[token] = member
        writer._atomic_write(str(self.identity_file), json.dumps(self.identity_tokens))
        os.chmod(self.identity_file, 0o600)
        return {'login_token': token, 'member': member, 'name': self.MEMBERS[member]}

    def inbox(self, member):
        if member not in self.MEMBERS:
            raise PermissionError('請先登入組員帳號。')
        return {'member': member, 'notifications': [
            {**item, 'receiver_token': self._get(item['session']).get('receiver_token')}
            for item in reversed(self.notifications) if item.get('recipient') == member
            and item.get('session') and self._get(item['session']).get('receiver_member') == member
        ]}

    def read_notification(self, notification_id, member):
        if member not in self.MEMBERS:
            raise PermissionError('請先登入組員帳號。')
        for item in self.notifications:
            if item.get('id') == notification_id and item.get('recipient') == member:
                item['read'] = True
                writer._atomic_write(str(self.notification_file),
                                     json.dumps(self.notifications, ensure_ascii=False))
                os.chmod(self.notification_file, 0o600)
                return {'ok': True}
        raise KeyError('notification')

    def identity(self, token):
        return self.identity_tokens.get(token)

    def logout(self, token):
        if token in self.identity_tokens:
            remaining = self.identity_tokens.copy()
            del remaining[token]
            writer._atomic_write(str(self.identity_file), json.dumps(remaining))
            self.identity_tokens = remaining

    def scan(self, body, member='bonginn'):
        mode = body.get('mode', 'fixture')
        if mode not in ('fixture', 'gemini'):
            raise ValueError('Unknown model mode')
        files = body.get('files')
        if mode == 'fixture' and files:
            raise ValueError('自選檔案請使用 Gemini 模式；測試輸出僅對應內建測試檔案。')
        sid = uuid.uuid4().hex
        folder = self.root / sid
        source = folder / 'source'
        source.mkdir(parents=True)
        raw = files if files else [asdict(f) for f in FAKE_FILES]
        if not isinstance(raw, list) or not raw or len(raw) > 100:
            raise ValueError('Select 1–100 text files')
        seen = set()
        for f in raw:
            name = f['path']
            relative = PurePosixPath(name)
            if (not isinstance(name, str) or '\\' in name or relative.is_absolute()
                    or '..' in relative.parts or ':' in name or name in seen):
                raise ValueError('Invalid or duplicate relative file path')
            seen.add(name)
            target = source.joinpath(*relative.parts)
            if target == source:
                raise ValueError('File path required')
            text = f['text']
            if not isinstance(text, str) or len(text.encode()) > 1_048_576:
                raise ValueError('Text file exceeds 1 MiB')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding='utf-8')
        collected = inputs.collect([str(source)])
        for f in collected:
            # collect() displays in-project files relative to cwd, but external
            # files as absolute paths. Normalize both before rebasing to source.
            f.path = Path(f.path).resolve().relative_to(source).as_posix()
        kept, skipped = filters.split_sensitive(collected)
        for name in skipped:
            (source / name).unlink(missing_ok=True)
        if not kept:
            raise ValueError('No scannable files remain after filtering')
        hits = detector.detect(kept)
        for attempt in range(2):
            try:
                result = drafter.draft(kept, hits, fake=mode == 'fixture')
                break
            except drafter.DrafterError as error:
                failure = draft_failure(error)
                if failure['api_status'] == 503 and mode == 'gemini' and attempt == 0:
                    time.sleep(2 + random.uniform(0, 1))
                    continue
                return {**failure, 'attempts': attempt + 1, 'mode': mode,
                        'files': [asdict(f) for f in kept],
                        'hits': [asdict(h) for h in hits], 'skipped': skipped}, 502
        writer.write(result, str(folder/'HANDOFF.md'), [f.path for f in kept])
        session = {'folder': folder, 'result': result, 'files': kept, 'skipped': skipped,
                   'hits': hits, 'mode': mode, 'removed': [], 'events': [],
                   'author_token': secrets.token_urlsafe(32), 'author_member': member,
                   'receiver_member': None, 'receiver_token': None,
                   'revision': 1, 'stage': 2, 'reviewed_ids': []}
        with (folder/'HANDOFF.md').open('a',encoding='utf-8') as stream:
            stream.write('\n## 執行資訊\n模式：'+('固定測試輸出（非 Gemini 推論）' if mode=='fixture' else 'Gemini 實際推論')+'；其他 pipeline 步驟由 Python 實際執行。\n')
        self.sessions[sid] = session
        self._save(sid)
        return {**self.snapshot(sid), 'author_token': session['author_token']}, 200

    def _get(self, sid):
        if not isinstance(sid, str) or not re.fullmatch(r'[0-9a-f]{32}', sid):
            raise KeyError('session')
        if sid not in self.sessions:
            folder = self.root / sid
            try:
                raw = json.loads((folder/'session.json').read_text(encoding='utf-8'))
            except FileNotFoundError:
                raise KeyError('session') from None
            self.sessions[sid] = {
                **raw, 'folder': folder,
                'result': DraftResult([Assumption(**i) for i in raw['result']['items']],
                                      [CoverageCell(**c) for c in raw['result']['coverage']]),
                'files': [SourceFile(**f) for f in raw['files']],
                'hits': [MockHit(**h) for h in raw['hits']],
            }
            # session.json is the committed record, including its Markdown snapshot.
            writer._atomic_write(str(folder/'HANDOFF.md'), raw['markdown'])
        return self.sessions[sid]

    def _save(self, sid):
        s = self.sessions[sid]
        raw = {k: v for k, v in s.items() if k not in ('folder', 'result', 'files', 'hits', 'markdown')}
        raw.update(result=asdict(s['result']), files=[asdict(f) for f in s['files']],
                   hits=[asdict(h) for h in s['hits']],
                   markdown=(s['folder']/'HANDOFF.md').read_text(encoding='utf-8'))
        writer._atomic_write(str(s['folder']/'session.json'), json.dumps(raw, ensure_ascii=False))

    def authorize(self, sid, token, member=None, author_only=False):
        s = self._get(sid)
        if (isinstance(token, str) and secrets.compare_digest(token, s['author_token'])
                and member == s.get('author_member')):
            return 'author'
        if (not author_only and s.get('receiver_token') and isinstance(token, str)
                and secrets.compare_digest(token, s['receiver_token'])
                and member == s.get('receiver_member')):
            return 'receiver'
        raise PermissionError('目前登入帳號不是這份交接指定的作者或接收者。')

    def check_revision(self, body):
        s = self._get(body.get('session'))
        if type(body.get('revision')) is not int or body['revision'] != s['revision']:
            raise ConflictError('清單已在另一個畫面更新。請先按「更新共用資料」，再重新操作。')

    def share(self, body):
        sid = body['session']; s = self._get(sid)
        if not s['result'].items or set(s['reviewed_ids']) != {i.id for i in s['result'].items}:
            raise ValueError('請先完成所有保留項目的作者審查。')
        receiver = body.get('receiver_member')
        if receiver not in self.MEMBERS or receiver == s.get('author_member'):
            raise ValueError('請選擇另一位有效的組員作為接收者。')
        if s.get('receiver_member') != receiver:
            s['receiver_token'] = secrets.token_urlsafe(32)
            s['receiver_member'] = receiver
        elif not s['receiver_token']:
            s['receiver_token'] = secrets.token_urlsafe(32)
        s['stage'] = 3
        s['revision'] += 1
        self._save(sid)
        self.notifications.append({'id': secrets.token_hex(12), 'session': sid,
            'sender': s.get('author_member'), 'recipient': receiver,
            'created_at': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()),
            'read': False, 'summary': f"{self.MEMBERS.get(s.get('author_member'), '組員')} 指派了一份交接給你"})
        writer._atomic_write(str(self.notification_file),
                             json.dumps(self.notifications, ensure_ascii=False))
        os.chmod(self.notification_file, 0o600)
        return {**self.snapshot(sid), 'receiver_token': s['receiver_token']}

    @staticmethod
    def _form_item(item):
        # writer.mark stores the actual method in the evidence, separately
        # from the suggested verify_type. Keep the prefix out of editable text.
        data = asdict(item)
        match = re.match(r"^\[(inspect_sample|run_check|ask_owner)\] ", item.evidence)
        if match:
            data['verify_type'] = match[1]
            data['evidence'] = item.evidence[match.end():]
        return data

    def snapshot(self, sid):
        s = self._get(sid)
        return {'session': sid, 'mode': s['mode'], 'revision': s['revision'],
                'stage': s['stage'], 'reviewed_ids': s['reviewed_ids'],
                'shared': bool(s['receiver_token']), 'author_member': s.get('author_member'),
                'receiver_member': s.get('receiver_member'), 'removed': s['removed'], 'events': s['events'], 'items': [self._form_item(i) for i in writer.parse(str(s['folder']/'HANDOFF.md'))],
                'files': [asdict(f) for f in s['files']], 'skipped': s['skipped'],
                'hits': [asdict(h) for h in s['hits']],
                'markdown': (s['folder']/'HANDOFF.md').read_text(encoding='utf-8')}

    def review(self, body):
        sid = body['session']; s = self._get(sid)
        previous = {i.id: i for i in s['result'].items}
        items = []
        for raw in body['items']:
            item = Assumption(**raw)
            old = previous.get(item.id)
            # Author changes cannot manufacture verified statuses or evidence.
            if old is None or any(getattr(old, k) != getattr(item, k) for k in
                                  ('assumption','file','line','category','question','impact','verify_step')):
                item.status, item.evidence = 'uncertain', ''
            else:
                item.status, item.evidence = old.status, old.evidence
            items.append(item)
        ids = {i.id for i in items}
        if len(ids) != len(items):
            raise ValueError('Duplicate item IDs')
        reviewed_ids = body.get('reviewed_ids', [])
        if not isinstance(reviewed_ids, list) or any(i not in ids for i in reviewed_ids):
            raise ValueError('Invalid reviewed item IDs')
        coverage = [c for c in s['result'].coverage if c.item_id is None or c.item_id in {i.id for i in items}]
        result = DraftResult(items, coverage)
        writer.write(result, str(s['folder']/'HANDOFF.md'), [f.path for f in s['files']], force=True)
        s['result'] = result
        # Companion review record, separate from the strict writer format.
        audit = {'removed': body.get('removed', []), 'events': body.get('events', [])}
        s['removed'], s['events'] = audit['removed'], audit['events']
        s['reviewed_ids'] = list(dict.fromkeys(reviewed_ids))
        s['stage'] = 2
        s['revision'] += 1
        (s['folder']/'review.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding='utf-8')
        safe = lambda value: str(value).replace('\r',' ').replace('\n',' ')
        lines = ['','## 執行資訊','模式：'+('固定測試輸出（非 Gemini 推論）' if s['mode']=='fixture' else 'Gemini 實際推論'),'','## 作者審查紀錄（UI）']
        for item in audit['removed']:
            lines.append('- 移除 '+safe(item.get('id',''))+'：'+safe(item.get('reason','')))
        for entry in audit['events']:
            lines.append('- '+safe(entry.get('role',''))+'：'+safe(entry.get('text','')))
        path = s['folder']/'HANDOFF.md'
        writer._atomic_write(str(path), path.read_text(encoding='utf-8')+'\n'.join(lines)+'\n')
        self._save(sid)
        return self.snapshot(sid)

    def mark(self, body):
        s = self._get(body['session'])
        writer.mark(str(s['folder']/'HANDOFF.md'), body['id'], body['status'],
                    body['evidence'], body['evidence_type'])
        s['result'].items = writer.parse(str(s['folder']/'HANDOFF.md'))
        s['events'].append({'role': 'receiver', 'text': f"驗證 {body['id']}：{body['status']}"})
        s['revision'] += 1
        self._save(body['session'])
        return self.snapshot(body['session'])


class ConflictError(ValueError):
    pass


def handler(workspace, public_origin=None, create_key=None):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send_json(self, value, status=200):
            data = json.dumps(value, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.end_headers(); self.wfile.write(data)

        def token(self):
            value = self.headers.get('Authorization', '')
            return value[7:] if value.startswith('Bearer ') else ''

        def member(self):
            return workspace.identity(self.headers.get('X-Demo-Identity', ''))

        def valid_origin(self):
            expected = public_origin or f'http://127.0.0.1:{self.server.server_port}'
            return (self.headers.get('Host', '') == urlsplit(expected).netloc
                    and self.headers.get('Origin', expected) == expected)

        def do_GET(self):
            if not self.valid_origin():
                self.send_json({'error':'Same-origin request required'}, 403); return
            if self.path == '/api/sample':
                self.send_json({'files':[asdict(f) for f in FAKE_FILES]}); return
            if self.path == '/api/health':
                self.send_json({'backend': True, 'create_key_required': bool(create_key),
                    'members': [{'id': key, 'name': value} for key, value in workspace.MEMBERS.items()]}); return
            if self.path == '/api/inbox':
                try:
                    with workspace.lock:
                        self.send_json(workspace.inbox(self.member()))
                except PermissionError as error:
                    self.send_json({'error':str(error)},403)
                except (ValueError, OSError, KeyError):
                    self.send_json({'error':'通知資料暫時無法讀取。'},500)
                return
            if self.path.startswith('/api/session/'):
                try:
                    with workspace.lock:
                        sid = self.path.rsplit('/',1)[-1]
                        role = workspace.authorize(sid, self.token(), self.member())
                        self.send_json({**workspace.snapshot(sid), 'access_role': role})
                except PermissionError as error:
                    self.send_json({'error':str(error)},403)
                except KeyError:
                    self.send_json({'error':'工作階段已失效，請重新掃描。'},404)
                except (ValueError, OSError):
                    self.send_json({'error':'交接資料無法讀取，請聯絡作者。'},500)
                return
            name = self.path.split('?',1)[0].lstrip('/') or 'index.html'
            mime = {'index.html':'text/html; charset=utf-8', 'app.js':'text/javascript; charset=utf-8', 'styles.css':'text/css; charset=utf-8'}
            if name not in mime:
                self.send_error(404); return
            data = (Path(__file__).parent/name).read_bytes()
            self.send_response(200); self.send_header('Content-Type', mime[name]); self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.end_headers(); self.wfile.write(data)

        def do_POST(self):
            # Restrict requests to the explicitly configured browser origin.
            if not self.valid_origin():
                self.send_json({'error':'Same-origin request required'},403); return
            try:
                size = int(self.headers.get('Content-Length','0'))
                if not 0 < size <= 4_000_000 or self.headers.get('Content-Type','').split(';')[0] != 'application/json':
                    raise ValueError('JSON body required; maximum 4 MB')
                body = json.loads(self.rfile.read(size))
                with workspace.lock:
                    if self.path == '/api/logout':
                        workspace.logout(self.headers.get('X-Demo-Identity', ''))
                        self.send_json({'ok': True}); return
                    if self.path == '/api/login':
                        self.send_json(workspace.login(body.get('member'), body.get('access_code', ''), create_key)); return
                    if self.path == '/api/accept-invite':
                        self.send_json(workspace.accept_invite(body.get('session'), body.get('invite_token', ''))); return
                    if self.path == '/api/inbox/read':
                        self.send_json(workspace.read_notification(body.get('notification'), self.member())); return
                    if self.path in ('/api/scan', '/api/integration') and create_key:
                        if not secrets.compare_digest(self.headers.get('X-Create-Key', ''), create_key):
                            raise PermissionError('請先輸入建立交接所需的展示存取碼。')
                    if self.path in ('/api/review', '/api/share', '/api/mark'):
                        workspace.authorize(body.get('session'), self.token(),
                                            self.member(), author_only=self.path != '/api/mark')
                        workspace.check_revision(body)
                        if self.path == '/api/mark' and workspace._get(body['session'])['stage'] < 3:
                            raise ValueError('作者尚未交出清單，暫時不能驗證。')
                    if self.path == '/api/integration':
                        from datetime import datetime
                        payload = {'device_id':'sensor-07','value':23.6,'timestamp':'2026-12-12T08:00:00+00:00'}
                        if body.get('kind') == 'batch': payload = [payload.copy() for _ in range(120)]
                        try:
                            device = payload['device_id']
                            value = float(payload['value'])
                            timestamp = datetime.fromisoformat(payload['timestamp'])
                            self.send_json({'ok':True,'message':'單筆資料成功讀取與解析（Python）'})
                        except (TypeError, ValueError) as error:
                            self.send_json({'ok':False,'message':type(error).__name__+': '+str(error)})
                    elif self.path == '/api/scan':
                        member = self.member()
                        if member not in workspace.MEMBERS:
                            raise PermissionError('請先登入組員帳號，再建立交接。')
                        result, status = workspace.scan(body, member); self.send_json(result,status)
                    elif self.path == '/api/review': self.send_json(workspace.review(body))
                    elif self.path == '/api/share': self.send_json(workspace.share(body))
                    elif self.path == '/api/mark': self.send_json(workspace.mark(body))
                    else: self.send_json({'error':'Unknown endpoint'},404)
            except PermissionError as error:
                self.send_json({'error':str(error)},403)
            except ConflictError as error:
                self.send_json({'error':str(error)},409)
            except KeyError:
                self.send_json({'error':'找不到工作階段或必要欄位，請重新掃描。'},400)
            except (ValueError, TypeError, OSError) as error:
                self.send_json({'error': str(error)},400)
            except Exception:
                self.send_json({'error':'後端執行失敗；沒有回傳敏感內容。'},500)
    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--public-origin', help='Browser origin, e.g. https://demo.example.com')
    parser.add_argument('--data-dir', default=str(ROOT/'.handoff-demo-data'))
    args = parser.parse_args()
    origin = args.public_origin.rstrip('/') if args.public_origin else None
    if origin:
        parsed = urlsplit(origin)
        if parsed.scheme not in ('http', 'https') or not parsed.netloc or parsed.path or parsed.query or parsed.fragment or parsed.username:
            parser.error('--public-origin must be an http(s) origin with no path')
    create_key = os.environ.get('HANDOFF_CREATE_KEY')
    network_access = args.host not in ('127.0.0.1', 'localhost') or (
        origin and urlsplit(origin).hostname not in ('127.0.0.1', 'localhost'))
    if network_access and (not origin or not create_key):
        parser.error('Network access requires --public-origin and HANDOFF_CREATE_KEY')
    directory = Path(args.data_dir).expanduser()
    server = ThreadingHTTPServer((args.host,args.port), handler(Workspace(directory), origin, create_key))
    print(f'Handoff UI: {origin or "http://127.0.0.1:"+str(args.port)} (Ctrl+C to stop)',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__ == '__main__':
    main()

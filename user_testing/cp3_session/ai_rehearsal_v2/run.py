"""AI 預演 v2：接收者問到才回答。不是使用者測試。用法：python3 run.py <空的工作資料夾>"""
import json, random, subprocess, sys, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
REPO = KIT.parent.parent
WORK = Path(sys.argv[1]); WORK.mkdir(parents=True)
N = 3

def show(path):
    return subprocess.run(["git", "-C", str(REPO), "show", f"3d6c44b:{path}"], check=True, capture_output=True, text=True).stdout

def ask(prompt, *extra):
    cmd = ["claude", "-p", "--model", "sonnet", "--setting-sources", "project", "--strict-mcp-config",
           "--disable-slash-commands", "--output-format", "json", "--tools", "", *extra]
    r = subprocess.run(cmd, input=prompt, cwd=WORK, capture_output=True, text=True, timeout=240)
    if r.returncode:
        raise RuntimeError(r.stdout[-500:] + r.stderr[-500:])
    d = json.loads(r.stdout)
    return d["result"], d["session_id"]

code = "\n\n".join(f"### {n}\n```\n{t}\n```" for n, t in [
    ("README.md", (KIT / "project_README.md").read_text()),
    ("trend.py", show("examples/stream_demo/trend.py")),
    ("simulator.py", show("examples/stream_demo/simulator.py")),
    ("fixtures/readings.json", show("examples/stream_demo/fixtures/readings.json"))])
env = (KIT / "real_env/README.md").read_text() + "\n" + (KIT / "real_env/sample.json").read_text()
handoff = (KIT / "ai_rehearsal/2_author_HANDOFF.md").read_text()

P1 = f"""你在一場測試裡扮演工程師。同事用模擬資料寫好了下面的程式，你要負責把它接上正式環境。你還沒看過正式環境，但可以問正式環境的負責人。
看完程式後，寫出你要問負責人的問題，最多 5 題。每題只問一件事。只輸出編號的問題，用中文。

{code}"""
HOST = """你扮演正式環境的負責人，下面是你知道的全部資訊。工程師會問你問題。
規則：只回答被問到的事，簡短回答；沒問到的不要主動提，也不要提醒對方漏問什麼；資訊裡沒有的就說「不清楚」。

{env}

工程師的問題：
{q}"""
P2 = "負責人的回答：\n{a}\n\n你還可以追問，最多 3 題，每題只問一件事。只輸出編號的問題；沒有要問的就寫「沒有」。"
LIST = "負責人的回答：\n{a}\n\n這是程式作者附上的交接清單：\n\n{h}\n\n看完清單後，還有哪些之前沒問過、要問負責人的問題？最多 5 題，每題只問一件事。不要提到清單或項目編號。只輸出編號的問題；沒有就寫「沒有」。"
AGAIN = "負責人的回答：\n{a}\n\n請再看一次程式。還有哪些之前沒問過、要問負責人的問題？最多 5 題，每題只問一件事。只輸出編號的問題；沒有就寫「沒有」。"

def one(i):
    sid = str(uuid.uuid4()); out = {"receiver": i}
    out["q1"], sid = ask(P1, "--session-id", sid)
    out["a1"], _ = ask(HOST.format(env=env, q=out["q1"]))
    out["q2"], sid = ask(P2.format(a=out["a1"]), "--resume", sid)
    out["a2"], _ = ask(HOST.format(env=env, q=out["q2"]))
    with ThreadPoolExecutor(2) as ex:
        a = ex.submit(ask, LIST.format(a=out["a2"], h=handoff), "--resume", sid, "--fork-session")
        b = ex.submit(ask, AGAIN.format(a=out["a2"]), "--resume", sid, "--fork-session")
        out["list"], out["again"] = a.result()[0], b.result()[0]
    return out

with ThreadPoolExecutor(N) as ex:
    runs = list(ex.map(one, range(1, N + 1)))
(HERE / "raw.json").write_text(json.dumps(runs, ensure_ascii=False, indent=1))
for r in runs:
    print(f"\n######## 接收者 {r['receiver']}\n[第一段]\n{r['q1']}\n[追問]\n{r['q2']}")
    arms = ["list", "again"]; random.shuffle(arms)
    r["key"] = dict(zip("XY", arms))
    for k, arm in r["key"].items():
        print(f"[第二段 {k}]\n{r[arm]}")
(WORK / "key.json").write_text(json.dumps([r["key"] for r in runs]))

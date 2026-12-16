#!/usr/bin/env python3
"""라인업 그래픽 웹 화면. 4_ui.bat(또는 py ui.py)으로 실행하면 브라우저가 열림. 이 창을 닫으면 종료."""
import base64, contextlib, io, json, os, re, sys, tempfile, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import lineup as L
import ocr

PORT = 8765
state = {"job": None, "log": [], "stop": threading.Event()}
lock = threading.Lock()


class Log(io.TextIOBase):
    """print 내용을 콘솔과 화면 기록에 함께 남김"""
    def write(self, s):
        sys.__stdout__.write(s)
        with lock:
            state["log"].append(s)
            del state["log"][:-2000]
        return len(s)


def run(name, fn):
    """작업은 한 번에 하나만. 이미 돌고 있으면 False"""
    with lock:
        if state["job"]:
            return False
        state["job"], state["log"], state["stop"] = name, [], threading.Event()

    def go():
        with contextlib.redirect_stdout(Log()):
            try:
                fn()
            except SystemExit:
                print("[오류] 입력값을 확인하세요.")
            except Exception as ex:
                print("[오류]", ex)
            print("— 끝 —")
        state["job"] = None
    threading.Thread(target=go, daemon=True).start()
    return True


def job(path, d):
    opts = [f"--{k}={d[k]}" for k in ("team", "formation", "opponent", "comp", "info") if d.get(k)]
    if path == "/watch":
        def fn():
            a = L.args_for(["watch", *opts] + ([f"--kickoff={d['kickoff']}"] if d.get("kickoff") else []))
            a.stop, a.now = state["stop"], True
            L.watch(a)
        return "감시", fn
    if path == "/url":
        return "기사", lambda: L.from_url(d.get("url", "").strip(), L.args_for(["url", "-", *opts]))
    if path == "/text":
        return "명단", lambda: L.finish(L.build(d.get("text", ""), L.args_for(["text", "-", *opts])))
    return None, None


def read_lineup_image(d):
    """붙여넣은 이미지(data URL) -> 명단 글자. 작업 칸과 별개로 바로 답함(몇 초 걸림)"""
    try:
        raw = base64.b64decode(d.get("image", "").split(",", 1)[-1], validate=True)
    except ValueError:
        return {"error": "이미지를 읽지 못했습니다."}
    if not raw.startswith(ocr.MAGIC):
        return {"error": "PNG·JPG·GIF·BMP·WEBP 이미지만 됩니다."}
    fd, path = tempfile.mkstemp(suffix=".img")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
        team, text, warn = ocr.lineup_text(path, d.get("team") or None)
        return {"team": team, "text": text, "warn": warn}
    except Exception as ex:
        return {"error": str(ex)}
    finally:
        os.remove(path)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            forms = "".join(f"<option>{f}</option>" for f in L.SLOTS)
            note = lambda c: " (자동 감시 가능)" if c["lists"] else " (명단 붙여넣기만: 구단 약관)" if not c["site"] else ""
            teams = "".join(f'<option value="{t}" data-w="{1 if c["lists"] else ""}">{c["name"]}{note(c)}</option>'
                            for t, c in L.CLUBS.items())
            page = PAGE.replace("<!--FORMS-->", forms).replace("<!--TEAMS-->", teams)
            return self.send(200, page.encode(), "text/html; charset=utf-8")
        if self.path == "/status":
            pngs = sorted(L.OUT.glob("*.png"))  # 파일 이름이 시각이라 이름순 = 시간순
            with lock:
                log = "".join(state["log"])[-20000:]
            body = {"job": state["job"], "log": log, "png": pngs[-1].name if pngs else None}
            return self.send(200, json.dumps(body, ensure_ascii=False).encode())
        m = re.fullmatch(r"/output/(\d{8}_\d{6}\.png)(\?.*)?", self.path)
        if m and (L.OUT / m[1]).is_file():
            return self.send(200, (L.OUT / m[1]).read_bytes(), "image/png")
        self.send(404, b"{}")

    def do_POST(self):
        # JSON만 받음: 다른 사이트가 브라우저를 통해 몰래 보내는 요청은 사전 확인에서 막힘
        if self.headers.get("Content-Type") != "application/json":
            return self.send(403, b"{}")
        size = int(self.headers.get("Content-Length") or 0)
        if size > 25_000_000:  # 이미지(base64)도 이 정도면 충분
            return self.send(413, b"{}")
        try:
            d = json.loads(self.rfile.read(size) or b"{}")
        except ValueError:
            return self.send(400, b"{}")
        if self.path == "/ocr":
            return self.send(200, json.dumps(read_lineup_image(d), ensure_ascii=False).encode())
        if self.path == "/stop":
            state["stop"].set()
            return self.send(200, b"{}")
        if self.path == "/open":
            L.OUT.mkdir(exist_ok=True)
            os.startfile(L.OUT)
            return self.send(200, b"{}")
        name, fn = job(self.path, d)
        if not fn:
            return self.send(404, b"{}")
        ok = run(name, fn)
        self.send(200 if ok else 409, json.dumps({"ok": ok}).encode())


PAGE = """<!doctype html><html lang="ko"><meta charset="utf-8"><title>라인업 그래픽</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;font:15px/1.5 system-ui,'Malgun Gothic',sans-serif;background:#1a0508;color:#f3dde0}
main{display:grid;grid-template-columns:minmax(320px,440px) 1fr;gap:24px;padding:24px;max-width:1300px;margin:auto}
h1{margin:0 0 4px;font-size:22px;color:#fff}h2{margin:0 0 10px;font-size:16px;color:#fff}
section{background:#2a0a10;border:1px solid #4a1520;border-radius:10px;padding:16px;margin-bottom:16px}
label{display:block;margin:8px 0 4px;font-size:13px;color:#d9b8be}
input,select,textarea{width:100%;box-sizing:border-box;padding:8px;border-radius:6px;border:1px solid #5a2030;background:#14040a;color:#fff;font:inherit}
textarea{height:90px;resize:vertical}
button{margin-top:10px;padding:9px 14px;border:0;border-radius:6px;background:#be0f2b;color:#fff;font:inherit;font-weight:600;cursor:pointer}
button.sub{background:#4a1520}button:disabled{opacity:.45;cursor:default}
.row{display:flex;gap:8px}.row>*{flex:1}
#st{font-weight:600;color:#fff}pre{white-space:pre-wrap;max-height:260px;overflow:auto;margin:0;font:13px/1.5 Consolas,monospace;color:#e8cfd3}
#img{max-width:100%;max-height:calc(100vh - 140px);display:block;border-radius:6px}
@media(max-width:800px){main{grid-template-columns:1fr}}
</style><main><div>
<h1>라인업 그래픽</h1><p id="st">상태 확인 중…</p>
<section><h2>공통 (비워 두면 자동)</h2>
<label for="team">팀 (기사 주소로 만들 때는 주소를 보고 자동으로 고름)</label><select id="team"><!--TEAMS--></select>
<div class="row"><div><label for="opponent">상대</label><input id="opponent" placeholder="기사 제목에서"></div>
<div><label for="formation">포메이션</label><select id="formation"><option value="">자동 추정</option><!--FORMS--></select></div></div>
<label for="comp">대회</label><input id="comp" placeholder="예: 프리미어리그 · 안필드"></section>
<section><h2>1. 경기 전 자동 감시</h2>
<label for="kickoff">킥오프 (한국시간)</label><input id="kickoff" type="datetime-local">
<button data-go="/watch">감시 시작</button> <button class="sub" id="stop">중지</button>
<p id="wnote" style="font-size:13px;margin:8px 0 0">구단 이용약관과 홈페이지 구조상 문제없는 팀(지금은 맨시티)만 됩니다. "감시 시작"을 누르면 바로 1분마다 홈페이지를 확인합니다. 킥오프 시각을 넣으면 그 시각에 멈추고, 비우면 4시간 동안 확인합니다. PC 절전과 검은 창 닫기에 주의하세요.</p></section>
<section><h2>2. 기사 주소로 바로 만들기</h2>
<label for="url">기사 주소</label><input id="url" placeholder="리버풀·아스널·맨시티·맨유 홈페이지 기사 주소">
<button data-go="/url">만들기</button></section>
<section><h2>3. 이미지로 명단 채우기</h2>
<label for="pic">라인업 이미지 (SNS·홈페이지 이미지를 복사해 이 화면에서 Ctrl+V, 또는 파일 선택)</label>
<input id="pic" type="file" accept="image/*">
<p id="ocrmsg" style="font-size:13px;margin:8px 0 0">읽은 명단이 아래 칸에 채워집니다. 확인하고 고친 뒤 "만들기"를 누르세요.</p></section>
<section><h2>4. 명단 붙여넣어 만들기</h2>
<label for="text">명단</label><textarea id="text" placeholder="Liverpool: ... (또는 Arsenal: ...)&#10;Subs: ..."></textarea>
<button data-go="/text">만들기</button></section>
</div><div>
<section><h2>진행 기록</h2><pre id="log" aria-live="polite"></pre></section>
<section><h2>최신 그래픽 <button class="sub" id="open" style="margin:0 0 0 8px">폴더 열기</button></h2>
<p id="none">아직 만든 그래픽이 없습니다.</p><img id="img" alt="최신 라인업 그래픽" hidden><p id="name"></p></section>
</div></main><script>
const $ = id => document.getElementById(id), val = id => $(id).value.trim();
const post = (p, d = {}) => fetch(p, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)});
document.querySelectorAll("[data-go]").forEach(b => b.onclick = async () => {
  const d = {team: val("team"), opponent: val("opponent"), formation: val("formation"), comp: val("comp"),
             kickoff: val("kickoff").replace("T", " "), url: val("url"), text: $("text").value};
  if (b.dataset.go == "/url" && !d.url) return alert("기사 주소를 넣어 주세요.");
  if (b.dataset.go == "/text" && !d.text.trim()) return alert("명단을 붙여넣어 주세요.");
  const r = await post(b.dataset.go, d);
  if (r.status == 409) alert("이미 작업이 진행 중입니다. 끝나거나 중지한 뒤 다시 눌러 주세요.");
  tick();
});
$("stop").onclick = () => post("/stop").then(tick);
$("open").onclick = () => post("/open");
// 이미지 -> 글자 인식 -> 명단 칸 채우기. 팀은 선수를 가장 많이 찾은 팀으로 자동 선택
async function readPic(file) {
  if (!file || !file.type.startsWith("image/")) return;
  $("ocrmsg").textContent = "이미지를 읽는 중… (몇 초 걸립니다)";
  const image = await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(file); });
  const res = await (await post("/ocr", {image})).json();
  if (res.error) { $("ocrmsg").textContent = "[오류] " + res.error; return; }
  $("team").value = res.team; $("team").dispatchEvent(new Event("change"));
  $("text").value = res.text;
  $("ocrmsg").textContent = (res.warn ? "[확인] " + res.warn + " " : "") + "아래 명단을 확인하고 「만들기」를 누르세요.";
  $("text").focus();
}
$("pic").onchange = e => readPic(e.target.files[0]);
document.addEventListener("paste", e => {
  const item = [...e.clipboardData.items].find(i => i.type.startsWith("image/"));
  if (item) { e.preventDefault(); readPic(item.getAsFile()); }
});
// 감시는 자동 감시가 되는 팀(data-w)을 골랐을 때만 누를 수 있음
function watchable() {
  const w = $("team").selectedOptions[0].dataset.w, b = document.querySelector('[data-go="/watch"]');
  if (!w) b.disabled = true;
  $("kickoff").disabled = !w;
}
$("team").onchange = watchable;
let last = null;
async function tick() {
  try {
    const s = await (await fetch("/status")).json();
    $("st").textContent = s.job ? `진행 중: ${s.job}` : "대기 중";
    document.querySelectorAll("[data-go]").forEach(b => b.disabled = !!s.job);
    watchable();
    const log = $("log"), end = log.scrollTop + log.clientHeight >= log.scrollHeight - 4;
    if (log.textContent != s.log) { log.textContent = s.log; if (end) log.scrollTop = log.scrollHeight; }
    if (s.png && s.png != last) { last = s.png; $("img").src = "/output/" + s.png + "?" + Date.now();
      $("img").hidden = false; $("none").hidden = true; $("name").textContent = "output/" + s.png; }
  } catch { $("st").textContent = "프로그램이 꺼져 있습니다. 4_ui.bat을 다시 실행하세요."; }
}
tick(); setInterval(tick, 2000);
</script></html>"""


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        # 윈도우에서는 주소 재사용 옵션이 켜져 있으면 같은 포트에 두 번 떠서, 이미 실행 중인지 알 수 없음
        ThreadingHTTPServer.allow_reuse_address = os.name != "nt"
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)  # 이 PC에서만 접속 가능
    except OSError:
        print(f"이미 실행 중인 것 같습니다. 브라우저에서 http://127.0.0.1:{PORT} 을 여세요.")
        webbrowser.open(f"http://127.0.0.1:{PORT}")
        return 1
    url = f"http://127.0.0.1:{PORT}"
    print("라인업 그래픽 화면:", url, "(이 창을 닫으면 종료)")
    webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

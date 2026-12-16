import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lineup as L

A = lambda **k: argparse.Namespace(**{**dict(team="liverpool", formation="4-2-3-1", opponent=None, comp=None, info=None, kickoff=None, every=0), **k})
LIST0 = '<a href="/news/team-news-confirmed-liverpool-line-up-v-fc-porto">x</a><a href="/news/team-news-confirmed-liverpool-line-up-for-subways-players-cup-tie-at-burnley">y</a>'
NEW = "team-news-confirmed-liverpool-line-up-v-afc-bournemouth"
ART = """<html><head><title>Team news: Confirmed Liverpool line-up v AFC Bournemouth - Liverpool FC</title><script>Liverpool: bad</script></head>
<body><h1>Team news: Confirmed Liverpool line-up v AFC Bournemouth</h1><p>Changes for the Carabao Cup tie &amp; more.</p>
<p><strong>Liverpool:</strong> Mamardashvili, Gomez, Mac Allister, Tsimikas, Munoz, Barcola, Frimpong, Araujo, Nyoni, McConnell, Ngumoha.</p>
<p><strong>Subs:</strong> Alisson, Jacquet, Wirtz, Szoboszlai, Isak, Chiesa, Gakpo, Chambers, Koumas.</p><p>Champions League news</p></body></html>"""

def test_article(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(L, "OUT", tmp_path)
    d = json.loads(L.build(L.to_text(ART), A(), "Team news: Confirmed Liverpool line-up v AFC Bournemouth - Liverpool FC").read_text(encoding="utf-8"))
    assert (d["상대"], d["대회"], len(d["교체"])) == ("본머스", "카라바오컵", 9)
    assert [[p["name"] for p in r] for r in d["선발"]] == [["Barcola"], ["Ngumoha", "McConnell", "Muñoz"],
        ["Mac Allister", "Nyoni"], ["Tsimikas", "Gomez", "Araujo", "Frimpong"], ["Mamardashvili"]]

def test_watch(monkeypatch):
    n = {"i": 0}
    def get(u):
        if "/tag/" in u:
            n["i"] += 1
            return LIST0 + (f'<a href="/news/{NEW}">z</a>' if n["i"] >= 3 else "")
        return ""
    got = []
    monkeypatch.setattr(L, "get", get)
    monkeypatch.setattr(L.time, "sleep", lambda s: None)
    monkeypatch.setattr(L, "from_url", lambda u, a: got.append(u) or "ok")
    assert L.watch(A()) == "ok" and got == [L.CLUBS["liverpool"]["site"] + "/news/" + NEW]

def test_unknown_and_bad():
    assert L.find_player("New Guy", L.load_squad())["no"] is None
    assert L.find_player("Virgil van Dijk (c)", L.load_squad())["no"] == 4
    try:
        L.parse_names("Liverpool: A, B"); assert False
    except ValueError: pass

def test_formation_guess():
    sq = L.load_squad()
    P = lambda *ns: [L.find_player(n, sq) for n in ns]
    # 센터백 셋 + 윙백 -> 스리백으로 추정
    f, rows, _ = L.guess(P("Alisson", "Van Dijk", "Leoni", "Ndiaye", "Kerkez", "Frimpong",
                           "Mac Allister", "Gravenberch", "Isak", "Gakpo", "Chiesa"))
    assert f == "3-4-3" and {p["name"] for p in rows[-2]} == {"Van Dijk", "Leoni", "Ndiaye"}
    # 공격수가 넘치면 미드필더가 수비로 내려가고, 공격수는 수비 줄에 서지 않음
    f, rows, _ = L.guess(P("Alisson", "Van Dijk", "Leoni", "Endo", "Mac Allister", "Gravenberch",
                           "Isak", "Ekitike", "Gakpo", "Chiesa", "Barcola"), "4-2-3-1")
    assert not {p["name"] for p in rows[-2]} & {"Isak", "Ekitike", "Gakpo", "Chiesa", "Barcola"}

def test_watch_list_fails_first(monkeypatch):
    # 첫 확인에서 team-news 목록만 실패 -> 다음 확인에서 옛 기사(포르투전)를 새 기사로 착각하면 안 됨
    n = {"i": 0}
    def get(u):
        if "/tag/" in u:
            n["i"] += 1
            if n["i"] == 1:
                raise OSError("down")
            return LIST0 + (f'<a href="/news/{NEW}">z</a>' if n["i"] >= 3 else "")
        return ""
    got = []
    monkeypatch.setattr(L, "get", get)
    monkeypatch.setattr(L.time, "sleep", lambda s: None)
    monkeypatch.setattr(L, "from_url", lambda u, a: got.append(u) or "ok")
    assert L.watch(A()) == "ok" and got == [L.CLUBS["liverpool"]["site"] + "/news/" + NEW]

ARS = """<html><head><title>Team news: Saliba returns - Arsenal.com</title></head><body><nav>Premier League Champions League</nav>
<p>Kick-off is at 3pm in the Premier League.</p><h2>LINE-UPS</h2>
<p>Arsenal: Raya, White, Saliba, Gabriel, Calafiori, Guimaraes, Rice, Odegaard, Madueke, Tzolis, Havertz.</p>
<p>Subs: Arrizabalaga, Timber, Hincapie, Konsa, Lewis-Skelly, Merino, Dowman, Eze, Gyokeres.</p>
<p>AFC Bournemouth: Petrovic, Araujo, Diakite, Senesi, Truffert, Adams, Scott, Semenyo, Brooks, Tavernier, Evanilson.</p></body></html>"""

def test_arsenal(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(L, "OUT", tmp_path)
    d = json.loads(L.build(L.to_text(ARS), A(team="arsenal", formation=None), "Team news: Saliba returns").read_text(encoding="utf-8"))
    assert (d["팀"], d["상대"]) == ("arsenal", "본머스")
    names = {p["name"]: p["no"] for r in d["선발"] for p in r}
    assert names["Odegaard"] == 8 and names["Guimarães"] == 39 and None not in names.values()
    assert [p["name"] for p in d["선발"][-1]] == ["Raya"] and len(d["교체"]) == 9
    html = L.page(d)
    assert "<h1>ARSENAL</h1>" in html and "#DB0007" in html and "#063672" in html and "LIVERPOOL" not in html

def test_url_picks_team(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "OUT", tmp_path)
    got = {}
    monkeypatch.setattr(L, "get", lambda u: ARS)
    monkeypatch.setattr(L, "finish", lambda p: got.setdefault("p", p))
    a = A(formation=None)
    L.from_url("https://www.arsenal.com/news/team-news-x-aB1", a)
    assert a.team == "arsenal"
    for bad in ("https://evil.com/news/x", "http://www.arsenal.com/news/x", "https://arsenal.com.evil.io/x"):
        try:
            L.from_url(bad, A()); assert False, bad
        except ValueError: pass

def test_watch_now_skips_wait(monkeypatch):
    # 화면에서 시작(now=True)하면 킥오프가 한참 남아도 90분 전까지 기다리지 않고 바로 확인
    from datetime import datetime, timedelta
    n, slept = {"i": 0}, []
    def get(u):
        if "/tag/" in u:
            n["i"] += 1
            return LIST0 + (f'<a href="/news/{NEW}">z</a>' if n["i"] >= 2 else "")
        return ""
    monkeypatch.setattr(L, "get", get)
    monkeypatch.setattr(L.time, "sleep", slept.append)
    monkeypatch.setattr(L, "from_url", lambda u, a: "ok")
    ko = (datetime.now(L.KST) + timedelta(hours=10)).strftime("%Y-%m-%d %H:%M")
    a = A(kickoff=ko, every=60)
    a.now = True
    assert L.watch(a) == "ok" and max(slept) == 60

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
        ["Mac Allister", "Nyoni"], ["Tsimikas", "Gomez", "Araújo", "Frimpong"], ["Mamardashvili"]]

def lfc_watch_on(monkeypatch):
    # 리버풀 자동 감시는 약관 때문에 꺼 둠. 감시 로직(맨시티도 씀)은 리버풀 가짜 목록으로 시험
    monkeypatch.setitem(L.CLUBS["liverpool"], "lists", ["/news/tag/team-news", "/news"])

def test_watch(monkeypatch):
    lfc_watch_on(monkeypatch)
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
    lfc_watch_on(monkeypatch)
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
    assert names["Ødegaard"] == 8 and names["Guimarães"] == 39 and None not in names.values()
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
    lfc_watch_on(monkeypatch)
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

CITY = """<html><body><p>City make eight changes for Carabao Cup quarter-final with Bradford</p>
<p>CITY XI: Rulli, Nunes, Dias (C), Reis, O’Reilly, Lewis, Bouaddi, Semenyo, Cherki, Allan, Foden</p>
<p>Subs: Bettinelli, Guéhi, Ndiaye, Aït-Nouri, Khusanov, McAidoo, F. Samba, Oliver</p>
<p>BRADFORD CITY XI: McCracken, Touray (C), Gillesphey, Connolly, Neufville, Phillips, Beesley, Baldwin, Jackson, Swan, Pennington</p>
<p>Subs: Dawson, Humphrys, Matthews, Pratt, Cartwright, Powell, O’Keeffe, Ibbitson, Gomes</p></body></html>"""

# 맨유: 본문은 페이지 안 JSON(이스케이프된 Contentful 문서)에만 있음
MUFC = ('<html><head><title>Pochettino names United team to face Palace | Manchester United</title></head><body>'
        '<script>self.__next_f.push([1,"{\\"nodeType\\":\\"paragraph\\",\\"content\\":[{\\"value\\":\\"Our Premier League clash at Selhurst Park\\"}]},'
        '{\\"nodeType\\":\\"paragraph\\",\\"content\\":[{\\"value\\":\\"United: \\"},{\\"value\\":\\"Lammens; Dalot, Maguire, Heaven, Shaw; Santos, Tielemans; Mbeumo, Fernandes (c), Mount; Zirkzee.\\"}]},'
        '{\\"nodeType\\":\\"paragraph\\",\\"content\\":[{\\"value\\":\\"Substitutes: \\"},{\\"value\\":\\"Heaton, Yoro, Martínez, Mainoo, Ugarte, Amad, Cunha, Sesko, Lacey.\\"}]},'
        '{\\"nodeType\\":\\"paragraph\\",\\"content\\":[{\\"value\\":\\"Crystal Palace: \\"},{\\"value\\":\\"A, B, C, D, E, F, G, H, I, J, K.\\"}]}"])</script></body></html>')


def test_mancity(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(L, "OUT", tmp_path)
    d = json.loads(L.build(L.to_text(CITY), A(team="mancity", formation=None), "").read_text(encoding="utf-8"))
    assert (d["상대"], d["대회"]) == ("브래드퍼드", "카라바오컵")
    names = {p["name"]: p["no"] for r in d["선발"] for p in r}
    assert names["O'Reilly"] == 33 and None not in names.values() and len(d["교체"]) == 8
    assert [p["name"] for p in d["선발"][-1]] == ["Rulli"]
    html = L.page(d)
    assert "<h1>MAN CITY</h1>" in html and "#6CABDD" in html and 'stroke="#1C2C5B"' in html


def test_manutd_url(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(L, "OUT", tmp_path)
    monkeypatch.setattr(L, "get", lambda u: MUFC)
    monkeypatch.setattr(L, "finish", lambda p: p)
    a = A(formation=None)
    d = json.loads(L.from_url("https://www.manutd.com/en/news/confirmed-united-team-x", a).read_text(encoding="utf-8"))
    assert a.team == "manutd" and (d["상대"], d["대회"]) == ("크리스털 팰리스", "프리미어리그")
    names = {p["name"]: p["no"] for r in d["선발"] for p in r}
    assert names["Fernandes"] == 8 and names["Santos"] == 17 and None not in names.values() and len(d["교체"]) == 9


def test_terms_block_chelsea_spurs(monkeypatch):
    # 첼시·토트넘은 약관상 홈페이지를 읽지 않음: 주소 거부, 감시 안내만, 붙여넣기는 됨
    monkeypatch.setattr(L, "get", lambda u: (_ for _ in ()).throw(AssertionError("읽으면 안 됨")))
    for u in ("https://www.chelseafc.com/en/news/article/x", "https://www.tottenhamhotspur.com/news/x"):
        try:
            L.from_url(u, A()); assert False, u
        except ValueError: pass
    assert L.watch(A(team="chelsea")) is None and L.watch(A(team="tottenham")) is None
    assert L.watch(A()) is None  # 리버풀도 감시 끔(약관)
    xi, subs = L.parse_names("Chelsea: Martínez, James, Fofana, Colwill, Hato, Caicedo, Lavia, Palmer, Neto, Estêvão, João Pedro\nSubs: Penders, Gusto", "Chelsea")
    assert len(xi) == 11 and subs == ["Penders", "Gusto"]


def test_ocr_match_and_split():
    import ocr
    # 글자 인식 결과 흉내: (줄, x, y, w, h, 글자). 한국어 인식기 오독(『=r, I=l)과 여러 단어 이름, 아래 띠의 교체 제목
    xi = ["Mamardashvili", "Frimpong", "Gomez", "Van Dijk", "Tsimikas", "Mac Allister", "Nyoni", "Muñoz",
          "McConneII", "Ngumoha", "Ba『cola"]
    words, ln = [], 0
    for i, name in enumerate(xi):
        x = 100 + (i % 4) * 200
        for j, part in enumerate(name.split()):
            words.append((ln, x + j * 60, 200 + i * 60, 50, 30, part))
        ln += 1
    words += [(ln, 40, 1180, 40, 20, "교제"), (ln, 90, 1180, 40, 20, "명단")]
    for i, name in enumerate(["Alisson", "Jacquet", "Wirtz", "lsak", "Chelsea"]):  # Chelsea는 선수 아님
        words.append((ln + 1 + i, 60 + i * 120, 1270, 60, 20, name))
    players = ocr.match_players(words, L.load_squad("liverpool"))
    names = [p[0] for p in players]
    assert "Van Dijk" in names and "Mac Allister" in names and "McConnell" in names and "Barcola" in names
    got_xi, subs, warn = ocr.split_xi(players, words)
    assert len(got_xi) == 11 and subs == ["Alisson", "Jacquet", "Wirtz", "Isak"] and warn is None
    assert not b"<html>".startswith(ocr.MAGIC) and b"\x89PNG\r\n".startswith(ocr.MAGIC)


def test_ocr_split_warnings():
    import ocr
    pl = [(f"P{i}", 100, 100 + i * 10) for i in range(13)]
    head = [(0, 40, 50, 40, 20, "SUBS")]  # 제목이 모든 선수보다 위: 아래 띠 모양이 아니라 가까운 순으로 2명
    xi, subs, warn = ocr.split_xi(pl, head)
    assert len(xi) == 11 and len(subs) == 2 and warn is None
    xi, subs, warn = ocr.split_xi(pl[:10], head)
    assert len(xi) == 10 and "10명만" in warn
    xi, subs, warn = ocr.split_xi(pl, [])  # 제목 없음: 읽은 순서로 나누고 확인 요청
    assert len(xi) == 11 and subs == ["P11", "P12"] and "제목" in warn

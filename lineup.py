#!/usr/bin/env python3
"""리버풀 공식 라인업 기사 -> 라인업 그래픽(PNG)

  python lineup.py watch [--kickoff "2026-12-20 01:30"]   새 라인업 기사를 기다렸다가 생성
  python lineup.py url <기사 주소>                         기사 하나로 바로 생성
  python lineup.py text <명단.txt>                         붙여넣은 명단으로 생성
  python lineup.py render <output/....json>                자리·이름을 고친 뒤 다시 생성
"""
import argparse, html, json, os, re, sys, time, unicodedata
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
KST = ZoneInfo("Asia/Seoul")
# 팀별 설정. label은 기사 본문의 "Liverpool: ..." 줄 이름, name은 그래픽에 크게 쓰는 이름
CLUBS = {
    "liverpool": {
        "name": "LIVERPOOL", "label": "Liverpool", "site": "https://www.liverpoolfc.com", "squad": "squad.json",
        # 자동 감시 끔(2026-12-17 사용자 결정): 이용약관이 대량·자동·체계적 추출을 금지. 다시 켜려면 ["/news/tag/team-news", "/news"]
        "lists": [],
        # 1군 기사만: "...line-up-v-상대". 유스(for ... cup), 여자팀 기사는 걸리지 않음
        "slug": r"/news/((?:team-news-)?confirmed-liverpool-line(?:-up)?-v-[a-z0-9-]+)",
        # bg 배경, accent 골키퍼 번호, bench 교체 명단 띠, sub 교체 선수 이름
        "bg": "#BE0F2B", "accent": "#FFD54A", "bench": "#22060B", "sub": "#F3DDE0"},
    # 아스널: 기사 목록이 자바스크립트로 그려지고 요청이 몰리면 503으로 막혀 자동 감시는 없음(2026-12-17 조사)
    "arsenal": {
        "name": "ARSENAL", "label": "Arsenal", "site": "https://www.arsenal.com", "squad": "squad_arsenal.json",
        "lists": [], "slug": None,
        # 아스널 상징색: 빨강·흰색에 남색(#063672)과 금색. 금색은 빨강 위에서 읽히도록 밝게
        "bg": "#DB0007", "accent": "#F2D27A", "bench": "#063672", "sub": "#D5DEEF"},
    # 맨시티: "CITY XI: ..." 형식. 뉴스 사이트맵(캐시 2분)으로 감시. 실전 미확인(2026-12-17 조사)
    "mancity": {
        "name": "MAN CITY", "label": "City XI", "site": "https://www.mancity.com", "squad": "squad_mancity.json",
        "lists": ["/newssitemap.xml"], "slug": r"/news/(mens/team-news-manchester-city-[a-z0-9-]+)",
        # 하늘색 배경은 흰 글자가 잘 안 보여 글자·선(fg)을 남색으로
        "bg": "#6CABDD", "fg": "#1C2C5B", "accent": "#FFFFFF", "bench": "#1C2C5B", "sub": "#D7E8F6"},
    # 맨유: 기사 주소가 매번 달라 자동 감시 없음. 본문은 페이지 안 JSON에만 있음("United: GK; 수비; ...")
    "manutd": {
        "name": "MAN UTD", "label": "United", "site": "https://www.manutd.com", "squad": "squad_manutd.json",
        "lists": [], "slug": None, "richtext": True,
        "bg": "#DA291C", "accent": "#FBE122", "bench": "#141414", "sub": "#E6E6E6"},
    # 첼시·토트넘: 이용약관이 자동 수단의 스크래핑·데이터 수집을 금지(2026-12-17 확인). 홈페이지를 읽지 않고 붙여넣기만
    "chelsea": {
        "name": "CHELSEA", "label": "Chelsea", "site": None, "squad": "squad_chelsea.json", "lists": [], "slug": None,
        "bg": "#034694", "accent": "#E8B84A", "bench": "#021F45", "sub": "#D0DDEF"},
    "tottenham": {
        "name": "TOTTENHAM", "label": "Tottenham", "site": None, "squad": "squad_tottenham.json", "lists": [], "slug": None,
        # 흰 홈 유니폼 상징: 흰 배경에 남색 글자·선
        "bg": "#FFFFFF", "fg": "#132257", "accent": "#4A82D6", "bench": "#132257", "sub": "#D3D9EA"},
}
SIGN = "github.com/weri200"  # 만든 사람 서명(깃허브 아이디). 교체 명단 띠 오른쪽 아래에 작은 흰 글씨로
COMPS = {"Carabao Cup": "카라바오컵", "Champions League": "챔피언스리그",
         "Premier League": "프리미어리그", "FA Cup": "FA컵"}
TEAMS = {
    "AFC Bournemouth": "본머스", "Bournemouth": "본머스", "Arsenal": "아스널", "Aston Villa": "애스턴 빌라",
    "Brentford": "브렌트퍼드", "Brighton & Hove Albion": "브라이튼", "Brighton": "브라이튼",
    "Chelsea": "첼시", "Crystal Palace": "크리스털 팰리스", "Everton": "에버턴", "Fulham": "풀럼",
    "Leeds United": "리즈", "Manchester City": "맨시티", "Manchester United": "맨유",
    "Newcastle United": "뉴캐슬", "Nottingham Forest": "노팅엄", "Sunderland": "선덜랜드",
    "Tottenham Hotspur": "토트넘", "FC Porto": "포르투", "LASK": "LASK", "Liverpool": "리버풀",
    "Bradford City": "브래드퍼드", "Hull City": "헐 시티", "Coventry City": "코번트리",
}
SLOTS = {
    "4-2-3-1": [["ST"], ["LW", "AM", "RW"], ["LDM", "RDM"], ["LB", "LCB", "RCB", "RB"], ["GK"]],
    "4-3-3": [["LW", "ST", "RW"], ["LCM", "DM", "RCM"], ["LB", "LCB", "RCB", "RB"], ["GK"]],
    "4-4-2": [["LST", "RST"], ["LM", "LCM", "RCM", "RM"], ["LB", "LCB", "RCB", "RB"], ["GK"]],
    "3-4-3": [["LW", "ST", "RW"], ["LWB", "LCM", "RCM", "RWB"], ["LCB", "CB", "RCB"], ["GK"]],
    "3-5-2": [["LST", "RST"], ["LWB", "LCM", "DM", "RCM", "RWB"], ["LCB", "CB", "RCB"], ["GK"]],
}
# squad.json에 없는 자리 이름은 가까운 자리로 대신 봄. 대신 쓸 때마다 비용이 붙어 4-2-3-1이 기본처럼 뽑힘
ALIAS = {"LCM": ["LDM", "AM", "RDM"], "DM": ["RDM", "LDM"], "RCM": ["RDM", "AM", "LDM"],
         "CB": ["RCB", "LCB"], "LWB": ["LB", "LW"], "RWB": ["RB", "RW"], "LM": ["LW", "LDM", "AM"],
         "RM": ["RW", "RDM", "AM"], "LST": ["ST", "LW", "RW"], "RST": ["ST", "RW", "LW"]}
# 0 골키퍼, 1 수비, 2 미드필더, 3 공격. 줄이 멀수록 크게 벌점(공격수가 수비 줄에 서는 일 방지)
LINE = {**dict.fromkeys(["GK"], 0), **dict.fromkeys(["LB", "LCB", "CB", "RCB", "RB", "LWB", "RWB"], 1),
        **dict.fromkeys(["LDM", "RDM", "DM", "LCM", "RCM", "AM", "LM", "RM"], 2),
        **dict.fromkeys(["LW", "RW", "ST", "LST", "RST"], 3)}


def key(s):
    s = unicodedata.normalize("NFKD", s.translate(str.maketrans("øØłŁđĐ", "oOlLdD")))  # Ødegaard·Łukasz: 분해되지 않는 글자
    return re.sub(r"[^a-z]", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


def load_squad(team="liverpool"):
    raw = json.loads((ROOT / CLUBS[team]["squad"]).read_text(encoding="utf-8"))
    return {key(n): {"name": n, **v} for n, v in raw.items() if not n.startswith("_")}


def find_player(name, squad):
    """'Munoz', 'Víctor Muñoz' 모두 같은 선수로 찾음. 없으면 번호 없이 반환."""
    words = re.sub(r"\(.*?\)", "", name).split()
    for i in range(len(words)):
        if (p := squad.get(key(" ".join(words[i:])))):
            return dict(p)
    for w in words:
        if (p := squad.get(key(w))):
            return dict(p)
    return {"name": name.strip(), "no": None, "pos": []}


def to_text(page):
    page = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", page)
    page = re.sub(r"(?i)<(br|/p|/div|/h\d|/li)\b[^>]*>", "\n", page)
    return html.unescape(re.sub(r"<[^>]+>", "", page)).replace("\xa0", " ")


def rich_text(raw):
    """맨유처럼 본문이 페이지 안 JSON(Contentful 문서)에만 있을 때 문단마다 한 줄로 꺼냄"""
    lines = []
    for para in raw.replace('\\"', '"').split('"nodeType":"paragraph"'):
        vals = re.findall(r'"value":"((?:[^"\\]|\\.)*)"', para)
        try:
            vals = [json.loads(f'"{v}"') for v in vals]
        except ValueError:
            pass
        lines.append("".join(vals))
    return "\n".join(lines)


def split_names(s):
    return [n.strip(" .*") for n in re.split(r"[,;]", s) if n.strip(" .*")]


def names_after(label, text):
    m = re.search(rf"(?im)^\W*{label}\s*:\W*([^\n]+)", text)
    return split_names(m.group(1)) if m else []


def parse_names(text, label="Liverpool"):
    # 같은 이름표 줄이 앞에 또 있어도 11명인 첫 줄을 씀. 교체 명단은 그 줄 뒤에서 찾음
    for lab in (label, "Starting XI", "XI"):
        for m in re.finditer(rf"(?im)^\W*{lab}\s*:\W*([^\n]+)", text):
            if len(xi := split_names(m.group(1))) == 11:
                return xi, names_after(r"(?:Subs|Substitutes)", text[m.end():])
    raise ValueError(f"선발 11명을 찾지 못했습니다. ('{label}: ...' 줄이 11명인지 확인하세요)")


def arrange(players, formation):
    """선수별 선호 자리를 기준으로 전체가 가장 잘 맞는 배치를 찾음"""
    rows = SLOTS[formation]
    slots = [s for r in rows for s in r]

    def cost(p, s):
        wanted = [s] + ALIAS.get(s, [])
        hit = [p["pos"].index(w) + i for i, w in enumerate(wanted) if w in p["pos"]]
        if hit:
            return min(hit) ** 2 + min(hit)
        if not p["pos"]:
            return 25
        if (s == "GK") != ("GK" in p["pos"]):
            return 1000
        return (40, 100, 400)[abs(LINE[p["pos"][0]] - LINE[s])]  # 줄 거리는 주 포지션(첫째) 기준

    best = {0: (0, ())}
    for p in players:
        nxt = {}
        for mask, (c, picks) in best.items():
            for i, s in enumerate(slots):
                if not mask & (1 << i):
                    m, v = mask | (1 << i), (c + cost(p, s), picks + (i,))
                    if m not in nxt or v[0] < nxt[m][0]:
                        nxt[m] = v
        best = nxt
    (total, picks), = best.values()
    unsure = [p["name"] for p, i in zip(players, picks) if cost(p, slots[i]) >= 25]
    at = {slots[i]: p for p, i in zip(players, picks)}
    return total, [[at[s] for s in r] for r in rows], unsure


def guess(players, formation=None):
    """포메이션을 정하지 않으면 모든 포메이션 중 전체 비용이 가장 낮은 것을 고름(같으면 SLOTS 앞쪽)"""
    tries = [(f, *arrange(players, f)) for f in ([formation] if formation else SLOTS)]
    f, _, rows, unsure = min(tries, key=lambda t: t[1])
    return f, rows, unsure


def build(text, args, title=""):
    club = CLUBS[args.team]
    squad = load_squad(args.team)
    xi, subs = parse_names(text, club["label"])
    xi = [find_player(n, squad) for n in xi]
    subs = [find_player(n, squad) for n in subs]
    form, rows, unsure = guess(xi, args.formation)
    if not args.formation:
        print("포메이션 추정:", form, "(다르면 --formation 으로 지정)")
    opp = args.opponent
    if not opp:
        m = re.search(r"line-?\s?up v\s+(.+?)(?:\s+-\s+Liverpool FC.*)?$", title.strip(), re.I)
        opp = m.group(1).strip() if m else ""
        if not opp:
            # 제목에 상대가 없으면(아스널 기사) 본문에 함께 실린 상대 선발 줄 "AFC Bournemouth: 11명"의 이름
            skip = {club["label"].lower(), "subs", "substitutes", "starting xi", "xi"}
            opp = next((m[1].strip() for m in re.finditer(r"(?m)^\W*([A-Z][\w&.' -]{1,40}?)\s*:([^\n]+)", text)
                        if m[1].strip().lower() not in skip and len(re.split(r"[,;]", m[2].strip(" ."))) == 11), "")
            opp = re.sub(r"(?i)\s+XI$", "", opp)  # 맨시티 기사: "BRADFORD CITY XI"
            opp = opp.title() if opp.isupper() else opp
        opp = TEAMS.get(opp, opp)
    comp = args.comp
    if not comp:
        # 기사 앞부분(제목~명단 직후)만 봐서 하단 추천 기사의 대회명에 속지 않게 함
        end = re.search(r"(?i)subs\w*\s*:", text)
        head = text[: end.end() + 400] if end else text
        found = [(head.find(k), v) for k, v in COMPS.items() if k in head]
        comp = min(found)[1] if found else ""
    slim = lambda p: {"no": p["no"], "name": p["name"]}
    data = {"팀": args.team, "상대": opp, "대회": comp, "정보": args.info or "", "포메이션": form,
            "선발": [[slim(p) for p in r] for r in rows], "교체": [slim(p) for p in subs]}
    missing = [p["name"] for p in xi + subs if p["no"] is None]
    if missing:
        print("[확인] 등번호를 모르는 선수:", ", ".join(missing), f"-> {club['squad']}에 추가하세요")
    if unsure:
        print("[확인] 자리가 불확실한 선수:", ", ".join(unsure))
    OUT.mkdir(exist_ok=True)
    stem = datetime.now(KST).strftime("%Y%m%d_%H%M%S")
    path = OUT / f"{stem}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


# ---------- 그래픽 ----------
def fonts():
    faces = [("Anton", 400, "anton-{}-400-normal", ("latin-ext", "latin"))]
    faces += [("Barlow Condensed", w, "barlow-condensed-{}-%d-normal" % w, ("latin-ext", "latin")) for w in (600, 700)]
    faces += [("Noto Sans KR", w, "noto-sans-kr-{}-%d-normal" % w, ("korean", "latin")) for w in (500, 700)]
    rng = {"latin": "U+0000-00FF,U+2013-2014,U+2018-201D,U+2022", "latin-ext": "U+0100-02FF,U+1E00-1EFF",
           "korean": "U+1100-11FF,U+3000-303F,U+3130-318F,U+AC00-D7A3"}
    return "".join(
        f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('{(ROOT / 'fonts' / (pat.format(sub) + '.woff2')).as_uri()}');"
        f"unicode-range:{rng[sub]}}}" for fam, w, pat, subs in faces for sub in subs)


def page(d):
    # Barlow Condensed의 Ø는 오른쪽 여백이 0.1em쯤 넓게 잘못 들어 있어(굵기 700: 104, 600: 160/1000) 그만큼 당김
    e = lambda s: html.escape(str(s)).replace("Ø", '<i class="oe">Ø</i>')
    rows, n = d["선발"], len(d["선발"])
    # 수비와 골키퍼 줄은 고정하고(페널티 박스 선과 맞춤) 나머지 줄을 고르게 배치
    tops = [24 + i * (577 - 24) / (n - 2) for i in range(n - 1)] + [762]
    centers = {1: [540], 2: [377, 703], 3: [204, 540, 876], 4: [162, 414, 666, 918], 5: [130, 335, 540, 745, 950]}
    body = ""
    for i, r in enumerate(rows):
        for p, x in zip(r, centers[len(r)]):
            gk = " gk" if i == n - 1 else ""
            no = p["no"] if p["no"] is not None else "?"
            body += (f'<div class="p{gk}" style="left:{x - 118}px;top:{206 + tops[i]:.0f}px">'
                     f'<b>{e(no)}</b><span>{e(p["name"])}</span></div>')
    team = d.get("팀", "liverpool")  # 팀 칸이 없는 예전 JSON은 리버풀
    club = CLUBS[team]
    fg = club.get("fg", "#fff")  # 글자·선 색. 밝은 배경 팀(맨시티·토트넘)은 남색
    keepers = {p["name"] for p in load_squad(team).values() if "GK" in p["pos"]}
    subs = d["교체"]
    sub = "".join(f'<div class="s{" gk" if p["name"] in keepers else ""}"><b>{e(p["no"] if p["no"] is not None else "?")}</b>'
                  f'<span>{e(p["name"])}</span></div>' for p in subs)
    fs = 25 if len(subs) <= 9 else 21
    lines = "".join(f"<div>{e(x)}</div>" for x in (d["대회"], d["정보"]) if x)
    vs = f'<div class="vs">vs {e(d["상대"])}</div>' if d["상대"] else ""
    return f"""<!doctype html><html lang="ko"><meta charset="utf-8"><style>{fonts()}
*{{box-sizing:border-box}}body{{margin:0}}
#c{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{club['bg']};color:{fg};font-family:'Barlow Condensed','Noto Sans KR',sans-serif}}
svg{{position:absolute;left:0;top:0}}
h1{{position:absolute;left:40px;top:36px;margin:0;font:400 {min(132, 1188 // len(club['name']))}px/142px Anton}}
.m{{position:absolute;right:40px;top:48px;text-align:right;font:500 24px/34px 'Noto Sans KR'}}
.vs{{font-size:34px;line-height:44px;font-weight:700;margin-bottom:6px}}
.p{{position:absolute;width:236px;text-align:center}}
.p b{{display:block;font:400 92px/100px Anton}}
.p span{{display:block;margin-top:6px;font-size:34px;line-height:38px;font-weight:700;white-space:nowrap}}
.gk b{{color:{club['accent']}}}
.bench{{position:absolute;left:0;right:0;top:1156px;bottom:0;padding:20px 40px 0;background:{club['bench']};color:#fff}}
.sig{{position:absolute;right:16px;bottom:8px;font:500 14px/18px 'Barlow Condensed';color:#fff;opacity:.55}}
.oe{{font-style:normal;letter-spacing:-.07em}}.s .oe{{letter-spacing:-.12em}}
.bench h2{{margin:0 0 12px;font:700 24px/32px 'Noto Sans KR'}}
.g{{display:flex;justify-content:{'space-around' if len(subs) <= 9 else 'space-between'}}}
.s{{text-align:center}}.s b{{display:block;font:400 40px/46px Anton}}
.s span{{display:block;margin-top:4px;font-size:{fs}px;line-height:30px;font-weight:600;white-space:nowrap;color:{club['sub']}}}
</style><div id="c">
<svg width="1080" height="1156" fill="none" stroke="{fg}" stroke-width="4"><g transform="translate(0 206)">
<path d="M40 0H1040V920H40Z"/><path d="M350 0A190 190 0 0 0 730 0"/><path d="M250 920V746H830V920M465 746A110 110 0 0 1 615 746"/></g></svg>
<h1>{e(club['name'])}</h1><div class="m">{vs}{lines}</div>{body}
<div class="bench"><h2>교체 명단</h2><div class="g">{sub}</div><div class="sig">{e(SIGN)}</div></div></div></html>"""


def render(path):
    from playwright.sync_api import sync_playwright
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8-sig"))  # 메모장 저장(BOM)도 허용
    if sum(map(len, data["선발"])) != 11:
        raise ValueError("선발이 11명이 아닙니다: " + str(path))
    tmp, png = path.with_suffix(".html"), path.with_suffix(".png")
    tmp.write_text(page(data), encoding="utf-8")
    try:
        with sync_playwright() as pw:
            browser = None
            for ch in ("msedge", "chrome", None):  # 설치된 브라우저를 그대로 사용
                try:
                    browser = pw.chromium.launch(channel=ch) if ch else pw.chromium.launch()
                    break
                except Exception:
                    continue
            if browser is None:
                raise RuntimeError("Edge/Chrome을 찾지 못했습니다. 'playwright install chromium'을 실행하세요.")
            pg = browser.new_page(viewport={"width": 1080, "height": 1350})
            pg.goto(tmp.resolve().as_uri())
            pg.evaluate("document.fonts.ready.then(() => true)")
            pg.screenshot(path=str(png))
            browser.close()
    finally:
        tmp.unlink(missing_ok=True)
    print("완성:", png)
    print("자리를 바꾸려면 이 파일을 고친 뒤 render:", path)
    return png


# ---------- 기사 ----------
def get(url):
    import requests
    # 목록 페이지가 20초 가까이 걸릴 때가 있음(2026-12-17 측정)
    r = requests.get(url, timeout=45, headers={"User-Agent": "lineup-graphic/1.0 (personal fan use; +https://github.com/weri200/lineup-graphic)",
                                               "Cache-Control": "no-cache"})
    r.raise_for_status()
    r.encoding = "utf-8"
    return r.text


def from_url(url, args):
    """주소의 사이트로 팀을 정함(지원하는 구단 홈페이지 기사만)"""
    host = lambda u: (urlparse(u).hostname or "").removeprefix("www.")
    sites = {t: c["site"] for t, c in CLUBS.items() if c["site"]}  # 약관상 읽지 않는 팀(site 없음)은 제외
    team = next((t for t, s in sites.items() if urlparse(url).scheme == "https" and host(url) == host(s)), None)
    if not team:
        raise ValueError("이 주소는 읽을 수 없습니다. 기사 주소를 쓸 수 있는 구단: "
                         + ", ".join(host(s) for s in sites.values())
                         + " (첼시·토트넘은 이용약관 때문에 명단 붙여넣기만 됩니다)")
    args.team = team
    raw = get(url)
    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", raw)
    text = to_text(raw)
    if CLUBS[team].get("richtext"):  # JSON 속 본문을 앞에 둬야 대회명도 기사 첫 문단에서 찾음
        text = rich_text(raw) + "\n" + text
    return finish(build(text, args, html.unescape(m.group(1)) if m else ""))


def finish(path):
    png = render(path)
    hook = os.environ.get("DISCORD_WEBHOOK_URL")
    if hook:
        import requests
        try:
            with open(png, "rb") as f:
                requests.post(hook, data={"content": "라인업 그래픽이 나왔어요. 자리를 확인하고 올리세요!"},
                              files={"file": (png.name, f, "image/png")}, timeout=30).raise_for_status()
            print("디스코드로 보냈습니다.")
        except requests.RequestException as ex:
            print("[주의] 디스코드 전송 실패:", type(ex).__name__)  # 주소(비밀값)는 출력하지 않음
    return png


def scan(club):
    """목록 페이지별 1군 라인업 기사 주소(최신순). 읽지 못한 목록은 빠짐"""
    got = {}
    for u in (club["site"] + p for p in club["lists"]):
        try:
            got[u] = list(dict.fromkeys(re.findall(club["slug"], get(u))))
        except Exception as ex:
            code = getattr(getattr(ex, "response", None), "status_code", "")
            print(f"[주의] 목록을 읽지 못함 ({type(ex).__name__} {code}): {u}")
    return got


def watch(args):
    club = CLUBS[args.team]
    if not club["site"]:
        print(f"[안내] {club['name']}은(는) 구단 이용약관이 자동 수집을 금지해서 홈페이지를 읽지 않습니다. 명단을 붙여넣어 주세요.")
        return None
    if not club["lists"]:
        print(f"[안내] {club['name']}은(는) 자동 감시를 지원하지 않습니다. 기사 주소나 명단 붙여넣기로 만들어 주세요.")
        return None
    site = club["site"]
    end = None
    if args.kickoff:
        ko = datetime.strptime(args.kickoff, "%Y-%m-%d %H:%M").replace(tzinfo=KST)
        end = ko
        wait = (ko - timedelta(minutes=90) - datetime.now(KST)).total_seconds()
        if wait > 0 and not getattr(args, "now", False):  # 화면(ui.py)은 시작을 누르면 바로 확인
            print(f"킥오프 90분 전까지 기다립니다 ({wait / 3600:.1f}시간). 창을 닫지 마세요.")
            if nap(args, wait):
                return None
    end = end or datetime.now(KST) + timedelta(hours=4)
    seen, based = set(), set()
    while datetime.now(KST) < end:
        for u, found in scan(club).items():
            # 목록마다 처음 읽은 기사는 이미 있던 것으로 봄. 첫 확인에서 한 목록만 실패해도 옛 기사를 새 기사로 착각하지 않게
            # shortcut: 한 목록이 계속 실패하다 새 기사가 올라온 뒤에야 처음 읽히면 그 기사를 놓침. 다른 목록(/news)이 잡아 주길 기대
            if u not in based:
                if not based and found:
                    print("  이미 올라온 기사로 만들려면: python lineup.py url", site + "/news/" + found[0])
                based.add(u)
                seen |= set(found)
                print(f"감시 시작({u}). 이미 있던 라인업 기사: {len(seen)}")
                continue
            for s in (s for s in found if s not in seen):
                print("새 기사:", s)
                try:
                    return from_url(f"{site}/news/{s}", args)
                except Exception as ex:  # 명단이 아직 비어 있으면 다음 차례에 다시 시도
                    print("[재시도 예정]", ex)
        if nap(args, args.every):
            return None
    print("시간 안에 새 라인업 기사를 찾지 못했습니다.")
    return None


def nap(args, secs):
    """기다리기. ui.py가 args.stop(threading.Event)을 넣어 두면 중지 버튼으로 바로 깸. 중지면 True"""
    stop = getattr(args, "stop", None)
    if stop is None:
        time.sleep(secs)
        return False
    if stop.wait(secs):
        print("감시를 중지했습니다.")
        return True
    return False


def args_for(argv=None):
    """명령줄 옵션 해석. ui.py도 같은 규칙을 쓰도록 분리"""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["watch", "url", "text", "render"])
    ap.add_argument("target", nargs="?", help="기사 주소 / 명단 파일 / JSON 파일")
    ap.add_argument("--team", choices=list(CLUBS), default="liverpool", help="팀 (url은 주소로 자동)")
    ap.add_argument("--formation", choices=list(SLOTS), help="기본: 명단으로 추정")
    ap.add_argument("--opponent", help="상대 이름 (기본: 기사 제목에서)")
    ap.add_argument("--comp", help='대회 (예: "카라바오컵 8강 · 안필드")')
    ap.add_argument("--info", help='셋째 줄 (예: "12월 17일 05:00 (한국시간)")')
    ap.add_argument("--kickoff", help='한국시간 "YYYY-MM-DD HH:MM"')
    ap.add_argument("--every", type=int, default=60, help="확인 간격(초), 최소 30")
    a = ap.parse_args(argv)
    a.every = max(a.every, 30)
    if a.kickoff and not a.info:
        ko = datetime.strptime(a.kickoff, "%Y-%m-%d %H:%M")
        a.info = f"{ko.month}월 {ko.day}일 {ko:%H:%M} (한국시간)"
    if a.mode != "watch" and not a.target:
        ap.error("대상을 함께 적어 주세요.")
    return a


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = args_for()
    try:
        if a.mode == "watch":
            return 0 if watch(a) else 1
        if a.mode == "url":
            from_url(a.target, a)
        elif a.mode == "text":
            finish(build(Path(a.target).read_text(encoding="utf-8-sig"), a))
        else:
            render(a.target)
    except KeyboardInterrupt:
        return 130
    except Exception as ex:
        print("[오류]", ex)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

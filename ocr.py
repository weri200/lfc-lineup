#!/usr/bin/env python3
"""라인업 이미지 -> 명단 글자. 윈도우 내장 글자 인식(Windows.Media.Ocr)을 써서 설치할 것이 없음.

  python ocr.py <이미지> [--team liverpool]    읽은 명단을 출력(그래픽은 만들지 않음)

읽은 단어를 선수 파일 이름과 맞춰 걸러내므로 상대 팀·감독·광고 글자는 빠짐.
선발과 교체는 "SUBS"·"교체" 같은 제목 근처에 있는 선수를 교체로 봄. 틀릴 수 있어 화면에서 확인 후 만들기.
"""
import base64, difflib, os, re, subprocess, sys

import lineup as L

# 영어 인식기가 있으면 영어로, 없으면 사용자 언어(한국어도 영문을 대체로 읽음). 결과: 줄번호\tx\ty\tw\th\t글자
PS = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $null = $task.Wait(-1); $task.Result }
$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:OCR_IMG)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$en = [Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]::new('en-US')
if ([Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($en)) { $eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($en) }
else { $eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }
$res = Await ($eng.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
"size`t$($bmp.PixelWidth)`t$($bmp.PixelHeight)"
$i = 0
foreach ($line in $res.Lines) {
  foreach ($w in $line.Words) { $r = $w.BoundingRect; "$i`t$($r.X)`t$($r.Y)`t$($r.Width)`t$($r.Height)`t$($w.Text)" }
  $i++
}
"""
HEADER = re.compile(r"(?i)^(subs|substitutes?|bench|교[체제]|후보)")  # 한국어 인식기는 "교체"를 "교제"로 읽기도 함
# 한국어 인식기가 영문에서 자주 헷갈리는 글자. l과 I는 구분이 안 돼 양쪽 다 i로 접음
LOOKALIKE = str.maketrans({"『": "r", "』": "r", "0": "o", "1": "l", "5": "s", "|": "l"})
MAGIC = (b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"BM", b"RIFF")  # png jpg gif bmp webp


def read_image(path):
    """이미지의 단어들. [(줄번호, x, y, w, h, 글자)], (너비, 높이)"""
    if os.name != "nt":
        raise RuntimeError("이미지 글자 인식은 윈도우에서만 됩니다.")
    cmd = ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand",
           base64.b64encode(PS.encode("utf-16-le")).decode()]
    r = subprocess.run(cmd, capture_output=True, timeout=120, env={**os.environ, "OCR_IMG": str(os.path.abspath(path))})
    out = r.stdout.decode("utf-8", "replace").splitlines()
    if r.returncode or not out or not out[0].startswith("size"):
        raise RuntimeError("이미지를 읽지 못했습니다: " + r.stderr.decode("utf-8", "replace").strip()[-300:])
    size = tuple(float(v) for v in out[0].split("\t")[1:3])
    words = []
    for ln in out[1:]:
        p = ln.split("\t", 5)
        if len(p) == 6:
            words.append((int(p[0]), *map(float, p[1:5]), p[5]))
    return words, size


def fold(s):
    if re.search(r"[^\W\d_]", s):  # 등번호 같은 숫자만 있는 단어는 그대로(키에서 빠짐)
        s = s.translate(LOOKALIKE)
    return L.key(s).replace("l", "i")


def similar(a, b):
    # 짧은 이름(Tel, Reis)은 정확히 같을 때만. 긴 이름은 글자 한두 개 틀려도 인정
    return a == b if len(b) <= 4 else difflib.SequenceMatcher(None, a, b).ratio() >= 0.8


def match_players(words, squad):
    """단어를 선수 파일 이름과 맞춤. 이름 하나가 단어 1~3개("Van de Ven", "Alexis Mac Allister")일 수 있음.
    [(선수 이름, x중심, y중심)] 이미지 읽는 순서대로"""
    lines = {}
    for w in words:
        lines.setdefault(w[0], []).append(w)
    # 선수 이름의 단어 수만큼 붙여서 비교(앞의 이름 "Alexis"는 남겨 둠). 단어가 많은 이름부터: "Jack Fletcher" 먼저
    people = sorted(((fold(p["name"]), p) for p in squad.values()), key=lambda kp: -len(kp[1]["name"].split()))
    found, seen = [], set()
    for ln in sorted(lines):
        ws = lines[ln]
        keys = [fold(w[5]) for w in ws]
        used = [False] * len(ws)
        for k, p in people:
            if p["name"] in seen:
                continue
            for n in {len(p["name"].split()), 1}:  # 글자 인식이 "VanDijk"처럼 붙여 읽을 때를 위해 1도
                hit = next((i for i in range(len(ws) - n + 1)
                            if not any(used[i:i + n]) and similar("".join(keys[i:i + n]), k)), None)
                if hit is None:
                    continue
                box = ws[hit:hit + n]
                x0, y0 = min(b[1] for b in box), min(b[2] for b in box)
                x1, y1 = max(b[1] + b[3] for b in box), max(b[2] + b[4] for b in box)
                found.append((p["name"], (x0 + x1) / 2, (y0 + y1) / 2, ln))
                seen.add(p["name"])
                used[hit:hit + n] = [True] * n
                break
    found.sort(key=lambda f: (f[3], f[1]))
    return [f[:3] for f in found]


def split_xi(players, words):
    """선발 11명과 교체로 나눔. 교체 제목이 있으면 그 제목에 가까운 선수부터 교체로"""
    names = [p[0] for p in players]
    extra = len(players) - 11
    if extra <= 0:
        return names, [], None if extra == 0 else f"선수를 {len(players)}명만 찾았습니다. 빠진 선수를 직접 넣어 주세요."
    head = next((w for w in words if HEADER.match(w[5].strip(" :."))), None)
    if not head:
        return names[:11], names[11:], "교체 명단 제목을 못 찾아 읽은 순서로 나눴습니다. 선발·교체를 확인해 주세요."
    hx, hy = head[1], head[2]
    # 제목보다 위에 있는 선수는 교체가 아님
    below = [p for p in players if p[2] >= hy - head[4]]
    if 9 <= len(players) - len(below) <= 11:
        subs = below  # 아래 띠에 교체만 모인 모양. 못 읽은 선수가 있어도 선발·교체가 섞이지 않음
    else:  # 옆 칸 모양: 제목에 가까운 선수부터 교체로
        subs = sorted(below, key=lambda p: (p[1] - hx) ** 2 + (p[2] - hy) ** 2)[:extra]
    sub_names = {p[0] for p in subs}
    xi = [n for n in names if n not in sub_names]
    warn = (None if len(xi) == 11 else f"선발을 {len(xi)}명만 찾았습니다. 빠진 선수를 직접 넣어 주세요." if len(xi) < 11
            else f"선발이 {len(xi)}명입니다. 교체 선수를 Subs 줄로 옮겨 주세요.")
    return xi, [n for n in names if n in sub_names], warn


def lineup_text(path, team=None):
    """이미지 -> (팀, 명단 글자, 안내). team이 없으면 선수를 가장 많이 찾은 팀"""
    words, _ = read_image(path)
    if not words:
        raise ValueError("이미지에서 글자를 찾지 못했습니다.")
    teams = [team] if team else list(L.CLUBS)
    best = max(((t, match_players(words, L.load_squad(t))) for t in teams), key=lambda tp: len(tp[1]))
    team, players = best
    if len(players) < 5:
        raise ValueError("선수 이름을 거의 찾지 못했습니다. 팀을 확인하거나 더 선명한 이미지를 넣어 주세요.")
    xi, subs, warn = split_xi(players, words)
    text = f"{L.CLUBS[team]['label']}: {', '.join(xi)}\nSubs: {', '.join(subs)}"
    return team, text, warn


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    team = args[args.index("--team") + 1] if "--team" in args else None
    team, text, warn = lineup_text(args[0], team)
    print(f"[{team}]\n{text}")
    if warn:
        print("[확인]", warn)


if __name__ == "__main__":
    main()

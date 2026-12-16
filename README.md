# 라인업 그래픽 생성기 (프리미어리그 빅6)

경기 전 구단이 발표한 선발·교체 명단을 1080×1350 PNG 라인업 그래픽으로 만들어 줍니다.
구단 홈페이지 기사 주소를 넣거나 명단을 붙여넣으면, 포메이션과 자리를 추정해 등번호와 함께 그려 줍니다.
커뮤니티 게시는 자동으로 하지 않습니다. 이미지를 확인한 뒤 직접 올려 주세요.

> **비공식 팬 프로젝트입니다.** 리버풀, 아스널, 맨체스터 시티, 맨체스터 유나이티드, 첼시, 토트넘 홋스퍼 구단 및
> 프리미어리그와 관계가 없고 승인이나 후원을 받지 않았습니다. 자세한 내용은 [안내와 연락처](#안내와-연락처)를 봐 주세요.

## 예시

<p>
<img src="docs/examples/liverpool.png" width="32%" alt="리버풀 예시">
<img src="docs/examples/arsenal.png" width="32%" alt="아스널 예시">
<img src="docs/examples/mancity.png" width="32%" alt="맨시티 예시">
</p>
<p>
<img src="docs/examples/manutd.png" width="32%" alt="맨유 예시">
<img src="docs/examples/chelsea.png" width="32%" alt="첼시 예시">
<img src="docs/examples/tottenham.png" width="32%" alt="토트넘 예시">
</p>

- 팀마다 상징색과 구단 이름 글자만 바꾼 같은 틀을 씁니다. 엠블럼과 유니폼 무늬는 넣지 않습니다.
- 골키퍼 등번호는 강조색으로 표시하고, 아래 띠에 교체 명단을 넣습니다.
- 오른쪽 아래의 작은 `github.com/weri200`은 만든 사람 서명입니다.

## 준비 (한 번만)
1. [python.org](https://www.python.org/)에서 Python 3.10 이상을 설치합니다.
2. `1_install.bat`을 실행합니다. 이미지는 윈도우에 기본으로 있는 Edge 브라우저로 그립니다(따로 설치할 필요 없음).

## 쓰는 법

### 화면으로 (추천): `4_ui.bat`
실행하면 브라우저에 로컬 화면(`http://127.0.0.1:8765`)이 열립니다. 검은 창을 닫으면 프로그램도 꺼집니다.

1. 팀을 고르고, 필요하면 상대 팀(한글), 대회, 포메이션을 적습니다. 비워 두면 기사와 명단에서 추정합니다.
2. 아래 방법 중 하나로 만듭니다.
   - **기사 주소**: 구단 홈페이지의 라인업 기사 주소를 붙여넣습니다. 팀은 주소를 보고 자동으로 고릅니다.
   - **명단 붙여넣기**: `Liverpool: 선수1, 선수2, …` / `Subs: …` 형식의 명단을 붙여넣습니다.
   - **이미지**: 구단 SNS나 홈페이지의 라인업 이미지를 복사해 화면에서 Ctrl+V(또는 파일 선택)를 누르면,
     이미지 속 선수 이름을 읽어 명단 칸을 채우고 팀도 자동으로 고릅니다. 확인하고 고친 뒤 "만들기"를 누르세요.
   - **감시 시작**(자동 감시가 되는 팀만, 지금은 맨시티): 새 라인업 기사가 올라올 때까지 1분마다 확인하다가 자동으로 만듭니다.
     킥오프 시각을 넣으면 그 시각에 멈추고, 비우면 4시간 동안 확인합니다. 다른 팀을 고르면 버튼이 꺼집니다. PC 절전 모드에 주의하세요.
3. 완성된 그래픽이 화면에 바로 나오고, `output` 폴더에 저장됩니다.

### 메모장으로: `3_paste_list.bat`
메모장에 명단을 붙여넣고 저장한 뒤 닫으면 바로 만들고 `output` 폴더를 엽니다(리버풀 기준).

### 이미지 인식 안내
- 윈도우에 내장된 글자 인식(Windows OCR)을 써서 따로 설치할 것이 없고, 이미지는 이 PC 밖으로 나가지 않습니다.
- 읽은 단어를 선수 파일 이름과 맞춰서 상대 팀·감독·광고 글자는 빠집니다. 선수 파일에 없는 선수는 찾지 못합니다.
- "SUBS", "교체" 같은 제목 근처의 선수를 교체로 봅니다. 글꼴이 독특하면 한두 명을 못 읽을 수 있으니 꼭 확인해 주세요.
- 윈도우 설정 > 시간 및 언어 > 언어에서 **영어**를 추가하면 영문 이름을 더 정확하게 읽습니다.
- SNS 링크를 넣는 방식은 없습니다. 플랫폼 약관이 무단 자동 수집을 막아서, 이미지를 직접 복사해 넣는 방식만 지원합니다.

### 명령으로
    py lineup.py url https://www.liverpoolfc.com/news/...                 기사 주소로
    py lineup.py text list.txt --team chelsea --opponent 아스널            붙여넣은 명단으로
    py lineup.py text list.txt --opponent 본머스 --formation 4-3-3         포메이션 직접 지정
    py lineup.py watch --team mancity --kickoff "2026-12-20 00:00"         킥오프 90분 전부터 감시(맨시티만)
    py lineup.py render output/20261220_014500.json                        자리를 고친 뒤 다시 만들기
    py ocr.py lineup.png                                                   이미지에서 읽은 명단 보기

`--team`은 `liverpool`, `arsenal`, `mancity`, `manutd`, `chelsea`, `tottenham` 중 하나입니다(기본 리버풀).
`--comp`(대회 이름), `--info`(셋째 줄, 예: 킥오프 시각)도 쓸 수 있습니다.

## 팀별 지원

| 팀 | 자동 감시 | 기사 주소 | 명단 붙여넣기 | 비고 |
|---|---|---|---|---|
| 리버풀 | × | ○ | ○ | 구단 약관이 자동·반복 추출을 금지 |
| 아스널 | × | ○ | ○ | 기사 목록이 자바스크립트로 그려지고 요청이 몰리면 막힘 |
| 맨시티 | ○ | ○ | ○ | 뉴스 사이트맵으로 감시(실전 미확인) |
| 맨유 | × | ○ | ○ | 라인업 기사 주소가 매번 달라 감시 불가 |
| 첼시 | × | × | ○ | 구단 약관이 자동 수집을 금지해 홈페이지를 읽지 않음 |
| 토트넘 | × | × | ○ | 구단 약관이 스크래핑·크롤링을 금지해 홈페이지를 읽지 않음 |

기사 주소를 넣으면 그 기사 한 번만 읽습니다. 첼시와 토트넘은 기사 주소도 받지 않으니 명단을 직접 복사해 붙여넣어 주세요.

## 자동 감시 시도 기록
모든 팀에 자동 감시를 붙이려고 몇 가지 방법을 시도했고, 약관과 홈페이지 구조상 문제없는 맨시티만 남겼습니다.
다른 팀은 라인업 기사를 직접 넣어 주세요. 구단 공식 앱의 라인업 푸시 알림을 켜 두면 편합니다.

| 방법 | 결과 |
|---|---|
| 구단 홈페이지 기사 목록을 1분마다 확인 | 맨시티만 사용. 리버풀·첼시·토트넘은 이용약관이 자동·반복 수집을 금지하고, 아스널은 목록이 자바스크립트로 그려지며, 맨유는 기사 주소가 매번 다름 |
| 구단 SNS(X, 인스타그램) 확인 | 검토만 함. X는 읽기 API가 유료이고, 둘 다 플랫폼 약관이 무단 자동 수집을 금지하며, 라인업이 대부분 이미지라 글자 인식이 필요함 |
| 축구 데이터 API(API-Football) | 약관 검토까지 함. 자동 접근은 허용하지만 데이터 게시 권리는 사용자 책임이고, 무료 플랜의 데이터 범위(이번 시즌 포함 여부)는 확인 못 함. 라인업이 킥오프 20~40분 전에 들어와 구단 발표보다 늦음 |

## 자리 고치기
기사에는 포지션이 없어서, 선수 파일의 선호 자리를 보고 포메이션(4-2-3-1, 4-3-3, 4-4-2, 3-4-3, 3-5-2)과 자리를 추정합니다.
골키퍼는 골키퍼 자리에만, 공격수는 수비 줄에 서지 않도록 막아 둡니다.

추정이 틀렸으면 `output`에 PNG와 함께 생긴 JSON 파일에서 선수 순서를 바꾸고 `render`로 다시 만듭니다.
맨 윗줄이 공격수, 맨 아랫줄이 골키퍼이고, 각 줄은 왼쪽부터입니다.

## 선수 파일
등번호와 선호 자리는 팀마다 파일로 둡니다. 영입이나 등번호 변경이 있으면 고쳐 주세요.

| 팀 | 파일 |
|---|---|
| 리버풀 | `squad.json` |
| 아스널 | `squad_arsenal.json` |
| 맨시티 | `squad_mancity.json` |
| 맨유 | `squad_manutd.json` |
| 첼시 | `squad_chelsea.json` |
| 토트넘 | `squad_tottenham.json` |

등번호는 2026-12-17 프리미어리그 선수단 페이지 기준이고, 선호 자리는 추정값입니다.
파일에 없는 선수는 번호 없이 이름만 나옵니다.

## 휴대폰 알림 (선택)
디스코드 채널의 웹훅 주소를 환경 변수 `DISCORD_WEBHOOK_URL`에 넣으면 완성된 이미지가 채널로 옵니다.
웹훅 주소는 비밀번호처럼 다루고 다른 사람에게 보여 주지 마세요.

## 개발
    py -m pip install pytest
    py -m pytest -q tests

- `lineup.py`: 기사 읽기, 명단 읽기, 자리 배치, 그래픽(HTML → PNG) 만들기
- `ui.py`: 표준 라이브러리만 쓰는 로컬 웹 화면
- `ocr.py`: 이미지 글자 인식(윈도우 내장)과 선수 이름 맞추기
- `fonts/`: Anton, Barlow Condensed, Noto Sans KR (OFL 라이선스)
- `docs/examples/`: README 예시 이미지

## 안내와 연락처

이 프로젝트는 개인 팬이 경기 전 라인업을 보기 좋게 정리하려고 만든 비공식 도구입니다.
리버풀, 아스널, 맨체스터 시티, 맨체스터 유나이티드, 첼시, 토트넘 홋스퍼 구단과 프리미어리그 및 그 밖의 단체와 관계가 없고,
승인이나 후원을 받지 않았습니다.

- 구단 이름, 선수 이름, 대회 이름과 관련 상표는 각 권리자의 것입니다.
- 구단 엠블럼과 유니폼 무늬는 쓰지 않습니다. 그래픽에는 구단 이름 글자와 단색만 씁니다.
- 명단은 구단 홈페이지에 공개된 기사에서 읽으며, 기사 본문을 저장하거나 다시 배포하지 않습니다.
- 각 구단 이용약관을 확인해, 자동 수집을 금지한 구단(첼시, 토트넘)의 홈페이지는 읽지 않고,
  자동 추출을 금지한 리버풀은 자동 감시 없이 사용자가 넣은 기사 주소만 그때 한 번 읽습니다.
- 자동 감시는 약관이 막지 않은 구단(맨시티)만 하며, robots.txt에서 막지 않은 페이지만 30초 이상 간격으로 읽습니다.
- 상업적으로 쓰지 않습니다.

구단이나 권리자에게 피해를 주거나 시비가 생길 수 있는 부분이 있다면 의도한 것이 아닙니다.
문제가 있으면 **myungyun02@naver.com** 으로 연락해 주세요. 확인하는 대로 고치거나 내리겠습니다.

### Notice (English)

This is an unofficial, non-commercial fan project. It is not affiliated with, endorsed by, or sponsored by
Liverpool, Arsenal, Manchester City, Manchester United, Chelsea, Tottenham Hotspur, the Premier League,
or any other club or organisation.
Club names, player names, competition names and related trademarks belong to their respective owners.
No club crests or kit designs are used. Line-ups are read from articles publicly posted on club websites;
article content is not stored or redistributed. Websites whose terms forbid automated collection
(Chelsea, Tottenham Hotspur) are not accessed at all, and line-ups for those clubs are pasted in by hand.
For Liverpool there is no automatic monitoring; only an article URL entered by the user is read, once.
Automatic monitoring is used only for clubs whose terms do not forbid it (currently Manchester City),
reading only pages not disallowed by robots.txt, at most once every 30 seconds.

Any infringement or harm to a club or rights holder is unintentional.
If you have any concern, please contact **myungyun02@naver.com** and it will be corrected or removed promptly.

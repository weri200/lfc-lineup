# 라인업 그래픽 생성기 (프리미어리그 빅6)

구단 홈페이지에 1군 라인업 기사가 올라오면 명단을 읽어 1080×1350 PNG를 만듭니다.
갤러리 게시는 자동으로 하지 않습니다. 이미지를 확인한 뒤 직접 올려 주세요.

> **비공식 팬 프로젝트입니다.** 리버풀, 아스널, 맨체스터 시티, 맨체스터 유나이티드, 첼시, 토트넘 홋스퍼 구단과 프리미어리그와 관계가 없고 승인이나 후원을 받지 않았습니다.
> 문제가 될 만한 부분은 [안내와 연락처](#안내와-연락처)를 봐 주세요.

## 준비 (한 번만)
1. python.org에서 Python 3.10 이상을 설치합니다.
2. `1_install.bat`을 실행합니다. 브라우저는 윈도우에 있는 Edge를 그대로 씁니다.

## 경기 날
- `4_ui.bat` (추천): 브라우저에 화면이 열립니다. 구단 홈페이지에 라인업 기사가 올라오면 기사 주소를 넣거나
  명단을 붙여넣어 만듭니다. 진행 기록과 완성된 그래픽이 화면에 바로 나옵니다.
  맨시티는 "감시 시작"으로 새 기사를 기다렸다가 자동으로 만들 수도 있습니다(킥오프 시각을 넣으면 그 시각에 멈춤).
- `3_paste_list.bat`: 메모장에 명단을 붙여넣고 저장한 뒤 닫으면 바로 만듭니다.

결과는 `output` 폴더에 생깁니다.

## 팀
| 팀 | 자동 감시 | 기사 주소 | 명단 붙여넣기 |
|---|---|---|---|
| 리버풀 | × (구단 약관) | ○ | ○ |
| 맨시티 | ○ (실전 미확인) | ○ | ○ |
| 아스널 | × (홈페이지 구조) | ○ | ○ |
| 맨유 | × (기사 주소가 매번 다름) | ○ | ○ |
| 첼시 | × | × | ○ |
| 토트넘 | × | × | ○ |

리버풀은 이용약관이 자동·반복 추출을 금지해서 자동 감시를 껐습니다. 기사 주소를 직접 넣으면 그 기사 한 번만 읽습니다.
첼시와 토트넘은 구단 이용약관이 자동 수단으로 내용을 긁어 가는 것을 금지해서 홈페이지를 아예 읽지 않습니다.
명단은 직접 복사해서 붙여넣어 주세요. 기사 주소를 넣으면 팀은 주소를 보고 자동으로 고르고,
명단 붙여넣기는 화면에서 팀을 먼저 고르세요. 상대 팀 이름은 한글로 넣으면 그대로 나옵니다.

## 명령으로 쓰기
    py lineup.py url https://www.liverpoolfc.com/news/...
    py lineup.py watch --team mancity --kickoff "2026-12-20 00:00"   (킥오프 90분 전부터 1분마다 확인)
    py lineup.py text list.txt --team arsenal --opponent 첼시
    py lineup.py text list.txt --opponent 본머스 --formation 4-3-3   (포메이션을 빼면 명단으로 추정)

## 자리 고치기
기사에는 포지션이 없어서 `squad.json`의 선호 자리로 포메이션(4-2-3-1, 4-3-3, 4-4-2, 3-4-3, 3-5-2)과 자리를 추정합니다.
골키퍼는 골키퍼 자리에만, 공격수는 수비 줄에 서지 않도록 막아 둡니다.
틀렸으면 `output`의 JSON에서 선수 순서를 바꾸고 다시 만듭니다.
맨 윗줄이 공격수, 맨 아랫줄이 골키퍼이고, 각 줄은 왼쪽부터입니다.

    py lineup.py render output/20261220_014500.json

영입이나 등번호 변경이 있으면 `squad.json`(리버풀) 또는 `squad_<팀>.json`(예: `squad_mancity.json`)을 고치세요.

## 휴대폰 알림 (선택)
디스코드 채널의 웹훅 주소를 환경 변수 `DISCORD_WEBHOOK_URL`에 넣으면 이미지가 채널로 옵니다.
웹훅 주소는 비밀번호처럼 다루고 다른 사람에게 보여 주지 마세요.

글꼴(Anton, Barlow Condensed, Noto Sans KR)은 OFL 라이선스이며 `fonts`에 사본이 있습니다.

## 안내와 연락처

이 프로젝트는 개인 팬이 경기 전 라인업을 보기 좋게 정리하려고 만든 비공식 도구입니다.
리버풀, 아스널, 맨체스터 시티, 맨체스터 유나이티드, 첼시, 토트넘 홋스퍼 구단과 프리미어리그 및 그 밖의 단체와 관계가 없고, 승인이나 후원을 받지 않았습니다.

- 구단 이름, 선수 이름, 대회 이름과 관련 상표는 각 권리자의 것입니다.
- 구단 엠블럼과 유니폼 무늬는 쓰지 않습니다. 그래픽에는 구단 이름 글자와 단색만 씁니다.
- 명단은 구단 홈페이지에 공개된 기사에서 읽으며, 기사 본문을 저장하거나 다시 배포하지 않습니다.
  robots.txt에서 막지 않은 페이지만 읽고, 확인 간격은 30초 이상으로 제한합니다.
  이용약관이 자동 수집을 금지한 구단(첼시, 토트넘)의 홈페이지는 읽지 않고, 리버풀은 자동 감시 없이 사용자가 넣은 기사 주소만 읽습니다.
- 상업적으로 쓰지 않습니다.

구단이나 권리자에게 피해를 주거나 시비가 생길 수 있는 부분이 있다면 의도한 것이 아닙니다.
문제가 있으면 **myungyun02@naver.com** 으로 연락해 주세요. 확인하는 대로 고치거나 내리겠습니다.

### Notice (English)

This is an unofficial, non-commercial fan project. It is not affiliated with, endorsed by, or sponsored by
Liverpool, Arsenal, Manchester City, Manchester United, Chelsea, Tottenham Hotspur, the Premier League,
or any other club or organisation.
Club names, player names, competition names and related trademarks belong to their respective owners.
No club crests or kit designs are used. Line-ups are read from articles publicly posted on club websites;
article content is not stored or redistributed, only pages not disallowed by robots.txt are read,
and requests are limited to one every 30 seconds or more. Websites whose terms forbid automated collection
(Chelsea, Tottenham Hotspur) are not accessed at all; line-ups for those clubs are pasted in by hand.
For Liverpool there is no automatic monitoring; only an article URL entered by the user is read, once.

Any infringement or harm to a club or rights holder is unintentional.
If you have any concern, please contact **myungyun02@naver.com** and it will be corrected or removed promptly.

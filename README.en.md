# Line-up Graphic Generator (Premier League Big Six)

**English** | [한국어](README.md)

Turns the starting XI and substitutes that a club announces before a match into a 1080×1350 PNG line-up graphic.
Paste a club website article URL, a team sheet, or a line-up image, and it estimates the formation and positions
and draws each player with their shirt number.
Nothing is posted to any community automatically. Check the image and upload it yourself.

> **This is an unofficial fan project.** It is not affiliated with, endorsed by, or sponsored by Liverpool, Arsenal,
> Manchester City, Manchester United, Chelsea, Tottenham Hotspur or the Premier League. See [Notice and contact](#notice-and-contact).

The screen can be switched to English; the progress log and error messages are in Korean, because it was made for a Korean fan community.

## Examples

<p>
<img src="docs/examples/liverpool.png" width="32%" alt="Liverpool example">
<img src="docs/examples/arsenal.png" width="32%" alt="Arsenal example">
<img src="docs/examples/mancity.png" width="32%" alt="Manchester City example">
</p>
<p>
<img src="docs/examples/manutd.png" width="32%" alt="Manchester United example">
<img src="docs/examples/chelsea.png" width="32%" alt="Chelsea example">
<img src="docs/examples/tottenham.png" width="32%" alt="Tottenham example">
</p>

- Every team uses the same layout with only its signature colours and club name changed. No crests or kit designs.
- The goalkeeper's number is shown in an accent colour, and the substitutes go in the band at the bottom.
- The small `github.com/weri200` in the bottom-right corner is the maker's signature.

## Setup (once)
1. Install Python 3.10 or later from [python.org](https://www.python.org/).
2. Run `1_install.bat`. Images are drawn with the Edge browser that comes with Windows (nothing else to install).

## How to use

### With the screen (recommended): `4_ui.bat`
A local page (`http://127.0.0.1:8765`) opens in your browser. Closing the black console window stops the program.
The button at the top right switches the page between **English and Korean** (your choice is remembered); the progress log and error messages stay in Korean.
On the right, the latest graphic is sized to fit the window height so it is fully visible, with the progress log below it.

1. Pick a team and, if you like, enter the opponent (in Korean), competition and formation. Left blank, they are taken from the article or team sheet.
2. Make the graphic in one of these ways:
   - **Article URL**: paste the URL of the line-up article on the club website. The team is chosen from the URL.
   - **Team sheet**: paste a team sheet in the form `Liverpool: Player1, Player2, …` / `Subs: …`.
   - **Image**: copy a line-up image from the club's social media or website and press Ctrl+V on the page (or choose a file).
     The player names in the image are read into the team sheet box and the team is chosen automatically. Check and correct it, then press "만들기" (Make).
   - **Start watching** (only teams that support it, currently Manchester City): checks every minute for a new line-up article and makes the graphic automatically.
     With a kick-off time it stops at kick-off; without one it checks for 4 hours. The button is disabled for other teams. Watch out for PC sleep mode.
3. The finished graphic appears on the page and is saved in the `output` folder.

### With Notepad: `3_paste_list.bat`
Paste a team sheet into Notepad, save and close it, and the graphic is made and the `output` folder opens (Liverpool).

### About image recognition
- It uses the text recognition built into Windows (Windows OCR), so there is nothing to install and the image never leaves your PC (Windows only).
- Results can vary slightly with the language packs installed on the PC. See [Development notes](#development-notes).
- The words it reads are matched against the player file, so opponents, coaches and advertising text are left out. Players not in the player file cannot be found.
- Players near a heading such as "SUBS" or "교체" are treated as substitutes. With unusual fonts it may miss one or two players, so always check.
- Adding **English** under Windows Settings > Time & language > Language makes it read English names more accurately.
- There is no way to paste a social media link. Platform terms forbid unauthorised automated collection, so only copying the image itself is supported.

### From the command line
    py lineup.py url https://www.liverpoolfc.com/news/...                 from an article URL
    py lineup.py text list.txt --team chelsea --opponent 아스널            from a pasted team sheet
    py lineup.py text list.txt --opponent 본머스 --formation 4-3-3         with a fixed formation
    py lineup.py watch --team mancity --kickoff "2026-12-20 00:00"         watch from 90 minutes before kick-off (Man City only)
    py lineup.py render output/20261220_014500.json                        remake after fixing positions
    py ocr.py lineup.png                                                   show the team sheet read from an image

`--team` is one of `liverpool`, `arsenal`, `mancity`, `manutd`, `chelsea`, `tottenham` (default: Liverpool).
`--comp` (competition name) and `--info` (third line, e.g. kick-off time) are also available. Kick-off times are Korean time (KST).

## Support by team

| Team | Auto watch | Article URL | Team sheet | Notes |
|---|---|---|---|---|
| Liverpool | × | ○ | ○ | Club terms forbid automated or systematic extraction |
| Arsenal | × | ○ | ○ | Article list is rendered by JavaScript and requests are blocked when frequent |
| Man City | ○ | ○ | ○ | Watched through the news sitemap (not yet tested on a match day) |
| Man Utd | × | ○ | ○ | Line-up article URLs change every time, so they cannot be watched |
| Chelsea | × | × | ○ | Club terms forbid automated collection, so the website is not read |
| Tottenham | × | × | ○ | Club terms forbid scraping and crawling, so the website is not read |

An article URL you enter is read once. Chelsea and Tottenham do not accept article URLs at all, so copy and paste the team sheet yourself.

## Fixing positions
Articles do not give positions, so the formation (4-2-3-1, 4-3-3, 4-4-2, 3-4-3, 3-5-2) and positions are estimated from each player's preferred positions in the player file.
Goalkeepers are kept in goal, and forwards are kept out of the defensive line.

If the estimate is wrong, reorder the players in the JSON file saved next to the PNG in `output` and remake it with `render`.
The top row is the forwards, the bottom row is the goalkeeper, and each row runs from left to right.

## Player files
Shirt numbers and preferred positions are kept in one file per team. Update them after signings or number changes.

| Team | File |
|---|---|
| Liverpool | `squad.json` |
| Arsenal | `squad_arsenal.json` |
| Man City | `squad_mancity.json` |
| Man Utd | `squad_manutd.json` |
| Chelsea | `squad_chelsea.json` |
| Tottenham | `squad_tottenham.json` |

Shirt numbers follow the Premier League squad pages as of 2026-12-17; preferred positions are estimates.
Names use their original spelling (Ødegaard, Šeško, Kovačić, etc.). An article that writes `Odegaard` without special letters still finds the same player.
Players not in the file appear with their name only, without a number.

## Phone notification (optional)
Put a Discord channel webhook URL in the environment variable `DISCORD_WEBHOOK_URL` and finished images are sent to that channel.
Treat the webhook URL like a password and do not show it to anyone.

## Development
    py -m pip install pytest
    py -m pytest -q tests

- `lineup.py`: reading articles and team sheets, placing players, drawing the graphic (HTML → PNG)
- `ui.py`: local web page using only the standard library
- `ocr.py`: image text recognition (built into Windows), matching player names, splitting starters and substitutes
- `fonts/`: Anton, Barlow Condensed, Noto Sans KR (OFL licence)
- `docs/examples/`: example images for the README

## Development notes
What was considered and tried while building this, and why each choice was made. Approaches that were not adopted are included too.

### Where to read the line-up from
- **Club website articles** were chosen instead of X (Twitter): the team sheet is in text, so it is accurate. Each club's own site is read (not the Premier League site).
- The terms of use of all Big Six clubs were read.

| Club | What the terms say about automated collection | Decision |
|---|---|---|
| Liverpool | Mass, automated or systematic extraction forbidden; personal, non-commercial use | No auto watch; only an article URL entered by the user is read, once |
| Chelsea | Automated scraping and data harvesting forbidden | Website not read; team sheet paste only |
| Tottenham | Scraping, crawling and bots explicitly forbidden | Website not read; team sheet paste only |
| Man City, Man Utd | Personal, non-commercial use only; no clause on automated means found | Article URLs used; Man City is also watched |
| Arsenal | Terms page blocks automated access (503), so it could not be read | Article URLs only |

### Auto watch
Several ways of watching every team automatically were tried; only Manchester City, where the terms and site structure allow it, was kept.
For other teams, enter the line-up article yourself. Turning on line-up push notifications in the club's official app helps.

| Approach | Result |
|---|---|
| Check the club website's article list every minute | Used for Man City only (news sitemap). Liverpool, Chelsea and Tottenham forbid it in their terms; Arsenal's list is rendered by JavaScript and blocks frequent requests; Man Utd's article URLs change every time |
| Check club social media (X, Instagram) | Reviewed only. X's read API is paid, both platforms' terms forbid unauthorised automated collection, and line-ups are mostly images |
| Football data API (API-Football) | Full terms reviewed. Automated access is allowed (one account per person, no resale, respect per-minute limits), but the right to publish the data is the user's responsibility, and whether the free plan covers the current season can only be checked after signing up. Line-ups arrive 20–40 minutes before kick-off, later than the clubs' own announcements (about 60–75 minutes before) |

At one point auto watch was removed entirely, then restored for the teams where it is possible. On the screen, "Start watching" is enabled only when such a team is selected.

### Entering line-ups from images or social media links
- **Social media links**: not supported. Most posts are blocked when read by a program without logging in, and getting around that would break the platforms' terms.
- **Images**: when the user copies an image in, its text is read. A person checks the result before the graphic is made.
  - Words are matched to similar names in that team's player file, so slightly misread names are still found and opponents, coaches and advertising text are filtered out.
  - Starters and substitutes are split by where the "SUBS" / "교체" heading is. If only substitutes sit in a band below the heading, everyone below it is a substitute; in a side-column layout, the players closest to the heading are taken as substitutes.
  - Tested on the six example images: every starter/substitute split was correct, and 0–2 players per team were missed (4 for Man City, whose sky-blue background makes white text hard to read). Not yet tested on real club graphics.

### Which text recognition engine to use (under consideration)
The text recognition built into Windows is used for now. It needs no installation, but results depend on the language packs installed on the PC.
The PC it was built on has only the Korean recogniser, which confuses some English letters (r→『, l→I, o→0, "교체"→"교제"). Look-alike letters are therefore folded together before comparing.

Options reviewed for reading the same way on every computer:

| Option | Pros | Cons |
|---|---|---|
| Windows built-in recognition (current) | Nothing to install; the image never leaves the PC | Results vary with language packs; adding the English pack helps |
| Force the Windows recogniser to English | Nothing extra to install | Every PC needs the English language pack installed by hand |
| RapidOCR (model installed with the program) | Same model and same results on any PC, independent of language packs, fairly strong on unusual fonts | About 100 MB to install. Confirmed to install on Python 3.14; accuracy not yet compared |
| Tesseract | Free | Needs a separate installer; weak on unusual fonts |

Switching to RapidOCR is under consideration; before switching, its accuracy will be compared with the current method on the example images.

### Special letters (Ø, Š, č, etc.)
- At first Ø looked wrong, so the player's name was written as "Odegaard".
- On a closer look the fonts contain all the special letters. The real problem was that **the Ø in the Barlow Condensed font has a right side bearing about 0.1 em too wide** (104 at weight 700 and 160 at weight 600, per 1000 units).
- So only Ø is pulled in by that amount, and player names went back to their original spelling. They are matched to article spellings with the special letters removed.

### Design
- One original Liverpool design is reused for every team with only the signature colours and club name changed. Crests and kit designs are protected designs and are not used.
- On light backgrounds such as sky blue (Man City) and white (Tottenham), white text is hard to see, so text and lines are navy.
- The background used to have the team name falling like rain; it was removed. The signature moved from "weri" in the centre of the pitch to a small white `github.com/weri200` in the bottom-right corner.
- Positions are estimated from preferred positions in the player file because articles do not give them. Penalties prevent only obvious mistakes, such as a goalkeeper outside goal or a forward in the defensive line.

### Posting
- Nothing is posted to the DCInside gallery automatically. CAPTCHAs and posting limits are never bypassed, and fully automatic posting would first need the gallery manager's permission and a check of the site's terms.
- Only making the graphic and the (optional) Discord notification are automatic; posting is done by hand.

## Change log
All work was done on 2026-12-17.

- First version: graphics from Liverpool's official line-up articles, formation estimation, web screen (`4_ui.bat`), Arsenal added
- Unofficial project notice and contact added; repository renamed to `lineup-graphic`
- Team name background text removed; signature added
- All Big Six clubs added (Man City, Man Utd, Chelsea, Tottenham); club terms of use checked
- Liverpool auto watch turned off (terms); Chelsea and Tottenham websites not read
- Signature moved to the bottom-right as `github.com/weri200`; example images added to the README
- Auto watch removed entirely for a while, then restored for the teams where it is possible (Man City)
- Line-up images can be pasted to fill in the team sheet
- Player names shown with their original special letters (Ø spacing corrected)
- English README added
- English/Korean switch added to the screen; the latest graphic moved above the progress log and sized to fit the window

## Notice and contact

This is an unofficial, non-commercial fan project made to present pre-match line-ups nicely.
It is not affiliated with, endorsed by, or sponsored by Liverpool, Arsenal, Manchester City, Manchester United,
Chelsea, Tottenham Hotspur, the Premier League, or any other club or organisation.

- Club names, player names, competition names and related trademarks belong to their respective owners.
- No club crests or kit designs are used. The graphics use only the club name in text and flat colours.
- Line-ups are read from articles publicly posted on club websites; article content is not stored or redistributed.
- Each club's terms of use were checked: websites whose terms forbid automated collection (Chelsea, Tottenham Hotspur) are not accessed at all,
  and for Liverpool, whose terms forbid automated extraction, there is no automatic monitoring; only an article URL entered by the user is read, once.
- Automatic monitoring is used only for clubs whose terms do not forbid it (currently Manchester City),
  reading only pages not disallowed by robots.txt, at most once every 30 seconds.
- It is not used commercially.

Any infringement or harm to a club or rights holder is unintentional.
If you have any concern, please contact **myungyun02@naver.com** and it will be corrected or removed promptly.

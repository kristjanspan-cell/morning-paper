# Morning Paper

A small personal newspaper, written by AI every morning and delivered to a Kindle.

Each issue has calm AI news, one practical AI exercise, a puzzle that teaches a little Python, and a piece on
economics that changes by day. Every story starts on its own page. It takes about ten minutes to read.

## How it works
1. `feeds.py` collects fresh headlines from 28 news and research sources.
2. Claude picks the stories, reads the articles and writes the issue as `issues/<date>.xml`, following `HOW-TO.md`.
3. `make_issue.py` turns that file into an e-book with a cover and contents.
4. `send_to_kindle.py` emails the e-book to the Kindle with the Mail app on a Mac.

A scheduled task in the Claude app runs all four steps each morning.

## Files
| File | What |
|---|---|
| `HOW-TO.md` | The rules: sections, tone, fact checks |
| `topics.md` | Planned puzzles and economics topics |
| `template.xml` | A model issue |
| `issues/` | The text of every issue |
| `puzzles/` | The Python solutions, ready to run |
| `practice.py`, `practice/` | Two-minute Python lessons: type the one missing piece. On a Mac, double-click `Practice.command` |

## Sharing it
`web/` is a small sign-up page for people you invite. They enter a personal code, connect their Kindle, pick the parts they
like and the mornings they want. `send_to_readers.py` then sends them the same issue, without the parts they skipped.
`invite.py` makes a code for one person.

## Make your own
You need a Mac with Python 3 and the Mail app. There is nothing else to install.

1. Write `reader.md`: who the paper is for, what they know and what they like.
2. Put your Send to Kindle address in `kindle-address.txt`, and approve your own email address in your Amazon settings.
3. Build an issue: `python3 make_issue.py 2026-12-30`
4. Send it: `python3 send_to_kindle.py 2026-12-30`

`reader.md`, `kindle-address.txt` and the log of sent issues stay on your computer. Git ignores them.

## Good to know
The summaries are written by AI and can contain mistakes. Every issue links to its original sources.

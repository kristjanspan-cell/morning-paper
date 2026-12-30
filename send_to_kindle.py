"""Email one issue to the owner's Kindle with the Mail app.   python3 send_to_kindle.py 2026-12-31

The address is the only line in kindle-address.txt. Only Kindle addresses are accepted, and each issue is
sent once. sent.log keeps the dates. To send an issue again, remove its line from sent.log."""
import re, subprocess, sys, time
from datetime import datetime
from pathlib import Path

here = Path(__file__).resolve().parent
date = sys.argv[1] if len(sys.argv) == 2 else ""
if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(-[a-z]+)?", date): sys.exit("Give one date, for example 2026-12-31")
book, addr, log = here / f"Morning Paper {date}.epub", here / "kindle-address.txt", here / "sent.log"
if not book.exists(): sys.exit(f"Not sent: {book.name} does not exist")
if not addr.exists(): sys.exit("Not sent: kindle-address.txt is missing")
to = addr.read_text().strip()
if not re.fullmatch(r"[A-Za-z0-9._+-]+@(free\.)?kindle\.com", to): sys.exit("Not sent: kindle-address.txt does not hold a Kindle address")
if log.exists() and any(l.split()[:1] == [date] for l in log.read_text().splitlines()): sys.exit(f"Not sent: the issue of {date} was sent before")

def mail(script, *args):
    r = subprocess.run(["osascript", "-", *args], input=script, capture_output=True, text=True, timeout=120)
    if r.returncode: sys.exit(f"Not sent: Mail answered: {r.stderr.strip()}")
    return r.stdout.strip()

subject = f"Morning Paper {date}"
ok = mail('''on run {toAddr, subj, f}
with timeout of 100 seconds
tell application "Mail"
  set m to make new outgoing message with properties {subject:subj, content:"Morning Paper" & linefeed & linefeed, visible:false}
  tell m
    make new to recipient at end of to recipients with properties {address:toAddr}
    make new attachment with properties {file name:(POSIX file f)} at after the last paragraph
  end tell
  delay 5
  return (send m) as string
end tell
end timeout
end run''', to, subject, str(book))
if ok != "true": sys.exit(f"Not sent: Mail returned {ok!r}")
with log.open("a") as f: f.write(f"{date} handed to Mail {datetime.now():%Y-%m-%d %H:%M}\n")

for _ in range(6):  # wait for Mail to move it to Sent
    time.sleep(5)
    n = mail('''on run {subj}
with timeout of 60 seconds
tell application "Mail" to return (count of (messages of sent mailbox whose subject is subj)) as string
end timeout
end run''', subject)
    if n not in ("", "0"): print(f"Sent to the Kindle: {book.name}"); break
else:
    print("Handed to Mail, but it is not in Sent yet. Check the Outbox in Mail.")

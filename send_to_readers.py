"""Send today's issue to the people who signed up on the web page, each with the parts and on the days they picked.

python3 send_to_readers.py             send
python3 send_to_readers.py --dry-run   build everything and say who would get it, but send nothing

web-keys.json holds the page's address and keys. readers-sent.log keeps who got which issue, so nobody gets one twice.
The owner's own paper goes out separately with send_to_kindle.py."""
import json, re, subprocess, sys, tempfile, urllib.request
from datetime import date, datetime
from pathlib import Path

here = Path(__file__).resolve().parent
today, dry = date.today(), "--dry-run" in sys.argv
PARTS, MOST = {"ai", "puzzle", "economics", "training", "f1", "home"}, 20
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]

def readers():
    keys = json.loads((here / "web-keys.json").read_text())
    req = urllib.request.Request(keys["url"] + "/api/readers", headers={"Authorization": "Bearer " + keys["owner_key"]})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())

def good(name, r):
    """Check everything again here: what comes from the web is not trusted."""
    return (re.fullmatch(r"[a-z0-9]{1,20}", name) and re.fullmatch(r"[a-z0-9._+-]{1,64}@(free\.)?kindle\.com", str(r.get("kindle")))
            and isinstance(r.get("topics"), list) and set(r["topics"]) <= PARTS and isinstance(r.get("days"), list) and set(r["days"]) <= set(DAYS))

def send(to, book):
    script = '''on run {toAddr, subj, f}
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
end run'''
    r = subprocess.run(["osascript", "-", to, f"Morning Paper {today}", str(book)], input=script, capture_output=True, text=True, timeout=120)
    if r.returncode or r.stdout.strip() != "true": raise RuntimeError(r.stderr.strip() or "Mail did not send it")

if not (here / "web-keys.json").exists(): sys.exit("No readers yet: web-keys.json is missing")
if not (here / "issues" / f"{today}.xml").exists(): sys.exit(f"Nothing sent: there is no issue for {today}")
people, log = readers(), here / "readers-sent.log"
sent = set(log.read_text().splitlines()) if log.exists() else set()
if len(people) > MOST: sys.exit(f"Nothing sent: {len(people)} readers, more than the limit of {MOST}")
failed = 0
with tempfile.TemporaryDirectory() as tmp:
    for name, r in sorted(people.items()):
        if not good(name, r): print(f"{name}: skipped, the sign-up is not valid"); failed += 1; continue
        if r.get("other"): print(f"{name} suggests: {re.sub(r'[^\w ,.&()/+-]', ' ', str(r['other']))[:60]}")
        if DAYS[today.weekday()] not in r["days"]: print(f"{name}: not a day they picked"); continue
        if f"{today} {name}" in sent: print(f"{name}: got it before"); continue
        parts = ",".join(sorted(r["topics"])); folder = Path(tmp) / (parts or "front"); book = folder / f"Morning Paper {today}.epub"
        try:
            if not book.exists():
                folder.mkdir()
                subprocess.run([sys.executable, str(here / "make_issue.py"), str(today), "--reader", parts, "--out", str(folder)], check=True, capture_output=True, text=True, timeout=90)
            if dry: print(f"{name}: would get {parts or 'the front page only'}"); continue
            send(r["kindle"], book)
            with log.open("a") as f: f.write(f"{today} {name}\n")
            print(f"{name}: sent at {datetime.now():%H:%M}")
        except Exception as e: print(f"{name}: NOT sent, {str(e)[:200]}"); failed += 1
sys.exit(1 if failed else 0)

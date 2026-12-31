"""Make an invite code for one person.   python3 invite.py ana

The same name always gives the same code. Send the link only to that person."""
import hashlib, hmac, json, re, sys
from pathlib import Path
LETTERS = "23456789abcdefghjkmnpqrstvwxyz"
name = sys.argv[1].lower() if len(sys.argv) == 2 else ""
if not re.fullmatch(r"[a-z0-9]{1,20}", name): sys.exit("Give one short name with plain letters, for example: python3 invite.py ana")
keys = json.loads((Path(__file__).resolve().parent / "web-keys.json").read_text())
code = name + "-" + "".join(LETTERS[b % len(LETTERS)] for b in hmac.new(keys["invite_secret"].encode(), f"invite:{name}".encode(), hashlib.sha256).digest()[:10])
print(f"Link:  {keys['url']}/#{code}\nCode:  {code}")

"""Turn issues/<date>.xml into a Kindle-friendly e-book.   python3 make_issue.py 2026-12-30

For another reader, with only some parts and without the notes meant for the owner:
python3 make_issue.py 2026-12-30 --reader ai,f1 --out /some/folder"""
import sys, zipfile, subprocess, tempfile, html, uuid
import xml.etree.ElementTree as ET
from pathlib import Path

here = Path(__file__).parent
key = sys.argv[1]  # a date, or a date with a word for an extra issue: 2026-12-30-new
date, extra = key[:10], key[10:].replace("-", " ")
issue = ET.parse(here / "issues" / f"{key}.xml").getroot()
secs = issue.findall("section")
folder = here

def for_reader(secs, wanted):
    """Keep the front page, the chosen parts and the last page. Drop what is only for the owner."""
    wanted = {"front", "made", *wanted} | ({"solution"} if "puzzle" in wanted else set())
    secs = [s for s in secs if s.get("id") in wanted]
    for s in secs:
        skip = False
        for e in list(s):
            text = "".join(e.itertext())
            if s.get("id") == "made" and e.tag == "h2": skip = "question" in text.lower()
            gap = text.startswith("The gap:") and "puzzle" not in wanted
            if skip or gap or "Morning paper folder" in text or "mine" in (e.get("class") or "").split(): s.remove(e)
    return secs

if "--reader" in sys.argv:
    secs = for_reader(secs, set(sys.argv[sys.argv.index("--reader") + 1].split(",")))
    folder = Path(sys.argv[sys.argv.index("--out") + 1])
shown, number = issue.get("shown"), issue.get("number")
NAME = "Morning Paper"

CSS = """body{margin:0 4%;line-height:1.45}
h1{font-size:1.7em;line-height:1.15;margin:.4em 0 .5em;padding-bottom:.25em;border-bottom:3px solid}
h2{font-size:1.3em;line-height:1.2;margin:1.7em 0 .4em;page-break-after:avoid;break-after:avoid}
h3{font-size:1.05em;margin:1.2em 0 .3em;page-break-after:avoid;break-after:avoid}
p{margin:0 0 .75em}.lead{font-weight:bold}
.kicker{font-size:.85em;font-style:italic;margin-bottom:.2em}
.why,.do,.note{border-left:3px solid;padding-left:.8em}
.section{font-size:.85em;border-bottom:1px solid;padding-bottom:.3em}
nav ol ol{list-style:none;padding-left:.8em;font-size:.9em}
pre{font-family:monospace;font-size:.8em;line-height:1.4;white-space:pre-wrap;margin:.5em 0 1em;padding:.6em;border:1px solid}
.prompt{border:1px solid;padding:.6em .8em}
.src{font-size:.8em;font-style:italic;margin-bottom:1.4em}
li{margin-bottom:.5em}ol,ul{padding-left:1.4em;margin:.3em 0 1em}
table{border-collapse:collapse;width:100%;margin:.5em 0 1em}
th,td{border-bottom:1px solid;padding:.4em .5em .4em 0;text-align:left;vertical-align:top}
.cover{text-align:center;margin:0;padding:0}.cover img{max-width:100%;max-height:100%}"""

def page(title, body):
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
<head><meta charset="utf-8"/><title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>{body}</body></html>"""

def cover():
    """Draw the cover as SVG, then let macOS turn it into a PNG."""
    heads = [h.text for h in secs[0].findall("h2")]
    y, rows = 640, []
    for h in heads:
        line, lines = "", []
        for w in h.split():
            if len(line) + len(w) > 28: lines.append(line); line = w
            else: line = f"{line} {w}".strip()
        for l in lines + [line]:
            rows.append(f'<text x="350" y="{y}" font-size="58" font-weight="bold">{html.escape(l)}</text>'); y += 72
        y += 26; rows.append(f'<rect x="350" y="{y-52}" width="900" height="2"/>'); y += 40
    inside = " · ".join(s.get("title") for s in [x for x in secs[1:] if x.get("id") not in ("solution", "made")][:4])
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1600" viewBox="0 0 1600 1600"><rect width="1600" height="1600" fill="#fff"/>
<g font-family="Georgia, serif" fill="#000"><rect x="350" y="150" width="900" height="10"/>
<text x="800" y="322" font-size="114" font-weight="bold" text-anchor="middle">{NAME}</text>
<rect x="350" y="395" width="900" height="3"/><text x="350" y="452" font-size="34">{shown}</text>
<text x="1250" y="452" font-size="34" text-anchor="end">{number}</text><rect x="350" y="480" width="900" height="3"/>
{''.join(rows)}<text x="800" y="1500" font-size="32" font-style="italic" text-anchor="middle">{html.escape(inside)}</text></g></svg>"""
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "cover.svg"; p.write_text(svg)
        subprocess.run(["qlmanage", "-t", "-s", "1600", "-o", t, str(p)], check=True, capture_output=True, timeout=30)
        out = Path(t) / "c.png"
        subprocess.run(["sips", "-c", "1600", "1200", f"{p}.png", "--out", str(out)], check=True, capture_output=True, timeout=30)
        return out.read_bytes()

ET.register_namespace("", "")
files = {"style.css": CSS, "cover.xhtml": page(NAME, '<div class="cover"><img src="cover.png" alt="Cover"/></div>')}
def stories(sec):
    """Split a section at every h2, so each story becomes its own file and always starts on a new page."""
    parts = [[]]
    for e in sec:
        if e.tag == "h2" and any(x.tag == "h2" for x in parts[-1]) and sec.get("id") != "made": parts.append([])
        parts[-1].append(e)
    return parts

pages = []  # (file id, title, section title, is it the first page of its section)
for s in secs:
    st = html.escape(s.get("title"))
    for n, part in enumerate(stories(s), 1):
        head = f"<h1>{st}</h1>" if n == 1 else f'<p class="section">{st}</p>'
        h2 = next(("".join(e.itertext()) for e in part if e.tag == "h2"), s.get("title"))
        pid = s.get("id") if n == 1 else f"{s.get('id')}-{n}"
        files[f"{pid}.xhtml"] = page(h2, head + "".join(ET.tostring(e, encoding="unicode") for e in part))
        pages.append((pid, h2, s.get("title"), n == 1))
toc = ""
for s in secs:
    mine = [p for p in pages if p[2] == s.get("title")]
    sub = "".join(f'<li><a href="{p[0]}.xhtml">{html.escape(p[1])}</a></li>' for p in mine) if s.get("id") != "made" else ""
    toc += f'<li><a href="{mine[0][0]}.xhtml">{html.escape(s.get("title"))}</a>{f"<ol>{sub}</ol>" if sub else ""}</li>'
files["nav.xhtml"] = page("In this issue", f'<nav epub:type="toc" id="toc"><h1>In this issue</h1><ol>{toc}</ol></nav>')
uid = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, 'morning-paper-' + key)}"
files["toc.ncx"] = f"""<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="{uid}"/></head>
<docTitle><text>{NAME}</text></docTitle><navMap>{''.join(f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{html.escape(s.get("title"))}</text></navLabel><content src="{s.get("id")}.xhtml"/></navPoint>' for i, s in enumerate(secs, 1))}</navMap></ncx>"""
ids = [p[0] for p in pages]
files["content.opf"] = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">{uid}</dc:identifier><dc:title>{NAME}, {date}{extra}</dc:title><dc:creator>Claude</dc:creator><dc:language>en</dc:language><dc:date>{date}</dc:date>
<meta property="dcterms:modified">{date}T06:00:00Z</meta><meta name="cover" content="cover-img"/></metadata>
<manifest><item id="cover-img" href="cover.png" media-type="image/png" properties="cover-image"/><item id="css" href="style.css" media-type="text/css"/>
<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>{''.join(f'<item id="s-{i}" href="{i}.xhtml" media-type="application/xhtml+xml"/>' for i in ids)}</manifest>
<spine toc="ncx"><itemref idref="cover"/><itemref idref="nav"/>{''.join(f'<itemref idref="s-{i}"/>' for i in ids)}</spine></package>"""

out = folder / f"{NAME} {key}.epub"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
    z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    z.writestr("OEBPS/cover.png", cover())
    for n, c in files.items(): z.writestr("OEBPS/" + n, c)
words = sum(len("".join(s.itertext()).split()) for s in secs)
print(out.name, out.stat().st_size // 1024, "KB,", words, "words")

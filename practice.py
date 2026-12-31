"""A two-minute Python practice: the program is written, you type the one missing piece.

python3 practice.py            the next lesson you have not done
python3 practice.py 1          lesson 1 again
python3 practice.py --check 1  test that lesson 1's own answers work (for the morning run)

Lessons are in practice/<number>.json. Your progress stays in practice-progress.json on this computer."""
import json, subprocess, sys
from pathlib import Path

here = Path(__file__).resolve().parent
saved = here / "practice-progress.json"
GAP = "____"

def run(code):
    """Run a small program and return what it printed and, if it failed, the last line of the error."""
    try: r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: return "", "It did not stop by itself, so I stopped it after 5 seconds."
    return r.stdout.strip(), (r.stderr.strip().splitlines() or [""])[-1]

def lesson(n): return json.loads((here / "practice" / f"{n:02d}.json").read_text())
def numbers(): return sorted(int(p.stem) for p in (here / "practice").glob("[0-9]*.json"))
def show(text): print("\n".join("    " + l for l in text.splitlines()))

def check(n):
    bad = 0
    for i, s in enumerate(lesson(n)["steps"], 1):
        ok = s["code"].count(GAP) == 1 and run(s["code"].replace(GAP, s["answer"]))[0] == s["want"]
        bad += not ok; print(f"lesson {n}, step {i}:", "ok" if ok else "WRONG")
    sys.exit(bool(bad))

def play(n):
    l = lesson(n); steps = l["steps"]
    print(f"\n{l['title']}\n{len(steps)} small steps, about 2 minutes. Type the piece that belongs at {GAP} and press Return.")
    print("Stuck? Type: hint, answer or stop.")
    for i, s in enumerate(steps, 1):
        print(f"\n--- Step {i} of {len(steps)} ---\n{s['task']}\n"); show(s["code"]); print()
        while True:
            try: got = input("> ").strip()
            except (EOFError, KeyboardInterrupt): got = "stop"
            if got.lower() == "stop": print("\nFine. Starting was the hard part, and you did it. See you next time."); return False
            if got.lower() == "hint": print(s["hint"]); continue
            if got.lower() == "answer": print(f"It is:  {s['answer']}\nType it yourself, so your fingers learn it too."); continue
            if not got: continue
            out, err = run(s["code"].replace(GAP, got))
            if out == s["want"] and not err: print("Yes! It prints:"); show(out); print(s["why"]); break
            if err: print("Python could not run that. It says:"); show(err)
            else: print("It runs, but it prints:"); show(out or "(nothing)"); print("We want:"); show(s["want"])
            print("Try again, or type: hint")
    print(f"\nDone! {l['end']}\n"); return True

def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]: check(int(a[1]))
    done = json.loads(saved.read_text()) if saved.exists() else []
    todo = [n for n in numbers() if n not in done]
    if not a and not todo: print("You have done every lesson so far. A new one comes with the next paper.\nTo repeat one: python3 practice.py 1"); return
    n = int(a[0]) if a else todo[0]
    if play(n) and n not in done: saved.write_text(json.dumps(sorted(done + [n])))

if __name__ == "__main__": main()

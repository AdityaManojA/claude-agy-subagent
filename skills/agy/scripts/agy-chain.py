"""Run several agy prompts as turns of ONE headless agy process, so the fixed context is paid once.

Measured (agy 1.5.25, Gemini 4 Hydrogen low): turn 1 counted 22,312 tokens, turn 2 counted 2,135
(20,261 read from cache). Separate `agy -p` calls pay the ~22k again every time.

usage:
  python -I agy-chain.py --id ID [-d DIR] [-a EXTRA_DIR]... [-m low|medium|high] [-w]
                         [--gate "cmd"] [--retries 2] [--out DIR] prompt1.md [prompt2.md ...]

Each prompt file holds its prompt between the first and the last line that is exactly ```
(inner code fences survive). The model suffix is also the reasoning effort: agy rejects an
--effort that differs from it, so there is no separate effort flag.
--gate: a shell command run in DIR after every turn. Exit 0 = pass. On failure its last 40 lines
go back to agy as the next turn, at most --retries times, before the next prompt.
Writes OUT/ID.ndjson (every event) and OUT/ID.err; prints one line per turn with counted tokens.
Exit 0 when every turn succeeded and every gate passed, 1 otherwise.
"""
import argparse, json, os, shutil, subprocess, sys

AGY = shutil.which("agy") or os.path.join(
    os.environ.get("LOCALAPPDATA", os.path.expanduser("~/AppData/Local")), "agy", "bin", "agy.exe")


def body(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    fences = [i for i, l in enumerate(lines) if l == "```"]
    if len(fences) < 2:
        raise SystemExit(f"{path}: no ``` block")
    return "\n".join(lines[fences[0] + 1:fences[-1]])


def turn(text):
    msg = {"event": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}}
    return json.dumps(msg) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("-d", "--dir", default=".")
    ap.add_argument("-a", "--add-dir", action="append", default=[])
    ap.add_argument("-m", "--model", default="medium", help="low, medium or high (also the effort)")
    ap.add_argument("-w", "--write", action="store_true", help="accept-edits; default is read-only plan mode")
    ap.add_argument("--gate")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--timeout", default="1500s")
    ap.add_argument("--out", default=".")
    ap.add_argument("prompts", nargs="+")
    a = ap.parse_args()

    cmd = [AGY, "--input-format", "stream-json", "--output-format", "stream-json", "--disable-slash-commands",
           "--model", f"gemini-4-hydrogen-{a.model}", "--mode", "accept-edits" if a.write else "plan",
           "--print-timeout", a.timeout]
    for x in a.add_dir:
        cmd += ["--add-dir", x]
    cmd.append("-p=")  # -p must come last, or it swallows the next flag as its prompt
    os.makedirs(a.out, exist_ok=True)
    log = open(os.path.join(a.out, a.id + ".ndjson"), "w", encoding="utf-8")
    p = subprocess.Popen(cmd, cwd=a.dir, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=open(os.path.join(a.out, a.id + ".err"), "w"), text=True, encoding="utf-8")
    state = {"total": 0}

    def send_and_wait(text, label):
        p.stdin.write(turn(text))
        p.stdin.flush()
        for line in p.stdout:  # events until this turn's result
            log.write(line)
            log.flush()
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("event") == "result":
                r = ev["result"]
                total = r["usage"]["total_tokens"]
                denied = r.get("denied_actions") or []
                print(f"{label}: {r['status']} counted {total - state['total']} (cumulative {total})"
                      + (f" DENIED {len(denied)}" if denied else ""), flush=True)
                state["total"] = total
                return r
        raise SystemExit("agy exited before the turn finished; see the .err file")

    failed = False
    for path in a.prompts:
        r = send_and_wait(body(path), os.path.basename(path))
        if r["status"] != "SUCCESS" or not (r.get("response") or "").strip():
            failed = True
            break
        for attempt in range(a.retries + 1):
            if not a.gate:
                break
            g = subprocess.run(a.gate, shell=True, cwd=a.dir, capture_output=True, text=True)
            if g.returncode == 0:
                print("  gate: pass", flush=True)
                break
            out = "\n".join((g.stdout + g.stderr).splitlines()[-40:])
            print(f"  gate: FAIL (attempt {attempt + 1})", flush=True)
            if attempt == a.retries:
                failed = True
                break
            send_and_wait("The check failed. Fix only this, smallest change, do not run any command:\n" + out,
                          f"  fix {attempt + 1}")
        if failed:
            break
    p.stdin.close()
    p.wait()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

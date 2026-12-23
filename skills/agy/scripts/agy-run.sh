#!/usr/bin/env bash
# Run one headless Antigravity (agy) job and fail loudly. Prompt comes on stdin.
# Usage: agy-run.sh [-m model] [-d dir] [-a extra_dir]... [-w]
#   -m  agy model (default gemini-4-hydrogen-medium; see `agy models`)
#   -d  working folder agy runs in (default .)
#   -a  extra folder agy may read, outside -d (repeatable)
#   -w  writes allowed (accept-edits); default is read-only (plan)
# Exit: 0 ok, 1 agy error, 2 permission denied or empty answer, 3 quota low, 4 prompt too long
set -u
AGY=$(command -v agy || echo "${LOCALAPPDATA:-$HOME/AppData/Local}/agy/bin/agy.exe")
# macOS has only python3; on Windows python3 can be a Store stub, so try python first.
PY=$(command -v python || command -v python3) || { echo "agy-run: python not found on PATH" >&2; exit 1; }
model=gemini-4-hydrogen-medium; dir=.; mode=plan; extra=()
while getopts "m:d:a:w" o; do case $o in
  m) model=$OPTARG;; d) dir=$OPTARG;; a) extra+=(--add-dir "$OPTARG");; w) mode=accept-edits;; *) exit 64;;
esac; done

prompt=$(cat)
[ -n "$prompt" ] || { echo "agy-run: empty prompt on stdin" >&2; exit 64; }
# Headless agy cannot get approval for shell commands, so say so up front and save it a wasted turn.
prompt+=$'\n\n(Shell commands are blocked in this run. Use your file read/write tools only. If you need something you cannot get, say so.)'
# agy takes the prompt as an argument; Windows caps a command line at 32767 chars.
[ ${#prompt} -le 30000 ] || { echo "agy-run: prompt is ${#prompt} chars, over 30000. Point agy at files instead of pasting them." >&2; exit 4; }

# Stop non-low jobs when the 5-hour quota window is under AGY_MIN_5H (default 20%).
q=$("$AGY" usage --json 2>/dev/null | "$PY" -I -c "import json,sys
d=json.load(sys.stdin)
b=[b for g in d['command']['data']['groups'] for b in g['buckets'] if b['window']=='5h'][0]
print(b['remaining_fraction'], b['reset_time'])" 2>/dev/null)
if [ -n "$q" ]; then
  set -- $q
  if [[ $model != *-low ]] && "$PY" -I -c "import sys; sys.exit(0 if float(sys.argv[1]) < float(sys.argv[2]) else 1)" "$1" "${AGY_MIN_5H:-0.2}"; then
    echo "agy-run: 5-hour window at $1 remaining, resets $2. Use a -low model, do it in Claude, or wait." >&2; exit 3
  fi
else
  echo "agy-run: could not read quota, running anyway" >&2
fi

err=$(mktemp); trap 'rm -f "$err"' EXIT
# 540s keeps agy under the 600s limit of a foreground Claude Code Bash call.
# ${extra[@]+...}: macOS bash 3.2 treats an empty array as unset under set -u.
out=$(cd "$dir" && "$AGY" -p "$prompt" --disable-slash-commands --model "$model" --mode "$mode" ${extra[@]+"${extra[@]}"} \
      --output-format json --print-timeout "${AGY_TIMEOUT:-540s}" 2>"$err")
rc=$?

# A run that was blocked still reports SUCCESS with an empty answer: treat that as a failure.
printf '%s' "$out" | "$PY" -I -c "import json,sys
raw=sys.stdin.read(); err=open(sys.argv[1],encoding='utf-8',errors='replace').read().strip()
try: d=json.loads(raw)
except Exception:
    print('agy-run: agy gave no JSON (exit %s).' % sys.argv[2]); print(err or raw[:2000]); sys.exit(1)
den=d.get('denied_actions') or []
if den or not (d.get('response') or '').strip():
    print('agy-run: blocked or empty answer. Denied: %s' % (', '.join('%s/%s'%(x.get('action'),x.get('display_name')) for x in den) or 'none listed'))
    if err: print(err)
    print('conversation %s' % d.get('conversation_id')); sys.exit(2)
if d.get('status')!='SUCCESS':
    print('agy-run: status %s' % d.get('status')); print(err or raw[:2000]); sys.exit(1)
u=d.get('usage',{})
print(d['response'].rstrip())
print('\n[agy: %s, %.0fs, %s tokens, conversation %s]' % (sys.argv[3], d.get('duration_seconds',0), u.get('total_tokens','?'), d.get('conversation_id')))
" "$err" "$rc" "$model"

#!/bin/bash
# Codex A1 screen from the Terminal (Run 4 since 2026-11-26; first written for Run 3, normal order: Codex screens the pairs Claude found invalid). Claude may start this runner; it never writes or edits a Codex output. No web access under this sandbox.
#   _work/run_codex_screen.sh       every SESSION of _work/codex_screen_sessions.csv, in order
#   _work/run_codex_screen.sh S4_001   one session
# For each SESSION: `codex exec` with the PROMPT part of A1_Screen_Prompt_codex_run4.md and that SESSION set, until 11_screen.py check prints OK for all its files.
# A session that ends with its files incomplete starts again (the prompt resumes by itself). After three failures in a row, or a usage-limit message, the script stops and says why.
# One session at a time. Run under caffeinate so the Mac does not sleep. A log per attempt in _work/codex_logs/.
set -u
RUN_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CODEX=/Applications/Codex.app/Contents/Resources/codex-cli/bin/codex; [ -x "$CODEX" ] || CODEX=/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex   # 2026-12-06: use whichever app holds the CLI (Codex.app on 12-04, ChatGPT.app again on 12-06); backups .bak_20261204_cli_path, .bak_20261206_cli_path
PY=/usr/local/bin/python3
LOGS="$RUN_DIR/_work/codex_logs/screen"
TABLE="$RUN_DIR/_work/codex_screen_sessions.csv"   # session,mode,file  (one row per file, in order; mode first or second)
PROMPT="$RUN_DIR/A1_Screen_Prompt_codex_run4.md"
mkdir -p "$LOGS"
[ -x "$CODEX" ] || { echo "Codex CLI not found: $CODEX"; exit 2; }
[ -f "$TABLE" ] || { echo "no session table: $TABLE"; exit 2; }
if [ -z "${CAFFEINATED:-}" ]; then CAFFEINATED=1 exec caffeinate -i "$0" "$@"; fi
cd "$RUN_DIR"

files_of() { awk -F, -v s="$1" '{sub(/\r$/, "")} NR>1 && $1==s {print $3}' "$TABLE"; }
mode_of() { awk -F, -v s="$1" '{sub(/\r$/, "")} NR>1 && $1==s {print $2; exit}' "$TABLE"; }
sessions() { awk -F, '{sub(/\r$/, "")} NR>1 {print $1}' "$TABLE" | awk '!seen[$0]++'; }

session_ok() {  # prints OK lines; returns 0 only when every file of the session passes
  local all=0 who=codex_full
  [ "$(mode_of "$1")" = "second" ] && who=codex
  for f in $(files_of "$1"); do
    $PY "$RUN_DIR/_work/11_screen.py" check "$who" "$f" >/dev/null 2>&1 || all=1
  done
  return $all
}

prompt_for() {  # the PROMPT part with this SESSION set
  $PY -I - "$PROMPT" "$1" <<'PYEOF'
import re, sys
s = open(sys.argv[1], encoding='utf-8').read().split('## PROMPT', 1)[1]
s, n = re.subn(r'\*\*SESSION = [^*]*\*\*[^\n]*', f'**SESSION = {sys.argv[2]}**', s, count=1)
assert n == 1, 'no SESSION line in the prompt'
print(s.strip())
PYEOF
}

run_one() {
  local s="$1" fails=0 n=0
  while ! session_ok "$s"; do
    n=$((n + 1))
    local log="$LOGS/${s}_$(date +%Y%m%d_%H%M%S).log"
    echo "[$(date '+%F %T')] session $s, attempt $n, log $log"
    prompt_for "$s" | "$CODEX" exec -m gpt-6.1-sol -c model_reasoning_effort="ultra" -s workspace-write -C "$RUN_DIR" --skip-git-repo-check - >"$log" 2>&1
    local rc=$?
    if grep -qiE 'usage limit|rate limit|limit reached|quota|too many requests' "$log"; then
      echo "STOP: usage-limit message in $log (session $s)"; tail -5 "$log"; exit 3
    fi
    if session_ok "$s"; then break; fi
    fails=$((fails + 1))
    echo "[$(date '+%F %T')] session $s: files still incomplete after attempt $n (codex exit code $rc); failures in a row: $fails"
    if [ "$fails" -ge 3 ]; then
      echo "STOP: three failures in a row on session $s; see $log"; tail -5 "$log"; exit 4
    fi
  done
  echo "[$(date '+%F %T')] session $s: every file passes the check"
}

if [ $# -ge 1 ]; then
  run_one "$1"
else
  for s in $(sessions); do run_one "$s"; done
  echo "all sessions done"
fi

#!/bin/bash
# smallest prove · stamp · loop · one cycle
set -euo pipefail
NOW=$(date -u +%Y-%m-%dT%H:%M:%SZ)
HERE="$(cd "$(dirname "$0")" && pwd)"
STAMP="$HERE/KIDS_DATESTAMP_HM1_NOW.txt"
PROVE_JSON=$(curl -sS -m 8 https://ring3.hitme.dev/prove.json)
PROVE_TS=$(printf '%s' "$PROVE_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin).get('ts',''))")
PROVE_STAT=$(printf '%s' "$PROVE_JSON" | python3 -c "import sys,json; d=json.load(sys.stdin); jobs=d.get('jobs') or []; print('GREEN' if jobs and all(j.get('status')=='GREEN' for j in jobs) else 'RED')")
test "$PROVE_STAT" = GREEN
HITME_DIR="$HOME/hitme"
PARA="$HITME_DIR/PARACHUTE.txt"
FORGE="$HITME_DIR/kids/KIDS_FORGE_RANDO_SESSION_PROVE_LOOP_NOW.txt"
para_state=SHELL
forge_state=SHELL
if test -f "$PARA"; then para_state=PROVED; fi
if test -f "$FORGE"; then forge_state=PROVED; fi
umask 022
cat > "$STAMP" <<EOF
KIDS_DATESTAMP_HM1_NOW
ts=$NOW
prove=ring3 $PROVE_STAT $PROVE_TS
loop=1
parachute=$para_state
forge=$forge_state
m2h=stamp on disk · Jane-box hitme files not on this pod
EOF
BYTES=$(wc -c < "$STAMP" | tr -d ' ')
echo "OK · $STAMP · ${BYTES}B $NOW"

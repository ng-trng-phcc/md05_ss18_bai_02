#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out="$PWD/docs/evidence"; mkdir -p "$out"
jar=target/logging-profile-demo.jar
[[ -f "$jar" ]] || { echo 'Run mvn clean package first' >&2; exit 1; }
read -r appport mgmtport < <(python3 - <<'PY'
import socket
s=[socket.socket(),socket.socket()]
for x in s:x.bind(('127.0.0.1',0))
print(*(x.getsockname()[1] for x in s))
for x in s:x.close()
PY
)
app="http://127.0.0.1:$appport"; mgmt="http://127.0.0.1:$mgmtport"
logdir=$(mktemp -d); pid=''
cleanup() { if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; fi; rm -rf "$logdir"; }
trap cleanup EXIT
start() {
 local profile=$1 dest=$2
 java -jar "$jar" --spring.profiles.active="$profile" --server.port="$appport" --management.server.port="$mgmtport" --demo.rotation.log-dir="$logdir" > "$dest" 2>&1 & pid=$!
 for i in {1..60}; do
  if curl -fsS "$mgmt/actuator/health" >/dev/null 2>&1; then
    actual=$(curl -fsS "$app/api/verification/instance" | python3 -c 'import sys,json;print(json.load(sys.stdin)["pid"])')
    [[ "$actual" == "$pid" ]] || { echo 'Unexpected process' >&2; exit 1; }; return
  fi
  kill -0 "$pid" || { echo 'Application stopped' >&2; exit 1; }; sleep 1
 done
 echo 'Startup timed out' >&2; exit 1
}
start prod,mdc-baseline "$out/baseline-console.log"
curl -fsS -D "$out/baseline-headers.txt" "$app/api/transactions/verify?case=success&probeId=baseline-probe" > "$out/baseline-response.json"
python3 - "$out/baseline-headers.txt" "$out/baseline-console.log" <<'PY'
import re,sys,uuid
h=open(sys.argv[1]).read(); text=open(sys.argv[2]).read(); match=re.search(r'(?im)^X-Request-ID:\s*(\S+)',h); assert match
id=match.group(1).strip(); uuid.UUID(id)
lines=[x for x in text.splitlines() if 'probeId=baseline-probe' in x]
assert len(lines)==4 and all(x.startswith('[] ') and id not in x for x in lines),lines
print('Baseline: generated response UUID absent from all four log prefixes')
PY
kill "$pid"; wait "$pid" || true; pid=''; rm -f "$logdir/app.log"
start prod "$out/runtime-console.log"
python3 scripts/verify-request-correlation.py "$app" "$out/runtime-console.log" "$logdir/app.log" "$out"
cp "$logdir/app.log" "$out/runtime-json.log"

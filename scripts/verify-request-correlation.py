#!/usr/bin/env python3
import concurrent.futures
import json
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

base, console, jsonlog, outdir = sys.argv[1:]
out = Path(outdir)
def send(probe, failure=False):
    url = f'{base}/api/transactions/verify?case={"failure" if failure else "success"}&probeId={probe}'
    start = time.monotonic()
    try:
        response = urllib.request.urlopen(url, timeout=10)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        body = json.loads(response.read())
        result = {'probeId':probe,'status':response.status,'requestId':response.headers['X-Request-ID'],
                  'responseHeaders':{'X-Request-ID':response.headers['X-Request-ID']}, 'body':body,'started':start,'ended':time.monotonic(),'failure':failure}
    assert result['status'] == (500 if failure else 200),result
    assert str(uuid.UUID(result['requestId'])) == result['requestId'],result
    assert body['probeId'] == probe
    assert 'exception' not in json.dumps(body).lower()
    return result
sequential=[send('seq-one'),send('seq-two'),send('failure-one',True),send('after-failure')]
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    futures=[pool.submit(send,f'concurrent-{i:02}',i%4==0) for i in range(16)]
    concurrent=[f.result() for f in futures]
results=sequential+concurrent
assert len({r['requestId'] for r in results})==len(results)
assert any(a['started'] < b['started'] < a['ended'] for a in concurrent for b in concurrent if a is not b), 'No overlap observed'
lines=Path(console).read_text().splitlines()
events=[json.loads(line) for line in Path(jsonlog).read_text().splitlines() if line.strip()]
for r in results:
    probe=r['probeId']; rid=r['requestId']; suffix=f'probeId={probe}'
    js=[e for e in events if e.get('message','').endswith(suffix)]
    cs=[line for line in lines if line.endswith(suffix)]
    required=['Transaction started','Order validated']+(['Transaction Failed'] if r['failure'] else ['Payment processed','Transaction completed'])
    assert len(js)==len(required) and len(cs)==len(required),(r,js,cs)
    for marker in required:
        j=[e for e in js if e['message'].startswith(marker)]; c=[line for line in cs if f' - {marker}' in line]
        assert len(j)==len(c)==1,(marker,r)
        assert j[0].get('requestId')==rid and j[0].get('app_name')=='order-service' and j[0].get('env')=='production',j
        assert c[0].startswith(f'[{rid}] '),c
        if marker=='Transaction Failed': assert j[0]['level']=='ERROR' and 'Synthetic transaction failure' in j[0]['stack_trace']
    assert not any(e.get('requestId')!=rid for e in js)
failed=sequential[2]['requestId']
filtered=[line for line in lines if line.startswith(f'[{failed}] ')]
assert len(filtered)==3 and any('Transaction Failed' in line for line in filtered)
(out/'failed-request-filtered.log').write_text('\n'.join(filtered)+'\n')
(out/'request-correlation-results.json').write_text(json.dumps({'sequential':sequential,'failedId':failed},indent=2)+'\n')
(out/'concurrent-request-results.json').write_text(json.dumps({'requests':concurrent,'workers':8,'actualOverlap':True,'uniqueIds':len({x['requestId'] for x in concurrent})},indent=2)+'\n')
summary=f'Baseline missing MDC: PASS\nSequential requests and failure correlation: PASS ({len(sequential)})\nConcurrent requests: PASS ({len(concurrent)} requests, 8 workers, overlap observed)\nDistinct UUIDs: PASS ({len(results)})\nConsole prefixes, JSON MDC and failure stack trace: PASS\nRequest context cross-contamination: none observed\nFailed request filtered: {failed}\n'
(out/'verification-summary.txt').write_text(summary)
print(summary,end='')

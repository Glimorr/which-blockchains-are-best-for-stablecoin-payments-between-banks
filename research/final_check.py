"""Check archived results and draft assets; not a live chain or publication audit."""
from pathlib import Path
import json, csv, struct
R=Path(__file__).resolve().parents[1]
def read(n):return json.loads((R/'data'/f'{n}.json').read_text())
rows=list(csv.DictReader((R/'data/verified-observations.csv').open()))
assert len(rows)==26
a=read('offline-audit')
assert a['offline_reconstructed']==26 and len(a['synthetic_negative_controls'])==9 and all(a['synthetic_negative_controls'].values())
c=read('corroboration')
assert sum(x['explorer_rpc_event_match'] for sample in c['rayls'] for x in sample)==8
assert sum(x.get('receipt_block_fee_match',False) for x in c['alternate'] if x['network']=='arc-mainnet')==2
assert len(read('alternate-retry'))==16 and all(x['match'] for x in read('alternate-retry'))
b=read('balance-reconciliation')
assert sum(x['result']=='reconstructed' and x['block_delta_matches'] and x['interface_matches'] for x in b)==4
assert sum(x['result']=='unavailable' for x in b)==6
e=read('ethereum-balance-reconciliation')
assert len(e)==16 and sum(x['payment_matches'] and x['sender_fee_matches'] for x in e)==9
x=read('block-delta-explanations')
assert len(x)==7 and all(y['token_match'] for y in x) and sum(y.get('native',{}).get('matches',False) for y in x)==3
s=read('simulation-controls')+read('simulation-controls-replication')
assert len(s)==4 and len({x['sender'] for x in s})==4
assert all(x['initial']==x['after_same_block']==x['after_latest']=='0x0' for x in s)
calls=[r for x in s for r in x['results']]
assert len(calls)==16 and all(not r['transport_error'] for r in calls)
assert sum(r['case']=='positive' and r['rpc_error'] is None and r['result'] is not None for r in calls)==8
assert sum(r['case']=='negative' and r['rpc_error'] is not None and r['result'] is None for r in calls)==8
for f in [f'figure-{i:02}.png' for i in range(1,5)]:
 p=R/'figures'/f
 with p.open('rb') as h: header=h.read(24)
 assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:24])==(1920,1080)
for f in ['README.md','CLAIMS_AND_EVIDENCE.md','RESEARCH_PROTOCOL.md','requirements.txt']:
 assert (R/f).is_file()
print('PASS: archived counts, corroboration coverage, 4 native balance cases, 7 same-block explanations, 16 simulations, 9 mutation controls and 4 research figure dimensions.')
print('Not tested: final rendered media, public links, source availability, indexing, AI citations or official evaluator score.')

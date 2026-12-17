"""Reconstruct supplementary historical and local observations from saved raw evidence. No network calls."""
from pathlib import Path
import json,csv
from decimal import Decimal
R=Path(__file__).resolve().parents[1];D=R/'final-checks'
def load(n):return json.loads((D/n).read_text())
def response(c):return c.get('response',{}).get('result')
def req(c):return c['request']
base=list(csv.DictReader((R/'data/verified-observations.csv').open())); ids={(r['network'],r['tx_hash']) for r in base}
live=load('fresh-live-verification.json');assert len(live)==26 and all(x['match'] for x in live)
# Check archived block hashes against the freshly retrieved blocks, independent of the live-check flags.
from audit import records
rows,source=records()
by_id={(r['network'],r['tx_hash']):r for r in rows}
for x in live:
 saved=by_id[(x['network'],x['hash'])]
 block=next(response(c) for c in x['calls'] if req(c)['method']=='eth_getBlockByNumber' and req(c)['params'][0]!='finalized')
 assert block['hash']==saved['block_hash']
extra=[]
T='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
A='0x0000000000000000000000000000000000000400'
for net in ['rayls-mainnet','rayls-testnet']:
 d=load(net+'-diverse-sample.json')
 for x in d['rows']:
  h=x['hash']; tx=next(response(c) for c in d['calls'] if req(c)['method']=='eth_getTransactionByHash' and req(c)['params']==[h] and response(c))
  rec=next(response(c) for c in d['calls'] if req(c)['method']=='eth_getTransactionReceipt' and req(c)['params']==[h] and response(c))
  a,b=x['pair'];amount=int(x['amount_raw'])
  assert tx['from'].lower()==a and tx['to'].lower()==b and tx['input']=='0x' and int(tx['value'],16)==amount
  assert rec['status']=='0x1' and rec['blockHash']==x['block_hash'] and int(rec['blockNumber'],16)==x['block']
  assert int(rec['gasUsed'],16)*int(rec['effectiveGasPrice'],16)==int(x['fee_raw'])
  assert any(l['address'].lower()==A and l['topics'][0]==T and l['topics'][1][-40:].lower()==a[2:] and l['topics'][2][-40:].lower()==b[2:] and int(l['data'],16)==amount for l in rec['logs'])
  assert any(z['transaction_hash']==h and z['block_hash']==x['block_hash'] and int(z['total']['value'])==amount for page in d['pages'] for z in page['data'].get('items',[]))
  if (net,h) not in ids:extra.append(x);ids.add((net,h))
assert len(extra)==3
s=load('solana-sample.json'); M=s['mint']; sol=[]
for x in s['rows']:
 h=x['signature'];sources=[response(c) for c in s['calls'] if req(c)['method']=='getTransaction' and req(c)['params'][0]==h and response(c)]
 assert len(sources)>=2
 def reconstruct(t):
  assert t['meta']['err'] is None and t['transaction']['signatures'][0]==h and t['slot']==x['slot']
  msg=t['transaction']['message'];keys=[a['pubkey'] for a in msg['accountKeys']];m=t['meta']
  outer=msg['instructions'];inner=[i for group in m.get('innerInstructions',[]) for i in group['instructions']]
  transfers=[i['parsed']['info'] for i in outer+inner if i.get('program')=='spl-token' and i.get('parsed',{}).get('type')=='transferChecked' and i['parsed']['info'].get('mint')==M]
  delta={}
  for k in [x['source'],x['destination']]:
   pre=next(int(v['uiTokenAmount']['amount']) for v in m['preTokenBalances'] if keys[v['accountIndex']]==k and v['mint']==M)
   post=next(int(v['uiTokenAmount']['amount']) for v in m['postTokenBalances'] if keys[v['accountIndex']]==k and v['mint']==M)
   delta[k]=post-pre
   calculated=sum(int(v['tokenAmount']['amount'])*(int(v['destination']==k)-int(v['source']==k)) for v in transfers)
   assert delta[k]==calculated
  assert int(m['fee'])==x['fee_lamports']==m['preBalances'][0]-m['postBalances'][0]
  return {'delta':delta,'fee':int(m['fee']),'outer_and_inner_usdc_transfers':transfers}
 a=reconstruct(sources[0]);b=reconstruct(sources[1]);assert a==b
 sol.append({'signature':h,'slot':x['slot'],'outer_instruction_amount':x['amount_raw'],'raw_deltas':a['delta'],'fee_lamports':a['fee'],'transfer_count':len(a['outer_and_inner_usdc_transfers']),'all_instructions_reconciled':True})
 ids.add(('solana-mainnet',h))
assert len(sol)==4 and len(ids)==33
local=load('local-axyl-controls.json');explain=load('local-fee-explanation.json')
assert len(local['payments'])==len(explain['rows'])==4 and all(x['net_equation_match'] for x in explain['rows'])
assert len(local['negative'])==4 and all('error' in x['result'] for x in local['negative'])
for x,y in zip(local['payments'],explain['rows']):
 assert x['hash']==y['hash'] and x['receipt']['status']=='0x1' and x['fee']==y['fee']
 assert x['pre']['sender']['native']==x['pre']['sender']['token'] and x['post']['receiver']['native']==x['post']['receiver']['token']
 assert int(y['sender_debit'])==int(x['amount'])+(0 if y['beneficiary_is_sender'] else int(y['fee']))
 assert int(y['recipient_credit'])==int(x['amount'])
summary={'unique_historical_transfers':len(ids),'base_fresh_rpc_block_hash_matches':len(live),'new_rayls_historical':len(extra),'solana_two_source_reconstructed':len(sol),'solana_instruction_deltas':sol,'local_mined_reconciled':4,'local_read_only_negative_controls':4,'scope':'historical public observations, separate local developer chain, no newly mined public testnet payment'}
(D/'supplemental-audit.json').write_text(json.dumps(summary,indent=2))
print('PASS: 33 unique historical public observations; 26 base fresh block identity checks; 3 new Rayls records; 4 Solana full-instruction reconstructions; 4 local mined receipts; 4 local negative calls.')
print('No independent consensus, legal settlement, or researcher-mined public testnet claim.')

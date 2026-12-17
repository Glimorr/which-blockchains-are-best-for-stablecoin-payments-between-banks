import json,pathlib,concurrent.futures
from corroborate import rpc
R=pathlib.Path(__file__).resolve().parents[1];D=R/'data'
rows={r['tx_hash']:r for s in json.loads((D/'observations.json').read_text()) for r in s['rows'] if r['network'].startswith('ethereum')}
snapshots=json.loads((D/'ethereum-balance-reconciliation.json').read_text())
logs={}
for n in ['ethereum-mainnet','ethereum-sepolia']:
 d=json.loads((D/'raw'/f'{n}-sample.json').read_text())
 logs[n]=next(c['response']['result'] for c in d['calls'] if c['request']['method']=='eth_getLogs')
def explain(x):
 r=rows[x['hash']];n=x['network'];u={'ethereum-mainnet':'https://eth.drpc.org','ethereum-sepolia':'https://sepolia.drpc.org'}[n];calls=[]
 def get(m,p):
  a,b=rpc(u,m,p);calls.append(a);return b
 events=[l for l in logs[n] if int(l['blockNumber'],16)==r['block']]
 delta={};counts={}
 for side in ['sender','recipient']:
  address=r[side].lower(); net=0; hashes=set()
  for l in events:
   if len(l['topics'])!=3:continue
   a,b=['0x'+t[-40:].lower() for t in l['topics'][1:]]
   if address in (a,b):
    v=int(l['data'],16);net+=v*(int(b==address)-int(a==address));hashes.add(l['transactionHash'])
  delta[side]=net;counts[side]=len(hashes)
 actual={s:x['state']['after'][s]['usdc']-x['state']['before'][s]['usdc'] for s in ['sender','recipient']}
 out={'network':n,'hash':x['hash'],'token_delta':actual,'all_block_transfer_log_delta':delta,'token_match':delta==actual,'distinct_touching_tx_per_side':counts,'calls':calls}
 if not x['sender_fee_matches']:
  b=get('eth_getBlockByNumber',[hex(r['block']),True])
  if b:
   sent=[t for t in b['transactions'] if t['from'].lower()==r['sender'].lower()]
   fees=[];value=0
   for t in sent:
    rec=get('eth_getTransactionReceipt',[t['hash']])
    if not rec:continue
    fees.append(int(rec['gasUsed'],16)*int(rec['effectiveGasPrice'],16))
    if rec['status']=='0x1':value+=int(t['value'],16)
   actualfee=x['state']['before']['sender']['eth']-x['state']['after']['sender']['eth']
   out['native']={'sent_count':len(sent),'receipts':len(fees),'sum_outgoing_fees_plus_value':sum(fees)+value,'observed_sender_debit':actualfee,'matches':len(fees)==len(sent) and actualfee==sum(fees)+value}
 return out
failed=[x for x in snapshots if not (x.get('payment_matches') and x.get('sender_fee_matches')) and x['status']=='observed']
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:out=list(e.map(explain,failed))
(D/'block-delta-explanations.json').write_text(json.dumps(out,indent=2));print(json.dumps([{k:v for k,v in x.items() if k!='calls'} for x in out],indent=2))

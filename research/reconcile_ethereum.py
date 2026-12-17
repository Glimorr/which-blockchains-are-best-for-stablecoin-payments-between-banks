import json,pathlib,concurrent.futures
from corroborate import rpc
R=pathlib.Path(__file__).resolve().parents[1];D=R/'data'
rows=[r for x in json.loads((D/'observations.json').read_text()) if x['network'].startswith('ethereum') for r in x['rows']]
def run(row):
 url={'ethereum-mainnet':'https://eth.drpc.org','ethereum-sepolia':'https://sepolia.drpc.org'}[row['network']];calls=[]
 def get(m,p):
  c,r=rpc(url,m,p);calls.append(c);return r
 def balance(a,b):
  native=get('eth_getBalance',[a,b]);token=get('eth_call',[{'to':row['asset'],'data':'0x70a08231'+a[2:].zfill(64)},b])
  return {'eth':int(native,16) if native else None,'usdc':int(token,16) if token and token!='0x' else None}
 state={label:{k:balance(row[k],hex(row['block']+shift)) for k in ['sender','recipient']} for label,shift in [('before',-1),('after',0)]}
 r={'network':row['network'],'hash':row['tx_hash'],'state':state,'calls':calls}
 if any(v is None for s in state.values() for a in s.values() for v in a.values()):r['status']='unavailable';return r
 a=state['before'];b=state['after'];amount=int(row['amount_raw']);fee=int(row['fee_raw'])
 r['status']='observed';r['payment_matches']=a['sender']['usdc']-b['sender']['usdc']==amount and b['recipient']['usdc']-a['recipient']['usdc']==amount
 r['sender_fee_matches']=a['sender']['eth']-b['sender']['eth']==fee
 return r
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:out=list(ex.map(run,rows))
(D/'ethereum-balance-reconciliation.json').write_text(json.dumps(out,indent=2))
for n in sorted({r['network'] for r in out}):
 rr=[r for r in out if r['network']==n];print(n,'state available',sum(r['status']=='observed' for r in rr),'/',len(rr),'both payment and fee match',sum(r.get('payment_matches',False) and r.get('sender_fee_matches',False) for r in rr))

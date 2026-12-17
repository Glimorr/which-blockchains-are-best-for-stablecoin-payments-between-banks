import json, pathlib, concurrent.futures
from corroborate import rpc
R=pathlib.Path(__file__).resolve().parents[1]; D=R/'data'; RAW=D/'raw'
NETS={'rayls-testnet':('https://testnet-rpc.rayls.com/','0x0000000000000000000000000000000000000400',18),'arc-mainnet':('https://rpc.mainnet.arc.io','0x3600000000000000000000000000000000000000',6)}
def reconcile(row):
 url,token,dec=NETS[row['network']]; calls=[]
 def get(method,args):
  rec,result=rpc(url,method,args); calls.append(rec);return result
 tx=get('eth_getTransactionByHash',[row['tx_hash']]); receipt=get('eth_getTransactionReceipt',[row['tx_hash']])
 if not tx or not receipt:return {'row':row,'calls':calls,'result':'unavailable'}
 def read(a,h):
  b=get('eth_getBalance',[a,hex(h)]); t=get('eth_call',[{'to':token,'data':'0x70a08231'+a[2:].lower().zfill(64)},hex(h)])
  return {'native':int(b,16) if b is not None else None,'token':int(t,16) if t and t!='0x' else None}
 state={k:{side:read(tx[side],row['block']+shift) for side in ['from','to']} for k,shift in [('before',-1),('after',0)]}
 result={'row':row,'state':state,'calls':calls}
 if any(v is None for s in state.values() for a in s.values() for v in a.values()):result['result']='unavailable';return result
 scale=10**(18-dec); amount=int(row['amount_raw'])*10**(18-row['decimals']);fee=int(row['fee_raw'])
 delta_s=state['before']['from']['native']-state['after']['from']['native'];delta_r=state['after']['to']['native']-state['before']['to']['native']
 result.update({'result':'reconstructed','amount18':str(amount),'fee18':str(fee),'sender_delta18':str(delta_s),'recipient_delta18':str(delta_r),'block_delta_matches':delta_s==amount+fee and delta_r==amount,'interface_matches':all(a['native']//scale==a['token'] for s in state.values() for a in s.values()),'remainders18':[str(a['native']%scale) for s in state.values() for a in s.values()]})
 return result
def alternative(row):
 url={'ethereum-mainnet':'https://eth.drpc.org','ethereum-sepolia':'https://sepolia.drpc.org'}[row['network']]
 x,r=rpc(url,'eth_getTransactionReceipt',[row['tx_hash']]); y,b=rpc(url,'eth_getBlockByNumber',[hex(row['block']),False])
 ok=bool(r and b and r.get('status')=='0x1' and r.get('blockHash')==row['block_hash']==b.get('hash') and int(r['gasUsed'],16)*int(r['effectiveGasPrice'],16)==int(row['fee_raw']))
 return {'network':row['network'],'hash':row['tx_hash'],'available':bool(r and b),'match':ok,'calls':[x,y]}
if __name__=='__main__':
 obs=json.loads((D/'observations.json').read_text()); cross=json.loads((D/'corroboration.json').read_text())
 rows=[r for x in obs for r in x['rows']]
 selected=[r for r in rows if r['network']=='arc-mainnet']+cross['rayls'][1]
 with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
  futures=[ex.submit(reconcile,r) for r in selected]
  alt=[ex.submit(alternative,r) for r in rows if r['network'].startswith('ethereum')]
  out=[f.result() for f in futures]; extra=[f.result() for f in alt]
 (D/'balance-reconciliation.json').write_text(json.dumps(out,indent=2));(D/'alternate-retry.json').write_text(json.dumps(extra,indent=2))
 for r in out:print(r['row']['network'],r['row']['tx_hash'],r.get('result'),r.get('block_delta_matches'),r.get('interface_matches'),r.get('remainders18'))
 for n in sorted(set(r['network'] for r in extra)):print(n,'alternative match',sum(r['match'] for r in extra if r['network']==n),'/',sum(r['network']==n for r in extra))

import json, datetime, pathlib, concurrent.futures, requests
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'data'/'raw'
OUT.mkdir(parents=True, exist_ok=True)
NETWORKS=[
('rayls-mainnet','https://mainnet-rpc.rayls.com/',72957,'0x0000000000000000000000000000000000000400'),
('rayls-testnet','https://testnet-rpc.rayls.com/',7295799,'0x0000000000000000000000000000000000000400'),
('ethereum-mainnet','https://ethereum-rpc.publicnode.com',1,'0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48'),
('ethereum-sepolia','https://ethereum-sepolia-rpc.publicnode.com',11155111,'0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238'),
('arc-mainnet','https://rpc.mainnet.arc.io',5042,'0x3600000000000000000000000000000000000000'),
('arc-testnet','https://rpc.testnet.arc.network',5042002,'0x3600000000000000000000000000000000000000')]
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def run(config):
 name,url,expected,asset=config
 calls=[]
 def rpc(method,params):
  payload={'jsonrpc':'2.0','id':len(calls)+1,'method':method,'params':params}
  rec={'at':utc(),'request':payload}
  try:
   res=requests.post(url,json=payload,timeout=8)
   rec['http']=res.status_code
   rec['response']=res.json()
  except Exception as e: rec['error']=str(e)
  calls.append(rec)
  return rec.get('response',{}).get('result')
 chain=rpc('eth_chainId',[])
 summary={'network':name,'rpc':url,'expected_chain_id':expected,'observed_chain_id':int(chain,16) if chain else None}
 if summary['observed_chain_id']==expected:
  for tag in ['latest','finalized']:
   b=rpc('eth_getBlockByNumber',[tag,False])
   summary[tag]={k:b.get(k) for k in ('number','hash','timestamp')} if b else None
  d=rpc('eth_call',[{'to':asset,'data':'0x313ce567'},'latest'])
  summary['token_decimals']=int(d,16) if d and d!='0x' else None
  summary['asset']=asset
 (OUT/(name+'-preflight.json')).write_text(json.dumps({'summary':summary,'calls':calls},indent=2))
 return summary
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  rows=list(pool.map(run,NETWORKS))
 (ROOT/'data'/'preflight-summary.json').write_text(json.dumps(rows,indent=2))
 print(json.dumps(rows,indent=2))

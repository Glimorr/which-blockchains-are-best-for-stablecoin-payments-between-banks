"""Read-only testnet eth_call controls with explicit hypothetical account balance override."""
import json,pathlib,secrets,concurrent.futures
from corroborate import rpc
R=pathlib.Path(__file__).resolve().parents[1];D=R/'data'
NETS=[('rayls-testnet','https://testnet-rpc.rayls.com/',7295799,'0x0000000000000000000000000000000000000400',18),('arc-testnet','https://rpc.testnet.arc.io',5042002,'0x3600000000000000000000000000000000000000',6)]
def run(config):
 n,u,c,asset,dec=config;calls=[]
 def call(m,p):
  a,b=rpc(u,m,p);calls.append(a);return a,b
 a,chain=call('eth_chainId',[])
 if chain is None or int(chain,16)!=c:return {'network':n,'status':'chain check failed','calls':calls}
 a,block=call('eth_getBlockByNumber',['finalized',False]);tag=block['number'] if block else 'latest'
 sender='0x'+secrets.token_hex(20);recipient='0x'+secrets.token_hex(20)
 a,existing=call('eth_getBalance',[sender,tag])
 if existing is None or int(existing,16)!=0:return {'network':n,'status':'unfunded address precondition failed','calls':calls}
 results=[]
 for mode in ('native','erc20'):
  for case,amt in [('positive',2),('negative',21)]:
   payload={'from':sender,'to':recipient if mode=='native' else asset,'gas':'0x30d40','value':hex(amt*10**18) if mode=='native' else '0x0','data':'0x' if mode=='native' else '0xa9059cbb'+recipient[2:].zfill(64)+hex(amt*10**dec)[2:].zfill(64)}
   overrides={sender:{'balance':hex(20*10**18)}}
   record,res=call('eth_call',[payload,tag,overrides])
   results.append({'mode':mode,'case':case,'amount':amt,'result':res,'rpc_error':record.get('response',{}).get('error'),'transport_error':record.get('error')})
 # No state change: read same sender at same block, then latest.
 a,after=call('eth_getBalance',[sender,tag]);a,latest=call('eth_getBalance',[sender,'latest'])
 return {'network':n,'block':tag,'sender':sender,'initial':existing,'after_same_block':after,'after_latest':latest,'results':results,'calls':calls}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:out=list(ex.map(run,NETS))
(D/'simulation-controls-replication.json').write_text(json.dumps(out,indent=2));print(json.dumps([{k:v for k,v in x.items() if k!='calls'} for x in out],indent=2))

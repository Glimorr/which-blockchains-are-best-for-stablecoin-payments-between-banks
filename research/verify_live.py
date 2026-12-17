"""Fresh, read-only RPC verification of the saved transfer list; never sends transactions."""
import csv,json,pathlib,datetime,concurrent.futures
from decimal import Decimal
from corroborate import rpc
R=pathlib.Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((R/'data/verified-observations.csv').open()))
NETWORKS={
'ethereum-mainnet':('https://eth.drpc.org',1,'0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48',6),
'ethereum-sepolia':('https://sepolia.drpc.org',11155111,'0x1c7d4b196cb0c7b01d743fbc6116a902379c7238',6),
'arc-mainnet':('https://arc-rpc.publicnode.com',5042,'0xfffffffffffffffffffffffffffffffffffffffe',18),
'rayls-testnet':('https://testnet-rpc.rayls.com/',7295799,'0x0000000000000000000000000000000000000400',18)}
TOPIC='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
def run(row):
 n=row['network'];url,chain,asset,dec=NETWORKS[n];calls=[]
 def get(m,p):
  rec,result=rpc(url,m,p);calls.append(rec);return result
 cid=get('eth_chainId',[]);t=get('eth_getTransactionByHash',[row['tx_hash']]);r=get('eth_getTransactionReceipt',[row['tx_hash']]);b=get('eth_getBlockByNumber',[hex(int(row['block'])),False]);f=get('eth_getBlockByNumber',['finalized',False])
 result={'network':n,'hash':row['tx_hash'],'calls':calls,'match':False,'status':'unavailable'}
 if not all([cid,t,r,b,f]):return result
 amount=int(Decimal(row['amount'])*10**dec);fee=int(Decimal(row['fee'])*10**18)
 if n.startswith('ethereum'):
  inp=t['input']; dest='0x'+inp[34:74].lower(); direct=t['to'].lower()==asset and inp.startswith('0xa9059cbb') and len(inp)==138 and int(inp[74:],16)==amount
 else:dest=t['to'].lower();direct=t['input']=='0x' and int(t['value'],16)==amount
 logs=[l for l in r['logs'] if l['address'].lower()==asset and len(l['topics'])==3 and l['topics'][0]==TOPIC and '0x'+l['topics'][1][-40:].lower()==t['from'].lower() and '0x'+l['topics'][2][-40:].lower()==dest and int(l['data'],16)==amount]
 result['match']=int(cid,16)==chain and t['hash']==r['transactionHash']==row['tx_hash'] and t['blockHash']==r['blockHash']==b['hash'] and int(r['blockNumber'],16)==int(row['block']) and r['status']=='0x1' and int(r['gasUsed'],16)*int(r['effectiveGasPrice'],16)==fee and direct and len(logs)==1 and int(f['number'],16)>=int(row['block'])
 result['status']='match' if result['match'] else 'mismatch';return result
if __name__=='__main__':
 print('Fresh public RPC checks | read only | UTC',datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
  out=list(pool.map(run,rows))
 for n in NETWORKS:
  subset=[x for x in out if x['network']==n]
  print(n, sum(x['match'] for x in subset),'/',len(subset),'receipt + event + fee + block + finalized height match',flush=True)
 target=R/'final-checks'/'fresh-live-verification.json';target.parent.mkdir(exist_ok=True);target.write_text(json.dumps(out,indent=2))
 print('TOTAL:',sum(x['match'] for x in out),'/',len(out),flush=True)
 print('Endpoint-reported finality; not independent consensus or legal finality.',flush=True)
 raise SystemExit(0 if all(x['match'] for x in out) else 1)

"""Supplemental exploratory sample. First up to 8 successful direct USDr transfers with distinct ordered account pairs per network, from at most 8 public explorer pages. No claim of representativeness."""
import requests, pathlib, json, datetime, concurrent.futures
from corroborate import rpc
R=pathlib.Path(__file__).resolve().parents[1]; O=R/'final-checks'
A='0x0000000000000000000000000000000000000400'; TOPIC='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
def run(network,base,rpcurl):
 pages=[];calls=[];rows=[];pairs=set();params={};errors=[];seen=set()
 def get(m,p):
  rec,result=rpc(rpcurl,m,p);calls.append(rec);return result
 for page in range(8):
  u=base+'/api/v2/tokens/'+A+'/transfers'
  try:
   resp=requests.get(u,params=params,timeout=12);d=resp.json();pages.append({'url':resp.url,'http':resp.status_code,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'data':d})
  except Exception as e: errors.append(str(e));break
  for item in d.get('items',[]):
   if len(rows)>=8:break
   h=item.get('transaction_hash'); sender=item['from']['hash'].lower(); dest=item['to']['hash'].lower(); pair=(sender,dest)
   if not h or h in seen or pair in pairs or sender==dest or item.get('method') not in (None,'transfer'):continue
   amount=int(item['total']['value'])
   if not amount or sender=='0x'+'0'*40 or dest=='0x'+'0'*40:continue
   seen.add(h)
   tx=get('eth_getTransactionByHash',[h]);rec=get('eth_getTransactionReceipt',[h])
   if not tx or not rec:continue
   inp=tx.get('input','').lower();to=(tx.get('to') or '').lower()
   native=inp=='0x' and to==dest and int(tx['value'],16)==amount
   token=inp.startswith('0xa9059cbb') and len(inp)==138 and to==A and '0x'+inp[34:74]==dest and int(inp[74:],16)==amount
   matches=[l for l in rec.get('logs',[]) if l['address'].lower()==A and len(l['topics'])==3 and l['topics'][0]==TOPIC and '0x'+l['topics'][1][-40:].lower()==sender and '0x'+l['topics'][2][-40:].lower()==dest and int(l['data'],16)==amount and int(l['logIndex'],16)==item['log_index']]
   if not(native or token) or tx['from'].lower()!=sender or rec['status']!='0x1' or rec['blockHash'].lower()!=item['block_hash'].lower() or not matches:continue
   pairs.add(pair)
   rows.append({'network':network,'hash':h,'pair':pair,'amount_raw':str(amount),'mode':'native' if native else 'erc20','fee_raw':str(int(rec['gasUsed'],16)*int(rec['effectiveGasPrice'],16)),'block':item['block_number'],'block_hash':item['block_hash']})
  if len(rows)>=8:break
  params=d.get('next_page_params')
  if not params:break
 result={'network':network,'rows':rows,'pages':pages,'calls':calls,'errors':errors};(O/(network+'-diverse-sample.json')).write_text(json.dumps(result,indent=2))
 return {'network':network,'distinct_pairs':len(rows),'distinct_amounts':len({r['amount_raw'] for r in rows}),'pages':len(pages),'rows':rows}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
  f=ex.submit(run,'rayls-mainnet','https://explorer.rayls.com','https://mainnet-rpc.rayls.com/')
  g=ex.submit(run,'rayls-testnet','https://testnet-explorer.rayls.com','https://testnet-rpc.rayls.com/')
  for x in [f.result(),g.result()]:print(json.dumps(x,indent=2),flush=True)

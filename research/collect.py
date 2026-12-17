import json, datetime, pathlib, requests, concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'data'/'raw'
TOPIC='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
ZERO='0x'+'0'*40
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def run(s):
 name,url,asset=s['network'],s['rpc'],s['asset'].lower()
 calls=[]; rows=[]; skipped={}
 def rpc(method,params):
  payload={'jsonrpc':'2.0','id':len(calls)+1,'method':method,'params':params}
  rec={'at':utc(),'request':payload}
  try:
   res=requests.post(url,json=payload,timeout=10)
   rec['http']=res.status_code; rec['response']=res.json()
  except Exception as e: rec['error']=str(e)
  calls.append(rec); return rec.get('response',{}).get('result')
 def skip(reason): skipped[reason]=skipped.get(reason,0)+1
 end=int(s['finalized']['number'],16); start=max(0,end-63)
 logs=rpc('eth_getLogs',[{'address':asset,'fromBlock':hex(start),'toBlock':hex(end),'topics':[TOPIC]}])
 if logs is not None:
  for log in sorted(logs,key=lambda x:tuple(int(x[k],16) for k in ('blockNumber','transactionIndex','logIndex'))):
   if len(rows)>=8: break
   if len(log['topics'])!=3 or log.get('removed'): skip('malformed or removed');continue
   sender='0x'+log['topics'][1][-40:].lower(); recipient='0x'+log['topics'][2][-40:].lower()
   amount=int(log['data'],16)
   if ZERO in (sender,recipient) or sender==recipient or amount==0: skip('mint burn self or zero');continue
   tx=rpc('eth_getTransactionByHash',[log['transactionHash']])
   if not tx: skip('tx unavailable');continue
   inp=tx.get('input','').lower()
   native=inp=='0x' and tx.get('to','').lower()==recipient and int(tx.get('value','0x0'),16)>0 and name.startswith(('rayls','arc'))
   token=tx.get('to','').lower()==asset and len(inp)==138 and inp.startswith('0xa9059cbb') and '0x'+inp[34:74]==recipient and int(inp[74:],16)==amount
   if not (native or token) or tx['from'].lower()!=sender: skip('not matching direct transfer');continue
   if native and int(tx['value'],16)!=amount*10**(18-s['token_decimals']):skip('native scaling mismatch');continue
   receipt=rpc('eth_getTransactionReceipt',[tx['hash']])
   if not receipt or receipt.get('status')!='0x1' or receipt.get('blockHash')!=log['blockHash'] or not any(x['logIndex']==log['logIndex'] and x['address'].lower()==asset and x['topics']==log['topics'] and x['data']==log['data'] for x in receipt.get('logs',[])):skip('receipt inconsistent/unavailable');continue
   fee=int(receipt['gasUsed'],16)*int(receipt['effectiveGasPrice'],16)
   rows.append({'network':name,'chain_id':s['observed_chain_id'],'tx_hash':tx['hash'],'block':int(log['blockNumber'],16),'block_hash':log['blockHash'],'log_index':int(log['logIndex'],16),'type':'native' if native else 'erc20','amount_raw':str(amount),'decimals':s['token_decimals'],'fee_raw':str(fee),'gas_decimals':18,'gas_used':int(receipt['gasUsed'],16),'effective_gas_price':str(int(receipt['effectiveGasPrice'],16)),'asset':asset,'gas_asset':'USDr' if name.startswith('rayls') else 'USDC' if name.startswith('arc') else 'ETH','sender':sender,'recipient':recipient})
 # native fallback only for stable-gas chains, separate evidence class; first direct value transfers from same fixed range, not asserted as logs
 if not rows and name.startswith(('rayls','arc')):
  for height in range(start,end+1):
   b=rpc('eth_getBlockByNumber',[hex(height),True])
   if not b:continue
   for tx in b['transactions']:
    if len(rows)>=8:break
    if not tx.get('to') or tx['from'].lower()==tx['to'].lower() or tx.get('input')!='0x' or int(tx['value'],16)==0:continue
    receipt=rpc('eth_getTransactionReceipt',[tx['hash']])
    if not receipt or receipt.get('status')!='0x1' or receipt.get('blockHash')!=b['hash']:continue
    fee=int(receipt['gasUsed'],16)*int(receipt['effectiveGasPrice'],16)
    rows.append({'network':name,'chain_id':s['observed_chain_id'],'tx_hash':tx['hash'],'block':height,'block_hash':b['hash'],'type':'native-value','amount_raw':str(int(tx['value'],16)),'decimals':18,'fee_raw':str(fee),'gas_decimals':18,'gas_used':int(receipt['gasUsed'],16),'effective_gas_price':str(int(receipt['effectiveGasPrice'],16)),'asset':'native','gas_asset':'USDr' if name.startswith('rayls') else 'USDC','sender':tx['from'],'recipient':tx['to']})
   if len(rows)>=8:break
 result={'network':name,'start':start,'end':end,'logs_returned':len(logs) if logs is not None else None,'skipped_before_cap':skipped,'rows':rows}
 (OUT/(name+'-sample.json')).write_text(json.dumps({'result':result,'calls':calls},indent=2))
 return result
if __name__=='__main__':
 inputs=[x for x in json.loads((ROOT/'data/preflight-summary.json').read_text()) if x.get('finalized') and x.get('token_decimals') is not None]
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool: results=list(pool.map(run,inputs))
 (ROOT/'data/observations.json').write_text(json.dumps(results,indent=2))
 print(json.dumps([{k:v for k,v in r.items() if k!='rows'}|{'count':len(r['rows']),'example':r['rows'][0] if r['rows'] else None} for r in results],indent=2))

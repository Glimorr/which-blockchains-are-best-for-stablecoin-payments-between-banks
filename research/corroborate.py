import pathlib,json,requests,concurrent.futures,datetime
R=pathlib.Path(__file__).resolve().parents[1]; D=R/'data'; RAW=D/'raw'
TOPIC='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
ASSET='0x0000000000000000000000000000000000000400'
def rpc(url,method,args):
 p={'jsonrpc':'2.0','id':1,'method':method,'params':args}
 item={'url':url,'request':p,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  response=requests.post(url,json=p,timeout=8); item['http']=response.status_code; item['response']=response.json()
 except Exception as e: item['error']=str(e)
 return item,item.get('response',{}).get('result')
def rayls(idx,name,url):
 data=json.loads((RAW/f'explorer-{idx}.json').read_text())['response']['items']
 results=[]; attempts=[]
 for item in data:
  if len(results)==8: break
  if item.get('method') not in (None,'transfer'): continue
  txhash=item['transaction_hash']
  txrecord,tx=rpc(url,'eth_getTransactionByHash',[txhash]); receipt_record,receipt=rpc(url,'eth_getTransactionReceipt',[txhash])
  attempts.extend([txrecord,receipt_record])
  if not tx or not receipt: continue
  sender=item['from']['hash'].lower(); to=item['to']['hash'].lower()
  amount=int(item['total']['value']); inp=tx.get('input','').lower()
  direct_native=inp=='0x' and (tx.get('to') or '').lower()==to and int(tx['value'],16)==amount
  direct_token=inp.startswith('0xa9059cbb') and len(inp)==138 and (tx.get('to') or '').lower()==ASSET and '0x'+inp[34:74]==to and int(inp[74:],16)==amount
  if not (direct_native or direct_token) or tx['from'].lower()!=sender or sender==to or amount==0:continue
  matches=[l for l in receipt.get('logs',[]) if l['address'].lower()==ASSET and len(l['topics'])==3 and l['topics'][0]==TOPIC and '0x'+l['topics'][1][-40:].lower()==sender and '0x'+l['topics'][2][-40:].lower()==to and int(l['data'],16)==amount and int(l['logIndex'],16)==item['log_index']]
  if receipt['status']!='0x1' or receipt['blockHash'].lower()!=item['block_hash'].lower() or not matches:continue
  fee=int(receipt['gasUsed'],16)*int(receipt['effectiveGasPrice'],16)
  results.append({'network':name,'tx_hash':txhash,'block':item['block_number'],'block_hash':item['block_hash'],'type':'native' if direct_native else 'erc20','amount_raw':str(amount),'decimals':18,'fee_raw':str(fee),'gas_decimals':18,'gas_asset':'USDr','explorer_rpc_event_match':True})
 result={'network':name,'explorer_page':idx,'count':len(results),'rows':results,'calls':attempts}
 (RAW/f'{name}-explorer-crosscheck.json').write_text(json.dumps(result,indent=2))
 return result
def alternate(row):
 net=row['network']; url={'ethereum-mainnet':'https://eth.llamarpc.com','ethereum-sepolia':'https://rpc.sepolia.org','arc-mainnet':'https://arc-rpc.publicnode.com'}[net]
 a,receipt=rpc(url,'eth_getTransactionReceipt',[row['tx_hash']])
 b,block=rpc(url,'eth_getBlockByNumber',[hex(row['block']),False])
 ok=bool(receipt and block and receipt.get('status')=='0x1' and receipt.get('blockHash')==row['block_hash']==block.get('hash') and int(receipt['gasUsed'],16)*int(receipt['effectiveGasPrice'],16)==int(row['fee_raw']))
 return {'network':net,'tx_hash':row['tx_hash'],'receipt_block_fee_match':ok,'available':bool(receipt and block),'calls':[a,b]}
if __name__=='__main__':
 rows=[r for x in json.loads((D/'observations.json').read_text()) for r in x['rows']]
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e:
  f1=e.submit(rayls,2,'rayls-mainnet','https://mainnet-rpc.rayls.com/')
  f2=e.submit(rayls,3,'rayls-testnet','https://testnet-rpc.rayls.com/')
  alt=list(e.map(alternate,rows))
  a,b=f1.result(),f2.result()
 (D/'corroboration.json').write_text(json.dumps({'rayls':[a['rows'],b['rows']],'alternate':alt},indent=2))
 print(json.dumps({'rayls':[{k:v for k,v in x.items() if k!='calls'} for x in [a,b]],'alternate_counts':{n:[sum(x['network']==n and x['receipt_block_fee_match'] for x in alt),sum(x['network']==n for x in alt)] for n in sorted({x['network'] for x in alt})}},indent=2))

"""Independent offline reconstruction from saved RPC records; not fresh on-chain authentication."""
import copy, csv, json, pathlib, hashlib
from decimal import Decimal
R=pathlib.Path(__file__).resolve().parents[1]; D=R/'data'; RAW=D/'raw'
T='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
def load(p):return json.loads(p.read_text())
def entries(calls,method):
 return [x['response']['result'] for x in calls if x['request']['method']==method and x.get('response',{}).get('result') is not None]
def records():
 source={}; rows=[]
 for f in sorted(RAW.glob('*-sample.json')):
  x=load(f); c=x['calls']; net=x['result']['network']
  txs={t['hash']:t for t in entries(c,'eth_getTransactionByHash')}
  for block in entries(c,'eth_getBlockByNumber'):
   txs.update({t['hash']:t for t in block['transactions'] if isinstance(t,dict)})
  recs={t['transactionHash']:t for t in entries(c,'eth_getTransactionReceipt')}
  for row in x['result']['rows']:
   h=row['tx_hash'];source[(net,h)]=(txs[h],recs[h]);rows.append(row)
 for f in sorted(RAW.glob('rayls-*-explorer-crosscheck.json')):
  x=load(f);c=x['calls'];net=x['network']
  txs={t['hash']:t for t in entries(c,'eth_getTransactionByHash')}; recs={t['transactionHash']:t for t in entries(c,'eth_getTransactionReceipt')}
  for row in x['rows']:
   h=row['tx_hash'];source[(net,h)]=(txs[h],recs[h]);rows.append(row)
 return rows,source
CHAINS={'rayls-testnet':7295799,'rayls-mainnet':72957,'arc-mainnet':5042,'ethereum-mainnet':1,'ethereum-sepolia':11155111}
ASSETS={'ethereum-mainnet':('0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48',6,'ETH'),'ethereum-sepolia':('0x1c7d4b196cb0c7b01d743fbc6116a902379c7238',6,'ETH'),'rayls-testnet':('0x0000000000000000000000000000000000000400',18,'USDr'),'rayls-mainnet':('0x0000000000000000000000000000000000000400',18,'USDr'),'arc-mainnet':('0x3600000000000000000000000000000000000000',6,'USDC')}
def check(row,source):
 n,h=row['network'],row['tx_hash']
 tx,rec=source[(n,h)]; asset,dec,gas=ASSETS[n]
 assert row['chain_id']==CHAINS[n] and row['gas_asset']==gas and row['gas_decimals']==18
 assert tx['hash']==rec['transactionHash']==h and tx['blockHash']==rec['blockHash']==row['block_hash']
 assert int(rec['blockNumber'],16)==row['block'] and int(rec['status'],16)==1
 fee=int(rec['gasUsed'],16)*int(rec['effectiveGasPrice'],16)
 assert fee==int(row['fee_raw'])
 if 'gas_used' in row:assert row['gas_used']==int(rec['gasUsed'],16)
 if 'effective_gas_price' in row:assert int(row['effective_gas_price'])==int(rec['effectiveGasPrice'],16)
 native=row['type'] in ('native','native-value')
 inp=bytes.fromhex(tx['input'][2:])
 if native:
  assert inp==b'' and int(tx['value'],16)>0 and gas!='ETH'
  amount=int(tx['value'],16); assert row['decimals']==18
  assert row['asset'] in ('native',asset) and int(row['amount_raw'])==amount
  emit='0xfffffffffffffffffffffffffffffffffffffffe' if n.startswith('arc') else asset
  addr_to=tx['to'].lower()
 else:
  assert tx['to'].lower()==asset and inp[:4]==bytes.fromhex('a9059cbb') and len(inp)==68
  amount=int.from_bytes(inp[36:68],'big');addr_to='0x'+inp[16:36].hex(); emit=asset
  assert row['asset'].lower()==asset and row['decimals']==dec and int(row['amount_raw'])==amount
 assert tx['from'].lower()!=addr_to and amount>0 and addr_to!='0x'+'0'*40
 logs=[l for l in rec['logs'] if l['address'].lower()==emit and len(l['topics'])==3 and l['topics'][0]==T and '0x'+l['topics'][1][-40:].lower()==tx['from'].lower() and '0x'+l['topics'][2][-40:].lower()==addr_to and int(l['data'],16)==amount]
 assert len(logs)==1
 if 'log_index' in row:assert row['log_index']==int(logs[0]['logIndex'],16)
 return {'network':n,'chain_id':CHAINS[n],'tx_hash':h,'block':row['block'],'type':row['type'],'amount':str(Decimal(amount)/10**row['decimals']),'fee':str(Decimal(fee)/10**18),'gas_asset':gas,'payment_asset':'USDr' if n.startswith('rayls') else 'USDC','source':'saved receipt + tx + exact Transfer log'}
def audit(rows,source):
 assert len({(r['network'],r['tx_hash']) for r in rows})==len(rows)
 return [check(r,source) for r in rows]
if __name__=='__main__':
 rows,source=records()
 for r in rows:
  if r['network'].startswith('rayls') and 'chain_id' not in r:r['chain_id']=CHAINS[r['network']];r['asset']=ASSETS[r['network']][0]
 checked=audit(rows,source)
 tests={}
 for field,value in [('amount_raw','999'),('fee_raw','0'),('chain_id',999),('block_hash','0x00'),('decimals',0),('gas_asset','WRONG'),('tx_hash','0xdead')]:
  bad=copy.deepcopy(rows);bad[0][field]=value
  try:audit(bad,source);tests[field]=False
  except (AssertionError,KeyError,ValueError):tests[field]=True
 bad=copy.deepcopy(rows);bad.append(bad[0])
 try:audit(bad,source);tests['duplicate']=False
 except AssertionError:tests['duplicate']=True
 badsource=copy.deepcopy(source);badsource[(rows[0]['network'],rows[0]['tx_hash'])][1]['status']='0x0'
 try:audit(rows,badsource);tests['failed_receipt']=False
 except AssertionError:tests['failed_receipt']=True
 with (D/'verified-observations.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(checked[0]));w.writeheader();w.writerows(checked)
 summary={'offline_reconstructed':len(checked),'by_network':{n:sum(r['network']==n for r in checked) for n in sorted({r['network'] for r in checked})},'synthetic_negative_controls':tests,'all_detected':all(tests.values())}
 (D/'offline-audit.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
 assert all(tests.values())

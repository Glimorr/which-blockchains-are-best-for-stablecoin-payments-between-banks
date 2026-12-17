"""Fresh local RPC checks; explain net debit using actual block beneficiary and zero base fee."""
import json,pathlib,requests,datetime
R=pathlib.Path(__file__).resolve().parents[1];D=R/'final-checks'
doc=json.loads((D/'local-axyl-controls.json').read_text());out=[];calls=[]
URL='http://127.0.0.1:18545'
def get(method,params):
 q={'jsonrpc':'2.0','id':1,'method':method,'params':params}
 r=requests.post(URL,json=q,timeout=8);v=r.json()
 calls.append({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'request':q,'response':v})
 if 'error' in v:raise RuntimeError(v['error'])
 return v['result']
assert int(get('eth_chainId',[]),16)==2017
for x in doc['payments']:
 r=get('eth_getTransactionReceipt',[x['hash']]);block=get('eth_getBlockByNumber',[r['blockNumber'],False])
 assert r['blockHash']==block['hash']==x['receipt']['blockHash'] and r['status']=='0x1'
 assert block['transactions']==[x['hash']]
 fee=int(r['gasUsed'],16)*int(r['effectiveGasPrice'],16);base=int(block['baseFeePerGas'],16);beneficiary=block['miner'].lower()
 assert base==0
 sender=x['sender'].lower();recipient=x['receiver'].lower();height=int(r['blockNumber'],16)
 def delta(a):
  return int(get('eth_getBalance',[a,hex(height)]),16)-int(get('eth_getBalance',[a,hex(height-1)]),16)
 expected_credit=fee if sender!=beneficiary else -int(x['amount'])
 d=delta(sender);c=delta(recipient);b=delta(beneficiary)
 assert d==-int(x['amount'])-(0 if sender==beneficiary else fee) and c==int(x['amount']) and b==expected_credit
 out.append({'hash':x['hash'],'session':x['session'],'mode':x['mode'],'beneficiary_is_sender':sender==beneficiary,'base_fee':base,'fee':str(fee),'sender_debit':str(-d),'recipient_credit':str(c),'beneficiary_delta':str(b),'net_equation_match':True})
 print(f"Session {x['session']+1} {x['mode']}: beneficiary {'IS sender' if sender==beneficiary else 'differs from sender'}; net equation PASS",flush=True)
(D/'local-fee-explanation.json').write_text(json.dumps({'rows':out,'calls':calls,'scope':'single-node local developer mode; zero base fee, nonzero tips; not public network'},indent=2))
print('Local fee accounting: 4/4 reconciled including fee beneficiary. No public network claim.')

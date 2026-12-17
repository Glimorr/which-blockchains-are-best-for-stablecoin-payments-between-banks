"""Supplemental read-only Solana USDC check; bounded selection from finalized mint signatures."""
import pathlib,datetime,json,concurrent.futures
from corroborate import rpc
R=pathlib.Path(__file__).resolve().parents[1];O=R/'final-checks'
M='EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v';P='https://solana-rpc.publicnode.com';Q='https://api.mainnet-beta.solana.com'
CFG={'encoding':'jsonParsed','commitment':'finalized','maxSupportedTransactionVersion':0}
calls=[]
def get(u,m,p):
 a,b=rpc(u,m,p);calls.append(a);return b
def inspect(t):
 if not t or t['meta']['err'] is not None:return None
 meta=t['meta'];msg=t['transaction']['message'];keys=[a['pubkey'] for a in msg['accountKeys']]
 ins=msg['instructions'];transfers=[i['parsed']['info'] for i in ins if i.get('program')=='spl-token' and i.get('parsed',{}).get('type')=='transferChecked' and i['parsed']['info'].get('mint')==M]
 if len(transfers)!=1:return None
 x=transfers[0];a=x['source'];b=x['destination']
 if a==b:return None
 amount=int(x['tokenAmount']['amount'])
 if amount<=0 or x['tokenAmount']['decimals']!=6:return None
 def token(which,k):
  values=[v for v in meta.get(which,[]) if v['mint']==M and keys[v['accountIndex']]==k]
  return int(values[0]['uiTokenAmount']['amount']) if len(values)==1 else None
 vals=[token(w,k) for w in ['preTokenBalances','postTokenBalances'] for k in [a,b]]
 if any(v is None for v in vals):return None
 pre_a,pre_b,post_a,post_b=vals
 return {'signature':t['transaction']['signatures'][0],'slot':t['slot'],'amount_raw':str(amount),'source':a,'destination':b,'pre_post_raw':[str(v) for v in vals],'payment_delta_matches':pre_a-post_a==post_b-pre_b==amount,'fee_lamports':meta['fee'],'fee_payer':keys[0],'payer_lamport_delta':meta['preBalances'][0]-meta['postBalances'][0]}
sigs=get(P,'getSignaturesForAddress',[M,{'limit':30,'commitment':'finalized'}])
rows=[]
if sigs:
 for s in sigs:
  if len(rows)>=4:break
  if s.get('err') is not None:continue
  h=s['signature'];t=get(P,'getTransaction',[h,CFG]);r=inspect(t)
  if not r:continue
  other=inspect(get(Q,'getTransaction',[h,CFG]))
  if other is None:other=inspect(get('https://solana.drpc.org','getTransaction',[h,CFG]))
  r['second_source_match']=other is not None and other==r
  rows.append(r)
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mint':M,'candidate_count':len(sigs or []),'rows':rows,'calls':calls}
(O/'solana-sample.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k!='calls'},indent=2))

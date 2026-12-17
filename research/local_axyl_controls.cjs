// Local official Axyl developer image, single-node mode with observed zero base fee and nonzero receipt tips. No public-chain sends.
const fs=require('fs'),path=require('path');
const {HDNodeWallet,Wallet,Interface,parseUnits}=require('ethers');
const URL='http://127.0.0.1:18545',CHAIN=2017n,ASSET='0x0000000000000000000000000000000000000400';
const out={image:'sha256:375b0f88a3bdcdcaeed130b369c8f5ab618a737ddbb4525693b95c7440d8f1e6',environment:'isolated local Axyl dev chain; gasless configuration, not public testnet',utc:new Date().toISOString(),calls:[],payments:[],negative:[]};
const dest=path.resolve(__dirname,'../final-checks/local-axyl-controls.json'),save=()=>fs.writeFileSync(dest,JSON.stringify(out,null,2));
const sleep=ms=>new Promise(r=>setTimeout(r,ms)),hex=n=>'0x'+BigInt(n).toString(16);
async function rpc(method,params){let q={utc:new Date().toISOString(),method,params:method==='eth_sendRawTransaction'?['signed local payload omitted']:params};out.calls.push(q);
try{const r=await fetch(URL,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({jsonrpc:'2.0',id:1,method,params}),signal:AbortSignal.timeout(8000)});q.http=r.status;q.response=await r.json();save();if(q.response.error)throw Error(JSON.stringify(q.response.error));return q.response.result}catch(e){q.error=String(e);save();throw e}}
const abi=new Interface(['function balanceOf(address) view returns(uint256)','function transfer(address,uint256) returns(bool)']);
async function balance(a,b){let n=String(BigInt(await rpc('eth_getBalance',[a,b]))),t=null;try{const x=await rpc('eth_call',[{to:ASSET,data:abi.encodeFunctionData('balanceOf',[a])},b]);if(x&&x!=='0x')t=String(BigInt(x))}catch{}return {native:n,token:t}}
async function main(){
 if(BigInt(await rpc('eth_chainId',[]))!==CHAIN)throw Error('wrong local chain');
 console.log('Local Axyl developer mode / chain 2017 / no public funds');
 // Well-known public development mnemonic. Never use on real networks.
 const mnemonic='test test test test test test test test test test test junk';
 for(let session=0;session<2;session++){
  const w=HDNodeWallet.fromPhrase(mnemonic,undefined,"m/44'/60'/0'/0/"+session);
  const initial=await balance(w.address,'latest');if(BigInt(initial.native)<parseUnits('1',18))throw Error('local dev account not prefunded');
  for(let i=0;i<2;i++){
   const to=Wallet.createRandom().address,mode=i===0?'native':'erc20',amount=parseUnits(session===0?(i?'0.02':'0.01'):(i?'0.04':'0.03'),18);
   if(mode==='erc20'&&initial.token===null){console.log('Token view unavailable in local configuration; omit ERC20');continue}
   const target=mode==='native'?to:ASSET,data=mode==='native'?'0x':abi.encodeFunctionData('transfer',[to,amount]),value=mode==='native'?amount:0n;
   const nonce=Number(BigInt(await rpc('eth_getTransactionCount',[w.address,'pending']))),gasPrice=BigInt(await rpc('eth_gasPrice',[])),gasLimit=BigInt(await rpc('eth_estimateGas',[{from:w.address,to:target,data,value:hex(value)}]))*12n/10n;
   const beforeBlock=await rpc('eth_blockNumber',[]),pre={sender:await balance(w.address,beforeBlock),receiver:await balance(to,beforeBlock)};
   const signed=await w.signTransaction({chainId:CHAIN,type:0,nonce,to:target,data,value,gasPrice,gasLimit});const hash=await rpc('eth_sendRawTransaction',[signed]);
   let receipt;for(let j=0;j<30&&!receipt;j++){receipt=await rpc('eth_getTransactionReceipt',[hash]);if(!receipt)await sleep(350)}if(!receipt)throw Error('local receipt timeout');
   const post={sender:await balance(w.address,receipt.blockNumber),receiver:await balance(to,receipt.blockNumber)},fee=BigInt(receipt.gasUsed)*BigInt(receipt.effectiveGasPrice);
   const debit=BigInt(pre.sender.native)-BigInt(post.sender.native),credit=BigInt(post.receiver.native)-BigInt(pre.receiver.native),match=receipt.status==='0x1'&&debit===amount+fee&&credit===amount;
   out.payments.push({session,mode,amount:String(amount),sender:w.address,receiver:to,hash,receipt,beforeBlock,pre,post,fee:String(fee),debit:String(debit),credit:String(credit),match});save();console.log('Session',session+1,mode,'receipt',hash,'match',match,'fee raw',String(fee));
  }
  const b=await rpc('eth_blockNumber',[]),s=await balance(w.address,b),a=BigInt(s.native)+1n,to=Wallet.createRandom().address;
  for(const [mode,payload] of [['native',{from:w.address,to,value:hex(a),data:'0x'}],['erc20',{from:w.address,to:ASSET,data:abi.encodeFunctionData('transfer',[to,a])}]]){
   if(mode==='erc20'&&s.token===null)continue;let result;try{result={result:await rpc('eth_call',[payload,b])}}catch(e){result={error:String(e)}}out.negative.push({session,mode,amount:String(a),block:b,result});save();console.log('Local read-only excessive-balance control',session+1,mode,!!result.error?'rejected':'not rejected');
  }
 }
 console.log('Local mined receipts',out.payments.length,'matched',out.payments.filter(x=>x.match).length);console.log('Local read-only controls',out.negative.length);
}
main().catch(e=>{out.error=String(e);console.log('STOP',out.error);process.exitCode=1}).finally(save)

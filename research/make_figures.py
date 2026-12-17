from pathlib import Path
from html import escape
import json
R=Path(__file__).resolve().parents[1]; F=R/'figures';F.mkdir(exist_ok=True)
W,H=1920,1080
NAVY='#13263f'; BLUE='#1764b2'; INK='#253850'; MUTED='#587087'; PALE='#eef5fb'; BORDER='#dbe5ed'; AMBER='#b86a18'; AMBERPALE='#fff3e1'; WHITE='#ffffff'
class Canvas:
 def __init__(self,title,subtitle,n):
  self.s=['<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">']
  self.rect(0,0,W,H,WHITE,0);self.rect(76,70,10,105,BLUE,5)
  self.text(108,114,title,52,NAVY,700);self.text(109,164,subtitle,27,MUTED)
  self.line(90,1002,1830,1002,BORDER,2)
  self.text(90,1040,'Independent research  •  17 December 2026  •  Historical observations and labeled simulations',22,MUTED)
  self.text(1828,1040,n,22,MUTED,600,'end')
 def rect(self,x,y,w,h,fill,r=18,stroke='none',sw=1):self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def text(self,x,y,t,size=32,color=INK,weight=400,anchor='start'):
  self.s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(str(t))}</text>')
 def lines(self,x,y,lines,size=30,color=INK,weight=400,dy=None):
  for i,t in enumerate(lines):self.text(x,y+i*(dy or int(size*1.4)),t,size,color,weight)
 def line(self,x1,y1,x2,y2,color=BORDER,sw=3):self.s.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{sw}" fill="none"/>')
 def arrow(self,x1,y,x2):self.line(x1,y,x2-14,y,BLUE,4);self.s.append(f'<path d="M{x2-15} {y-10}L{x2} {y}L{x2-15} {y+10}Z" fill="{BLUE}"/>')
 def write(self,name): (F/(name+'.svg')).write_text(''.join(self.s)+'</svg>')
c=Canvas('Eight payment rails, different evidence','Deployment status matters more than advertised speed.', '01 / 04')
items=[('Solana','Cross River + Lead Bank','USDC settlement with Visa','Reported active settlement','Dec 2025'),('Ethereum','Visa','Multi-network settlement pilot','Supported pilot network','Apr 2026'),('Stellar','U.S. Bank','USBDC intragroup transfer','Completed live pilot','Sep 2026'),('Canton','Lloyds + Visa','Canton node in multi-rail pilot','Completed live pilot','Sep 2026'),('Arc','Circle','Stablecoin-focused public L1','Mainnet launched','Sep 2026'),('Rayls','XP / Clear','USDXP on Rayls infrastructure','Reported production issuance','Mar 2026'),('Hedera (DLT)','Shinhan + Standard Bank','Stablecoin remittance prototype','Proof of concept','2021 / 2023'),('Tempo','Mastercard','Payments L1; planned support','Mainnet + announced support','Mar / Jun 2026')]
for i,(network,inst,use,status,date) in enumerate(items):
 x=90+(i%2)*880;y=210+(i//2)*188
 c.rect(x,y,840,171,PALE,18)
 c.text(x+25,y+38,network,34,NAVY,700);c.text(x+815,y+37,date,22,MUTED,500,'end')
 c.text(x+25,y+74,inst,25,BLUE,600);c.text(x+25,y+109,use,25,INK)
 c.text(x+25,y+148,status,23,AMBER,600)
c.text(90,982,'Source-based shortlist, not a ranking or proof of commercial bilateral settlement. See institutional source register.',22,MUTED);c.write('figure-01')
c=Canvas('When is a stablecoin payment complete?','A successful transaction is evidence of execution, not by itself legal discharge.', '02 / 04')
steps=[('1','Instruction',['Bank reference','Asset + amount']),('2','Execution',['Transaction hash','Receipt + events']),('3','Finality',['Network-specific','finality rule']),('4','Reconcile',['Match instruction','Payment + fee']),('5','Discharge',['Agreed legal','settlement terms'])]
for i,(num,title,lines) in enumerate(steps):
 x=90+i*350;y=280
 c.rect(x,y,318,310,PALE if i<4 else AMBERPALE,18)
 c.text(x+24,y+54,num,33,BLUE if i<4 else AMBER,700)
 c.text(x+24,y+116,title,34,NAVY,700);c.lines(x+24,y+179,lines,27,INK,400,44)
 if i<4:c.arrow(x+323,y+151,x+345)
c.rect(90,660,1740,224,WHITE,18,BORDER,2)
c.text(124,715,'Issuer, counterparty and banking controls sit across the entire path.',34,NAVY,700)
c.lines(124,774,['Redemption conditions, access and sanctions controls, custody, liquidity and legal terms','must be assessed separately from blockchain execution.'],30,INK,400,48)
c.write('figure-02')
c=Canvas('33 historical transactions, separate control tests','The baseline and supplemental samples answer different verification questions.', '03 / 04')
c.rect(90,210,1040,702,PALE,20)
c.text(122,268,'26 baseline observations',41,NAVY,700)
c.text(122,311,'Receipt and event checks: 26 / 26',29,BLUE,600)
r=[('Ethereum mainnet + Sepolia','16','9 direct delta matches; 7 explained'),('Arc mainnet','2','2 block-state equations matched'),('Rayls testnet','8','2 state matches; 6 unavailable')]
for i,(name,count,note) in enumerate(r):
 y=348+i*167
 c.rect(122,y,976,149,WHITE,14)
 c.text(148,y+45,name,31,NAVY,700);c.text(1070,y+45,count,36,BLUE,700,'end')
 c.text(148,y+104,note,29,INK)
c.rect(1160,210,670,340,PALE,20)
c.text(1190,266,'7 supplemental observations',36,NAVY,700)
c.text(1190,335,'3 Rayls: explorer + RPC',30,BLUE,600)
c.text(1190,390,'4 Solana: two RPC sources',30,BLUE,600)
c.lines(1190,458,['All 4 Solana instruction deltas','reconstructed.'],27,INK,400,38)
c.rect(1160,574,670,338,AMBERPALE,20)
c.text(1190,630,'Separate controlled work',36,NAVY,700)
c.lines(1190,693,['4 locally mined Axyl payments','16 testnet state-override calls','4 local negative calls','9 offline mutation checks'],29,INK,400,49)
c.text(90,968,'Historical observations are not researcher-mined payments. Local and simulated tests do not establish production behavior.',23,MUTED)
c.write('figure-03')
c=Canvas('One asset does not mean one integer scale','Observed native transfers: same-asset fees, different token-interface precision.', '04 / 04')
panels=[(90,'Rayls testnet','USDr','18 native / 18 token decimals','0.01','0.001008000000021','0.011008000000021','Token and native integer balances matched.'),(980,'Arc mainnet','USDC','18 native / 6 token decimals','1696.6486598094863835','0.000462','1696.6491218094863835','Token view truncated native precision.')]
for x,title,asset,precision,amount,fee,debit,note in panels:
 c.rect(x,224,850,665,PALE,20)
 c.text(x+32,280,title,40,NAVY,700);c.text(x+32,327,precision,26,BLUE,600)
 for j,(label,val) in enumerate([('Payment',amount),('Network fee',fee),('Observed sender debit',debit)]):
  y=390+j*135;c.text(x+32,y,label,25,MUTED,600);c.text(x+32,y+56,val,34,NAVY,700);c.text(x+810,y+56,asset,27,BLUE,600,'end')
 c.line(x+32,778,x+818,778,BORDER,2);c.text(x+32,831,note,24,INK)
c.text(90,959,'Not a cost ranking: the environments and payment amounts differ. Each equation is a block-level observation.',23,MUTED);c.write('figure-04')
# Draft editorial cover; intentionally no invented network logos.
c=Canvas('Which blockchains are best','for stablecoin payments between banks?', 'Cover / draft')
c.rect(90,218,1740,718,NAVY,28)
c.rect(148,290,450,490,'#203c5a',24);c.rect(1322,290,450,490,'#203c5a',24)
c.text(180,360,'BANK A',34,WHITE,700);c.text(1354,360,'BANK B',34,WHITE,700)
for x in [180,1354]:
 for j,t in enumerate(['Payment instruction','Asset + fee','Reconciliation']):
  c.rect(x,412+j*96,386,72,'#315474',14);c.text(x+18,459+j*96,t,23,WHITE)
c.rect(655,346,610,376,'#f7fbff',24)
c.text(960,412,'Settlement rails',38,NAVY,700,'middle')
c.text(960,468,'Public and institutional networks',24,MUTED,400,'middle')
for j,t in enumerate(['USDC / USDr','Finality evidence','Transaction-level accounting']):
 c.rect(696,494+j*62,528,50,PALE,10);c.text(960,527+j*62,t,22,BLUE,600,'middle')
c.arrow(607,534,650);c.arrow(1271,534,1317)
c.text(960,855,'An independent payment and reconciliation study',32,WHITE,600,'middle')
c.write('cover')

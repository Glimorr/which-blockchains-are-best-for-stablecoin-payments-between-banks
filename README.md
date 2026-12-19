# Which blockchains are best for stablecoin payments between banks?

[Solana, Ethereum and Stellar](https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-expands-stablecoin-settlement-adds-five-blockchains.html) are strong candidates for public stablecoin payments between banks. For confidential payments, banks can compare [Canton](https://www.canton.network/protocol) with a [Rayls Private Network](https://docs.rayls.com/docs/rayls-private-networks) connecting their [Rayls Sovereign ledgers](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign).

Both banks must agree on the asset, redemption terms and when the payment becomes final. They also need to match each payment instruction to the correct transfer.

On 17 December 2026, the study examined [33 historical public transactions](data/complete-observation-index.csv). In [Ethereum block 26,647,913](https://etherscan.io/block/26647913), three transfers between the same addresses totalled [347.24 USDC](evidence/ethereum-block-delta-dd174da1b1a6.json). The [selected transfer](https://etherscan.io/tx/0xdd174da1b1a6502cc1bd7c00bcf881ec4594a37280d0dd9aa7c243cb4bea71e3) was only 23.91 USDC. The records illustrate reconciliation and do not identify the wallets as banks.

## Which networks have institutional payment evidence?

As of 17 December 2026, the evidence ranges from live settlement with Visa to internal bank pilots and stablecoin issuance. The distinction matters when choosing a network for two independent banks.

| Network | Institution and use case | Adoption status and date |
|---|---|---|
| Solana | Cross River Bank and Lead Bank settle Visa obligations in USDC | [Reported active settlement, December 2025](https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-launches-stablecoin-settlement-in-the-united-states.html) |
| Ethereum | Visa's multi-network stablecoin settlement program | [Supported pilot network, April 29, 2026](https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-expands-stablecoin-settlement-adds-five-blockchains.html) |
| Stellar | U.S. Bank moved USBDC between its North American and European entities | [Completed live intragroup pilot, September 9, 2026](https://www.usbank.com/about-us-bank/news-and-stories/article-library/us-bank-launches-usbdc-stablecoin.html) |
| Canton | Lloyds used its own Canton node while Visa supported settlement on a separate public chain | [Completed live multi-rail pilot, September 30, 2026](https://www.lloydsbankinggroup.com/media/press-releases/2026/lloyds-banking-group/lloyds-and-visa-test-round-the-clock-cross-border-settlement-using-stablecoins.html) |
| Rayls | XP issued USDXP through Clear on Rayls. The announcement does not document interbank settlement. | [Production issuance reported by Rayls, March 12, 2026](https://www.rayls.com/blog/xp-launches-usdxp-stablecoin-on-rayls-infrastructure) |
| Arc | Circle launched a public L1 for financial markets and payments | [Public mainnet, September 16, 2026](https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet) |
| Hedera (hashgraph DLT) | Standard Bank and Shinhan Bank explored stablecoin remittances | [Proof of concept](https://hedera.com/case-study/standard-bank/); [separate follow-up pilot with SCB TechX and a Taiwanese institution, July 18, 2023](https://hedera.com/blog/shinhan-bank-scb-techx-successfully-pilot-stablecoin-remittances-on-the-hedera-network/) |
| Tempo | Payments-focused public L1; Mastercard included Tempo in its planned settlement expansion | [Mainnet, March 18, 2026](https://tempo.xyz/blog/mainnet/); [announced support, June 3, 2026](https://www.mastercard.com/global/en/news-and-trends/press/2026/june/mastercard-expands-settlement-capabilities-to-include-stablecoin.html) |

Cross River Bank and Lead Bank settled obligations with Visa. U.S. Bank moved funds within its own group. Neither example establishes that two unrelated banks settled directly with each other. Arc launched its mainnet. Mastercard announced plans to expand settlement support. Hedera is a distributed ledger included here for its bank remittance trials.

This is a focused shortlist, not a list of every supported chain. Visa and Mastercard also identify networks such as Avalanche, Base, Polygon and XRPL in their respective programs.

![Eight settlement networks and ledgers with institution, use case and deployment status.](figures/figure-01.png)

*Institutional payment evidence, as of 17 December 2026. Pilots, issuance, announcements and live activity are distinct.*

[Explore Settlement Atlas](https://glimorr.github.io/which-blockchains-are-best-for-stablecoin-payments-between-banks/) or watch the two films with transcripts and sources.

1. [Choosing a network · 2:00](https://glimorr.github.io/which-blockchains-are-best-for-stablecoin-payments-between-banks/watch/network-selection/) compares public and controlled settlement across eight networks.
2. [Reconciling a payment · 1:50](https://glimorr.github.io/which-blockchains-are-best-for-stablecoin-payments-between-banks/watch/reconciliation/) follows a payment from its transfer event to the sender’s final debit.

## What a bank needs before it sends a stablecoin

Imagine Bank A needs to pay Bank B an agreed amount in USDC. Both institutions first need to agree on the token issuer, network, recipient address, custody and redemption arrangements. A successful transfer of the wrong asset or to the wrong network does not meet the payment instruction.

The [BIS](https://www.bis.org/speeches/20260828-pushing-monetary-frontier-stablecoins-and-tokenised-deposits) distinguishes stablecoins from tokenised deposits and central bank money. A stablecoin is not automatically a claim on central bank reserves. [Circle's USDC terms](https://www.circle.com/legal/usdc-terms) also distinguish holding a token from eligibility for direct redemption.

I would separate five steps: record the payment instruction, execute the transaction, check network finality, reconcile the amount and fee, and apply the legal settlement terms. Ethereum uses proof-of-stake [finality](https://ethereum.org/developers/docs/consensus-mechanisms/pos/); Solana exposes [commitment levels](https://solana.com/developers/docs/core/transactions/confirmation); Rayls describes its [Axyl-powered public chain](https://www.rayls.com/products/public-chain) as offering hard finality. The [Basel framework](https://www.bis.org/committees/bcbs/basel-framework/standard/sco/60/inforce/2026-01-01/published/2024-11-27) treats the irrevocability and unconditionality of transfers as material to banks' cryptoasset risk assessment.

Technical finality, successful reconciliation and legal discharge are therefore separate decisions. A bank must also assess issuer risk, liquidity, sanctions and AML controls, key management, governance, monitoring and operational recovery. Network design alone cannot establish compliance in every jurisdiction.

![Instruction, execution, finality, reconciliation and legal discharge with issuer and bank controls across the path.](figures/figure-02.png)

*A successful blockchain transaction is one part of the settlement process.*

## What the transaction research measured

The independent, AI-assisted study retrieved 33 unique historical public transactions on 17 December 2026 and separately executed four mined payments on a local Axyl developer chain. The public observations were not initiated by this research, and they do not establish whether the wallets belonged to banks.

The baseline sampling rule selected up to eight qualifying direct transfers from the last 64 blocks ending at a recorded finalized height. When the Rayls windows contained no qualifying transfers, a separate exploratory sample used the public explorer transfer feed. A follow-up sampled distinct ordered address pairs across bounded explorer pages. Solana used a separate rule: up to four qualifying transactions among 30 finalized signatures associated with the official USDC mint. These are bounded, nonrandom samples, not equivalent throughput or cost tests.

| Environment | Unique historical observations | Evidence |
|---|---:|---|
| Ethereum mainnet | 8 | Receipt, calldata, token event, alternate RPC and block-state checks |
| Ethereum Sepolia | 8 | Same checks, using test USDC |
| Arc mainnet | 2 | Native USDC, alternate RPC and balance checks |
| Rayls testnet | 10 | Explorer/RPC agreement; baseline historical state available for 2 of 8 |
| Rayls mainnet | 1 | Explorer/RPC agreement |
| Solana mainnet | 4 | Two RPC sources; token instructions and transaction balance metadata |
| Total | 33 | Separate from four local mined receipts |

All 26 baseline records were freshly retrieved again. Their receipts, transfer fields, fees and block identities matched the earlier evidence, and the queried finalized heights covered the sampled blocks. Eighteen baseline Ethereum, Sepolia and Arc records were also corroborated using alternate RPCs. Rayls explorer/RPC agreement covered eleven unique records including the supplement; Solana's four transactions were reconstructed from two sources. Provider agreement is corroboration, not independent consensus validation or proof of legal settlement.

Evidence: [full observation index](data/complete-observation-index.csv), [sampling protocol](RESEARCH_PROTOCOL.md), [fresh RPC verification](final-checks/fresh-live-verification.json), [supplementary reconstruction](final-checks/supplemental-audit.json).

![26 baseline observations, seven supplementary observations and separately labelled controlled work.](figures/figure-03.png)

*The 26 baseline observations and seven supplemental observations make 33 historical records; local and simulated controls are separate.*

## Finding 1: A block balance can contain more than one payment

At Ethereum block [26,647,913](https://etherscan.io/block/26647913), three USDC transfers involved the same sender and recipient:

| Transaction | Amount |
|---|---:|
| [Transfer A](https://etherscan.io/tx/0xdd174da1b1a6502cc1bd7c00bcf881ec4594a37280d0dd9aa7c243cb4bea71e3) | 23.91 USDC |
| [Transfer B](https://etherscan.io/tx/0xa335d744f209597a1f1156b9190fe84395de5c04d7314fd0039c14463e8db89c) | 24.88 USDC |
| [Transfer C](https://etherscan.io/tx/0x79245a424f33fef09364f832523eb544d7f6ff6f1283d981f45446686e1a3478) | 298.45 USDC |
| Combined balance change | 347.24 USDC |

A reconciliation system that assigned the full block balance change to Transfer A would record 347.24 USDC instead of 23.91 USDC. The three receipt fees also explained the sender's observed ETH debit of 0.00001983109783908 ETH. See the [underlying block-state and event reconstruction](evidence/ethereum-block-delta-dd174da1b1a6.json).

Across the 16 Ethereum mainnet and Sepolia observations, nine matched both single-transfer balance equations and seven did not. All seven token deltas reconciled after the other relevant block transfer events were included; additional sender transactions explained three fee differences. These are seven sampled observations, not seven independent blocks or a network-wide error rate. [Detailed reconciliation](data/block-delta-explanations.json).

On Solana, an individual instruction can similarly be only part of a transaction. Three of the four sampled outer USDC instructions matched their source and destination token-account deltas directly. In [one of the transactions](https://explorer.solana.com/tx/8jWb9cWWmzeq4zWQj9sRnyenQBBDP1CNAGiQb8Akkw4MMhgK2XJPVpgJFf4Hu7FygFQUXEFPzPQtY1dhjsm28wk), the selected outer instruction moved one raw USDC unit, while the source account decreased by ten raw units. An additional inner transfer accounted for the other nine units. The recipient of the selected transfer received one raw unit (0.000001 USDC); the extra nine raw units went to a different token account. Both RPC responses supported the full reconstruction. All four observations came from the same slot, so they do not establish a representative failure rate. [Solana raw data](final-checks/solana-sample.json) and [instruction audit](final-checks/supplemental-audit.json).

Neither chain settled incorrectly. The evidence shows why a bank needs a transaction and event or instruction identity rather than relying on an aggregated balance change.

## Finding 2: The fee asset changes treasury accounting

On Ethereum, [USDC](https://developers.circle.com/stablecoins/usdc-contract-addresses) is a token contract and [gas](https://ethereum.org/developers/docs/gas/) is paid in ETH. On Solana, the network fee is paid in [SOL](https://solana.com/developers/docs/core/fees). A bank using its own fee-paying account must reconcile the payment and fee assets separately, unless a sponsor handles the fee.

Rayls Public Chain uses [USDr](https://docs.rayls.com/docs/public-chain-reference) for gas. Arc uses [USDC](https://www.arc.io/blog/usdc-for-every-action-how-arc-simplifies-building-onchain) for gas. For a payment in the same asset as the fee, a separate volatile fee asset is unnecessary, but precision and event handling still matter.

| Observed payment | Rayls testnet | Arc mainnet |
|---|---:|---:|
| Asset | Test USDr | USDC |
| Recipient credit | 0.01 | 1696.6486598094863835 |
| Receipt fee | 0.001008000000021 | 0.000462 |
| Sender debit | 0.011008000000021 | 1696.6491218094863835 |
| Native / token decimals | 18 / 18 | 18 / 6 |

The [Rayls testnet receipt](https://testnet-explorer.rayls.com/tx/0x7d01d9dbed5048fba796b31709c27e8e7910d6d3db7b86b8ddc7100d51589ed3) and [state evidence](evidence/rayls-testnet-7d01d9dbed50.json) show the amount plus fee equalled the sender's observed block debit. Native and ERC-20-compatible balances agreed in 18-decimal integers. A second observed payment from the same address pair also matched. Six other baseline historical state queries were unavailable, so their receipt agreement is not a balance reconciliation. The separate [mainnet 5 USDr transfer](https://explorer.rayls.com/tx/0x802d3b4f25b1003450ebd41fd8225312bf5370c1960635aa3f76404a53d33713) corroborates a successful historical USDr movement, not an independently tested bank payment or a full balance check.

The [Arc mainnet receipt](https://explorer.arc.io/tx/0xfa9cc4b203a038f94318210078ec845d45bef33fc4ec458add68ad7db1590476) and [state evidence](evidence/arc-mainnet-fa9cc4b203a0.json) show the same-asset accounting equation at native precision. Arc's six-decimal ERC-20 view was the truncated projection of the 18-decimal native balance. These are two views of one underlying asset, not two balances to add together. A second observation using the same address pair matched.

These examples establish accounting requirements, not relative cost or speed. Payment sizes, environments and network conditions differ.

![Exact observed Rayls testnet and Arc mainnet payment, fee and sender debit equations with native and token precision.](figures/figure-04.png)

*Same-asset fee accounting does not eliminate integer precision requirements.*

## Finding 3: Fee recipients and failure controls matter

To test payment handling with controlled accounts, the study used a pinned Rayls Axyl developer image, CLI version 1.2.2, on a single local node (chain ID 2017). Two prefunded development senders and four fresh recipients executed four native or ERC-20-compatible payments of 0.01, 0.02, 0.03 and 0.04 local units.

All four receipts succeeded. The initial amount-plus-fee equation matched two of four. In the other two, the sender was also the block's fee beneficiary. Fresh local RPC checks showed a zero base fee, a nonzero receipt fee and the relevant beneficiary balance changes. The revised net accounting reconciled all four payments; the original mismatches remain in the evidence. [Local receipts](final-checks/local-axyl-controls.json) and [fee-beneficiary reconstruction](final-checks/local-fee-explanation.json).

This is a developer-chain result, not evidence of a production Rayls fee-routing model, gasless Sovereign deployment or public testnet behavior. It illustrates why a reconciliation engine must identify the fee payer and beneficiary instead of assuming every receipt fee becomes an external net debit.

Two separate read-only simulation sessions on Rayls and Arc testnets used hypothetical balances of 10 and 20 native units. Native and token calls below those balances produced eight expected successful responses; calls above them produced eight insufficient-balance errors. The actual four sender addresses stayed unfunded. Four additional local insufficient-balance calls were rejected. These are read-only controls, not mined failed transfers. Public testnet funding attempts did not produce a researcher-mined public payment. [Simulation run one](data/simulation-controls.json), [run two](data/simulation-controls-replication.json), [local controls](final-checks/local-axyl-controls.json).

A separate offline parser reconstructed all 26 baseline records and detected nine deliberately altered inputs, including wrong amount, chain, precision, fee, duplicate record and failed receipt status. The supplementary checker reconstructed the additional Rayls and Solana observations, and the archived checks passed again in a clean container. This tests the evidence parser and reproducibility, not protocol attack resistance. [Parser](research/audit.py), [mutation results](data/offline-audit.json), [supplementary checker](research/audit_supplemental.py), [clean reproduction output](final-checks/clean-complete-reproduction.txt).


## Where Rayls fits into a bank's shortlist

Rayls separates [Sovereign ledgers](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign) from [Private Networks](https://docs.rayls.com/docs/rayls-private-networks) and the Public Chain. Each institution can operate its own EVM ledger and connect to peers under the relevant participation model. Sovereign and Private Networks are [gasless](https://docs.rayls.com/docs/rayls-high-level-architecture) at the network level; operating the infrastructure still has costs. The public mainnet uses USDr for gas, including when a payment uses a different token.

Canton offers a different approach through [configurable visibility and synchronization](https://www.canton.network/protocol). Its [Global Synchronizer](https://www.canton.network/faq) uses Canton Coin for traffic fees, although institutions can assess service arrangements. Both approaches warrant evaluation for controlled transaction disclosure rather than assuming that a transparent public payment meets a bank's confidentiality policy.

Rayls' [Enygma Public](https://www.rayls.com/products/enygma-public) is a testnet pilot: payments are shielded from the public, not from the auditor. Its [relayer](https://docs.rayls.com/docs/how-enygma-public-works) pays chain gas and charges the account in RLS. The public mainnet itself is transparent; these testnet features must not be described as deployed public-mainnet privacy.

The asset route matters too. [Rayls tokenomics](https://docs.rayls.com/docs/public-chain-tokenomics) describes Ethereum USDC being locked through LayerZero, USDC.e created on Rayls and then escrowed for USDr. Exiting reverses the USDr conversion into USDC.e before bridging back. Fiat redemption is a separate operation subject to the issuer's terms. The documentation also describes a foundation bootstrap minting role and a plan to revoke it; this study did not verify current mint permissions, escrow sufficiency or reserves. No bridge or fiat redemption was executed.

For a bank, Rayls' institutional EVM architecture and USDr fee model are useful options to evaluate alongside Canton and stablecoin-focused public chains. Their suitability depends on the actual deployed product, eligible settlement asset, access permissions and counterparty integration.

## Which blockchain should a bank choose?

For an existing public USDC arrangement, I would start with Solana or Ethereum, and consider Stellar where the asset and counterparties support it. Solana has the named Visa banking example, while Ethereum and Stellar are also supported by Visa's pilot.

For confidential interbank payments, I would compare Canton with a Rayls Private Network. Each bank runs its own Rayls Sovereign ledger and agrees with the other participants on who can join the network. Require actual auditor access, contractual governance and operational recovery procedures. Do not assume public-chain transparency or testnet privacy is acceptable for confidential production payments.

For stablecoin-denominated fees, Arc, Rayls Public Chain and Tempo deserve comparison. [Tempo's payment design](https://github.com/tempoxyz/tempo/blob/main/README.md) includes payment memos and fee sponsorship; [Hedera](https://hedera.com/use-cases/payments/) prices fees in USD but charges HBAR. Stellar uses [XLM fees](https://stellar.org/faq). Verify who actually pays fees and which payment assets are eligible. Hedera and Tempo were assessed from documents, not tested in this study.

For cross-border stablecoin remittance prototypes, Hedera's bank trials are particularly relevant. For obligations that require settlement in central bank money, stablecoins may be a complement rather than a replacement. The [BIS Project Agorá](https://www.bis.org/project/agora) prototype combines tokenised commercial bank deposits and central bank reserves; it is a separate settlement model.

Whichever rail is chosen, the bank should validate the exact asset identifier, amount, counterparty, finality condition and payment reference. The transaction identifier must be paired with its event or instruction location where multiple movements exist, and a payment reference must be prevented from being credited twice. This is an operational recommendation from the observed accounting cases, not a claim that a production bank system was deployed or certified.

## What I learned

The same successful receipt can require different accounting treatments depending on which asset pays gas, which decimal scale is used, whether other transfers occur in the block or transaction, and who receives the fee. That is why I would compare a bank's settlement and reconciliation requirements before comparing advertised transaction speeds. A useful payment rail is one the two institutions can operate, account for and verify under their agreed rules.

## Reproduce the findings

Run the complete archived-data verification in a clean checkout. Python 3.11+ and standard library only for the archived audit; `requests` is needed only for optional fresh RPC collection.

```sh
python3 research/reproduce.py
```

This command verifies the release manifest, copies the evidence into a temporary working directory, reconstructs the baseline and supplemental results, and checks them against the committed results. It does not send a transaction or require a wallet. [Detailed instructions](REPRODUCE.md) · [Evidence map](CLAIMS_AND_EVIDENCE.md) · [33 historical observations](data/complete-observation-index.csv) · [Public footage](native-60fps/ASSET_INDEX.md).

## Sources and reproducibility

**Institutional adoption and payment programs**

- [Visa — U.S. stablecoin settlement (December 2025)](https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-launches-stablecoin-settlement-in-the-united-states.html)
- [Visa — nine-network pilot (29 April 2026)](https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-expands-stablecoin-settlement-adds-five-blockchains.html)
- [U.S. Bank — USBDC pilot (9 September 2026)](https://www.usbank.com/about-us-bank/news-and-stories/article-library/us-bank-launches-usbdc-stablecoin.html)
- [Lloyds — Visa settlement pilot (30 September 2026)](https://www.lloydsbankinggroup.com/media/press-releases/2026/lloyds-banking-group/lloyds-and-visa-test-round-the-clock-cross-border-settlement-using-stablecoins.html)
- [Rayls — XP USDXP issuance (12 March 2026)](https://www.rayls.com/blog/xp-launches-usdxp-stablecoin-on-rayls-infrastructure)
- [Circle — Arc public mainnet (16 September 2026)](https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet)
- [Hedera — Standard Bank case study](https://hedera.com/case-study/standard-bank/)
- [Hedera — Shinhan/SCB TechX follow-up (18 July 2023)](https://hedera.com/blog/shinhan-bank-scb-techx-successfully-pilot-stablecoin-remittances-on-the-hedera-network/)
- [Tempo — mainnet (18 March 2026)](https://tempo.xyz/blog/mainnet/)
- [Mastercard — announced expansion (3 June 2026)](https://www.mastercard.com/global/en/news-and-trends/press/2026/june/mastercard-expands-settlement-capabilities-to-include-stablecoin.html)

**Network architecture, fees and assets**

- [Ethereum — proof-of-stake finality](https://ethereum.org/developers/docs/consensus-mechanisms/pos/)
- [Solana — commitment levels](https://solana.com/developers/docs/core/transactions/confirmation)
- [Axyl-powered public chain](https://www.rayls.com/products/public-chain)
- [Circle — official USDC contract addresses](https://developers.circle.com/stablecoins/usdc-contract-addresses)
- [Ethereum — gas and fees](https://ethereum.org/developers/docs/gas/)
- [Solana — transaction fees](https://solana.com/developers/docs/core/fees)
- [Rayls — public chain developer reference](https://docs.rayls.com/docs/public-chain-reference)
- [Arc — USDC native and token precision](https://www.arc.io/blog/usdc-for-every-action-how-arc-simplifies-building-onchain)
- [Sovereign ledgers](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign)
- [Private Networks](https://docs.rayls.com/docs/rayls-private-networks)
- [gasless](https://docs.rayls.com/docs/rayls-high-level-architecture)
- [configurable visibility and synchronization](https://www.canton.network/protocol)
- [Global Synchronizer](https://www.canton.network/faq)
- [Enygma Public](https://www.rayls.com/products/enygma-public)
- [Rayls — Enygma Public mechanism](https://docs.rayls.com/docs/how-enygma-public-works)
- [Rayls — USDr issuance and fees](https://docs.rayls.com/docs/public-chain-tokenomics)
- [Tempo's payment design](https://github.com/tempoxyz/tempo/blob/main/README.md)
- [Hedera](https://hedera.com/use-cases/payments/)
- [XLM fees](https://stellar.org/faq)

**Banking and settlement policy**

- [BIS — stablecoins and tokenised deposits](https://www.bis.org/speeches/20260828-pushing-monetary-frontier-stablecoins-and-tokenised-deposits)
- [Circle's USDC terms](https://www.circle.com/legal/usdc-terms)
- [Basel framework](https://www.bis.org/committees/bcbs/basel-framework/standard/sco/60/inforce/2026-01-01/published/2024-11-27)
- [BIS Project Agorá](https://www.bis.org/project/agora)

**Public transaction evidence**

- [Ethereum — block 26,647,913](https://etherscan.io/block/26647913)
- [Transfer A](https://etherscan.io/tx/0xdd174da1b1a6502cc1bd7c00bcf881ec4594a37280d0dd9aa7c243cb4bea71e3)
- [Transfer B](https://etherscan.io/tx/0xa335d744f209597a1f1156b9190fe84395de5c04d7314fd0039c14463e8db89c)
- [Transfer C](https://etherscan.io/tx/0x79245a424f33fef09364f832523eb544d7f6ff6f1283d981f45446686e1a3478)
- [Solana — additional inner USDC transfer](https://explorer.solana.com/tx/8jWb9cWWmzeq4zWQj9sRnyenQBBDP1CNAGiQb8Akkw4MMhgK2XJPVpgJFf4Hu7FygFQUXEFPzPQtY1dhjsm28wk)
- [Rayls testnet receipt](https://testnet-explorer.rayls.com/tx/0x7d01d9dbed5048fba796b31709c27e8e7910d6d3db7b86b8ddc7100d51589ed3)
- [mainnet 5 USDr transfer](https://explorer.rayls.com/tx/0x802d3b4f25b1003450ebd41fd8225312bf5370c1960635aa3f76404a53d33713)
- [Arc mainnet receipt](https://explorer.arc.io/tx/0xfa9cc4b203a038f94318210078ec845d45bef33fc4ec458add68ad7db1590476)

**Original research and reproduction files**

- [full observation index](data/complete-observation-index.csv)
- [sampling protocol](RESEARCH_PROTOCOL.md)
- [fresh RPC verification](final-checks/fresh-live-verification.json)
- [supplementary reconstruction](final-checks/supplemental-audit.json)
- [underlying block-state and event reconstruction](evidence/ethereum-block-delta-dd174da1b1a6.json)
- [Detailed reconciliation](data/block-delta-explanations.json)
- [Solana raw data](final-checks/solana-sample.json)
- [Rayls testnet — balance reconstruction](evidence/rayls-testnet-7d01d9dbed50.json)
- [Arc mainnet — balance reconstruction](evidence/arc-mainnet-fa9cc4b203a0.json)
- [Local receipts](final-checks/local-axyl-controls.json)
- [fee-beneficiary reconstruction](final-checks/local-fee-explanation.json)
- [Simulation run one](data/simulation-controls.json)
- [run two](data/simulation-controls-replication.json)
- [Parser](research/audit.py)
- [mutation results](data/offline-audit.json)
- [supplementary checker](research/audit_supplemental.py)
- [clean reproduction output](final-checks/clean-complete-reproduction.txt)
- [Claim-to-evidence ledger](CLAIMS_AND_EVIDENCE.md)
- [Complete source register](INSTITUTIONAL_SOURCES.md)
- [Research completion audit](RESEARCH_COMPLETION_AUDIT.md)
- [Integrity manifest](MANIFEST.sha256)
- [Evidence recording index](native-60fps/ASSET_INDEX.md)


# Claim-to-evidence map — 17 December 2026

| Claim | Evidence | Boundary |
|---|---|---|
| 26 baseline observed transfers | [CSV](data/verified-observations.csv), [raw records](data/raw/) | historical, not researcher-initiated |
| 18 alternate RPC matches | [initial checks](data/corroboration.json), [retry](data/alternate-retry.json) | first unavailable Ethereum endpoints retained |
| Rayls 8 explorer/RPC matches | [corroboration](data/corroboration.json) | not independent consensus |
| Rayls exact fee and balance equation | [case 1](evidence/rayls-testnet-7d01d9dbed50.json), [case 2](evidence/rayls-testnet-5c41eade95c5.json) | testnet; six historical states pruned |
| Arc exact native USDC equation and scale | [case 1](evidence/arc-mainnet-fa9cc4b203a0.json), [case 2](evidence/arc-mainnet-3c76b3c2a1fa.json) | block-level observations; [Arc documentation](https://www.arc.io/blog/usdc-for-every-action-how-arc-simplifies-building-onchain) |
| Seven same-block cases explained | [Ethereum balance checks](data/ethereum-balance-reconciliation.json), [explanations](data/block-delta-explanations.json), [23.91 USDC example](evidence/ethereum-block-delta-dd174da1b1a6.json) | seven observations, not independent blocks or a population rate |
| 16 state-override calls | [run 1](data/simulation-controls.json), [run 2](data/simulation-controls-replication.json) | no actual transfers |
| 26 offline records, 9 negative controls | [audit script](research/audit.py), [output](data/offline-audit.json) | saved-input reconstruction only |
| Rayls USDr native and ERC-20 | [official reference](https://docs.rayls.com/docs/public-chain-reference) | asset and fee distinction; no commercial payment inference |
| Confidentiality model | [Rayls architecture](https://docs.rayls.com/docs/rayls-high-level-architecture), [Enygma Public](https://www.rayls.com/products/enygma-public), [Sovereign](https://www.rayls.com/products/sovereign) | Enygma Public testnet pilot |
| Institutional use cases | [Visa Solana](https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-launches-stablecoin-settlement-in-the-united-states.html), [Visa pilot networks](https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-expands-stablecoin-settlement-adds-five-blockchains.html), [USBDC pilot](https://www.usbank.com/about-us-bank/news-and-stories/article-library/us-bank-launches-usbdc-stablecoin.html), [Lloyds pilot](https://www.lloydsbankinggroup.com/media/press-releases/2026/lloyds-banking-group/lloyds-and-visa-test-round-the-clock-cross-border-settlement-using-stablecoins.html), [Arc launch](https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet), [XP USDXP issuance](https://www.rayls.com/blog/xp-launches-usdxp-stablecoin-on-rayls-infrastructure) | distinguish reported active settlement, pilots, infrastructure launch and issuance |
| Legal discharge and redemption distinct from execution | [BIS](https://www.bis.org/speeches/20260828-pushing-monetary-frontier-stablecoins-and-tokenised-deposits), [USDC terms](https://www.circle.com/legal/usdc-terms) | no legal opinion |

## Supplemental evidence

| Claim | Evidence | Boundary |
|---|---|---|
| 33 unique historical records | [index](data/complete-observation-index.csv), [audit](final-checks/supplemental-audit.json) | 26 baseline + 3 Rayls + 4 Solana |
| 26 fresh RPC checks | [live output](final-checks/fresh-live-verification.json) | endpoint-reported finality, not consensus or legal settlement |
| Four Solana records | [raw data](final-checks/solana-sample.json), [audit](final-checks/supplemental-audit.json) | same slot; inner instruction accounted for |
| Four local mined payments | [receipts](final-checks/local-axyl-controls.json), [fee explanation](final-checks/local-fee-explanation.json) | local developer chain only |
| Reproduction and footage | [audit](RESEARCH_COMPLETION_AUDIT.md), [clip index](native-60fps/ASSET_INDEX.md) | captured real screens, archived replay separately labelled |

## Comparative research supplement (17 December 2026)

[Eight-network/ledger decision matrix](INSTITUTIONAL_COMPARISON.md) and [39-entry primary/project source register](INSTITUTIONAL_SOURCES.md). Hedera and Tempo are documentary additions, not additional experimentally tested environments. USDr cash-out, bootstrap mint authority, public/private fee models and issuer redemption boundaries are explicitly qualified. This supersedes the six-candidate scope in earlier planning; transaction counts remain unchanged.

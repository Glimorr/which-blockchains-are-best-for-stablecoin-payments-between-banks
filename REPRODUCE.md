# Reproduce the stablecoin settlement research

Research snapshot: 17 December 2026. This repository contains the selected public research files, not private production materials or wallet onboarding files.

## Archived verification (no network or funds needed)

Python 3.11 or newer. From a fresh checkout:

```sh
python3 research/reproduce.py
```

The runner checks the SHA-256 release manifest, reconstructs the results in a temporary directory, compares output records to the committed CSV and JSON, and verifies the footage hashes. It does not change the release files. Expected: 26 baseline records, 9 detected synthetic mutations, 7 Ethereum same-block cases, 16 testnet state-override controls, 33 unique historical observations in total, 4 Solana reconstructions, 4 locally mined payments reconciled and 4 local negative calls. Each evidence category has a different scope. The automated CI job performs this archived-data check; it is not a live on-chain validation or a security audit.

## Fresh read-only RPC verification

Use a separate clone or copy, because the collector writes its results. Python plus `requests` (pinned in requirements.txt):

```sh
python3 -m pip install -r requirements.txt
python3 research/verify_live.py
```

The verifier re-queries the original 26 baseline transaction hashes, receipt fields, event and fee evidence, block identity and endpoint-reported finalized height. Public endpoints can change, rate limit, or prune state. Preserve a new run separately; do not replace the dated committed evidence. Read-only collectors are documented in [the research protocol](RESEARCH_PROTOCOL.md); rerunning those collectors samples new data, not necessarily the original selection.

## Optional local Axyl experiment

The original experiment used the official Rayls Axyl developer image recorded in [local controls](final-checks/local-axyl-controls.json), isolated chain ID 2017. The image ID in the record is a local content identifier; a matching upstream image digest is not asserted. Use a disposable local node only, bind RPC to loopback, and check the chain ID. No actual assets or private keys are required. The development mnemonic in the script is the well-known public test mnemonic, never a real-network credential.

For a compatible local developer node on port 18545, install the exact ethers dependency with `npm ci` and run `node research/local_axyl_controls.cjs`, then `python3 research/explain_local_fees.py` in a separate copy. The latter re-queries local receipts and checks fee-beneficiary balance changes. The documented sender/beneficiary behavior is specific to the tested configuration. Do not use these scripts with public funds or public RPC endpoints. Failed public testnet faucet attempts are disclosed; browser automation and private onboarding logs are intentionally not included.

## Evidence navigation

- [Complete historical observation index](data/complete-observation-index.csv)
- [Claim-to-evidence map](CLAIMS_AND_EVIDENCE.md)
- [Institutional comparison](INSTITUTIONAL_COMPARISON.md)
- [Fresh RPC record from 17 December](final-checks/fresh-live-verification.json)
- [Supplementary reconstruction](final-checks/supplemental-audit.json)
- [Local fee explanation](final-checks/local-fee-explanation.json)
- [Selected public transaction footage](native-60fps/ASSET_INDEX.md)
- [Integrity manifest](MANIFEST.sha256)

A hash checks file integrity, not an independent timestamp or authorship. Public addresses and hashes are not evidence of bank identity. No legal settlement, comparative speed ranking, reserve attestation or production-bank certification follows from the samples.

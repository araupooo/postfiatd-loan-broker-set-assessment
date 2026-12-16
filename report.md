# Postfiatd LoanBrokerSet Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit. Constants: `include/xrpl/protocol/Protocol.h` L137-L146 maxManagementFeeRate 10000 tenth-bips (10%), maxCoverRate 100000 (100%); L261 maxDataPayloadLength 256.

## Source inventory
- `src/xrpld/app/tx/detail/LoanBrokerSet.cpp` L15-L67 preflight: Data >256 temINVALID; ManagementFeeRate/CoverRateMinimum/CoverRateLiquidation/DebtMaximum range temINVALID; modifying with fixed fields (fee/cover rates) temINVALID; zero LoanBrokerID/VaultID temINVALID; cover rates both zero or both non-zero.
- LoanBrokerSet.cpp L78-L160 preclaim: vault missing tecNO_ENTRY; non-vault-owner tecNO_PERMISSION; broker missing tecNO_ENTRY; VaultID change tecNO_PERMISSION; non-broker-owner tecNO_PERMISSION; DebtMaximum (non-zero) below DebtTotal tecLIMIT_EXCEEDED; create path canAddHolding + vault pseudo frozen check; DebtMaximum precision tecPRECISION_LOSS.
- LoanBrokerSet.cpp L162-L274 doApply: modify only Data/DebtMaximum; create links owner+vault directories, owner count +2 (broker + pseudo-account), reserve check tecINSUFFICIENT_RESERVE, pseudo-account + empty holding, LoanSequence starts 1.

## Findings
- F1 (medium): fee/cover rates immutable after creation (fixed fields rejected on modify) — mispricing requires new broker.
- F2 (low): DebtMaximum cannot shrink below current DebtTotal; zero means unlimited.
- F3 (low): creation costs 2 owner-count reserves; reserve-bound broker count.
- F4 (info): cover min/liquidation rates must be paired zero/non-zero.

## Claim-to-evidence index
- Preflight bounds: [source-derived] LoanBrokerSet.cpp#L15-L67, Protocol.h#L137-L146,L261; cases data-too-long, data-max-ok, fee-rate-over-max, fee-rate-max-ok, cover-rate-over-max, cover-rates-both-zero, cover-rates-mismatched-zero, modify-fixed-field, modify-zero-broker, zero-vault.
- Preclaim gates: [source-derived] LoanBrokerSet.cpp#L78-L160; cases vault-missing, not-vault-owner, broker-missing, change-vault-denied, not-broker-owner, debtmax-below-total, debtmax-zero-unlimited, debtmax-at-total, create-ok.
- Account deletion interaction: [source-derived] gone vault tecNO_ENTRY; case account-deletion-vault-gone. [unsupported] live deleted-vault state.
- Resource exhaustion: [modelled] 2-reserve creation bound; cases resource-exhaustion-1000-brokers, resource-exhaustion-reserve-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/brokerset.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.

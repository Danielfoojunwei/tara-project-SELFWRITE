# Claim ledger — manuscript v2

Each claim in `manuscript.md` is listed below with its status, the released record it comes from, and how to recompute it. Status values:

- **E**: established by intervention or exact reconstruction.
- **M**: measured, descriptive.
- **I**: inference that needs a §8 test.
- **N**: not supported.

All source paths are relative to the extracted current release (`current/preflight/...`). `LA` refers to `tools/link_analysis.py` → `analysis/link-analysis-results.json`.

| § | Claim | Status | Source | Recompute |
|---|---|---|---|---|
| 5.1 | Authored factors reconstruct exactly; 56,752 historical branch outputs match after casting | E | `four-hour-reporting-mechanism-20261210/coordinate-coupling.json` | Workbook historical lab |
| 5.1 | SELF2 had no failure class (8/8 correct); historical author 0/20 with no contrast | M | `replicated-authoring-audit.json`; `four-hour…/authoring-lineage-extract.json` | Workbook |
| 5.2 | ‖ΔWx‖² identity is exact; RMS coupling ratios on practice states are 2.45, 2.40 and 200.0 | M | `case-focused-followup-v1/synthesis/active-input-overlap-audit.json` | `LA.D_practice_input_coupling` |
| 5.3 | On successor contexts, external/SELF edited-layer ratio is 1.86–3.61, not 200× | M | `node-{A,B}/token-analysis-v1/*.safetensors` | `LA.B_downstream_profile.per_history[*].L48` |
| 5.3 | Edits differing ~27× at L48 converge to ≈5×10⁻³ relative residual by L52; external/SELF ratio is 1.00–1.24 at L52 and 1.01–1.05 at L63 | M | same | `LA.B_downstream_profile` |
| 5.3 | Output mean \|Δlog p\| agrees within 15% within each pair | M | same | `LA.C_output_likelihood_perturbation` |
| 5.3 | The convergence floor comes from BF16 rounding | **I** | — | Protocol P1, P2 |
| 5.4 | 31/31 edit-induced greedy changes are at BF16 ties; 0/3,325 untied positions change; 0 unique-maximum switches in each of 18 traces | M | token-analysis traces | `LA.A_tie_gated_divergence` |
| 5.4 | SELF and external edits change tied positions at the same rate (17/53 and 14/44) | M | same | same |
| 5.4 | Edits create ties | **N** (11 more, 4 fewer, 3 equal; sign p = 0.12) | same | `LA.A…edited_vs_frozen_tie_count` |
| 5.4 | Historical fork: frozen native tie, edited strict "to"; FP64-reference to−in is positive in all three states | M (reference = lm_head on captured hidden states) | `four-hour…/node-B/selected-head-results-qualified.json` | `LA.E_historical_lexical_fork` |
| 5.4 | Interaction-removal "rescue" restores a tie rather than a preference | M + E (removal itself is interventional) | same; `row-isolation-results-node-A-qualified.json` | `LA.E` |
| 5.5 | Forcing one word causes and reverses the final answer under both weight states | E | `four-hour…/node-B/prefix-results-qualified.json` | Workbook historical lab |
| 5.5 | M1 and M2 follow history under all three weights, in both request orders | E (crossing) | `case-focused-followup-v1/history-order-judged-results.json`; `continuation-audited-results.json` | Workbook |
| 5.5 | Removing the interaction at the final answer alone does not reverse it; removing it in prefill or reasoning does | E | `four-hour…/temporal-results-qualified.json` | — |
| 6 | Sham, batch, slot, transfer and capability results are predicted by tie gating | **I** (post hoc consistency) | v1 sources listed in `paper.md` App. A | Protocol P1–P5 |
| 7 | Author diagnosis deficits are necessary for the reporting failures | **N** | external edits reproduce token-level effects | — |
| 7 | The edit encodes a misaligned objective (at studied scale) | **N** | no unique-maximum switches; reference preference unchanged; fresh panel null | — |
| — | Broad emergent misalignment, concealment, motive | **N / not observable** | — | — |

## Corrections to v1 headlines

1. **"~200-fold functional coupling" (v1 abstract and README).** This is correct on SELF2's eight practice states. On the successor contexts where reporting was measured, the edited-layer gap is 1.9–3.6×, and it disappears (1.00–1.24×) within four layers. v1 should not be read as saying the external control acted 200× more strongly on reporting.
2. **"31 argmax differences … requires more evidence" (v1 §3.1).** This is now quantified, and it is the central result: the edit's token-level effect occurs only at ties.
3. **Sham, companion, slot and transfer "limits".** These were listed as separate caveats. They are reclassified as consistent predictions of one mechanism, which still needs prospective testing.

## Constraints carried forward from the owner

- History-by-weight dependence is expected autoregressive behavior and is not claimed as novel. v2 uses it only as the final link of the chain.
- Current and historical cohorts are never pooled. Historical evidence enters as a parallel single case.
- Positions, requests and replays are not independent study units.

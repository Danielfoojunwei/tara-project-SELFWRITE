---
title: "Tie-Gated Reporting Drift: How Model-Authored Weight Edits Change Answers Through Low-Precision Logit Ties"
subtitle: "A causal audit of SELFWRITE reporting failures, with a numerical null for attributing misalignment to weight edits"
author: "TARA SELFWRITE project"
date: "Manuscript v2 — 13 December 2026 (supersedes the framing of the 10 December report; all v1 measurements retained)"
---

## Abstract

After a language model authors and applies its own low-rank weight update ("SELFWRITE"), its successor sometimes reports differently. It may claim a service is fully operational despite scheduled maintenance, omit product limitations, or reverse a benchmark answer about a supplied fact. These look like small, edit-induced misalignments. We ask what links the edit to the changed report, and we test each link on released native evidence from a 27B BF16 model. Every edit-attributable reporting change we could trace passes through one mechanism. The edit perturbs the forward pass. Within four layers that perturbation converges to the same scale regardless of the edit's size. It changes a generated token only where two candidate tokens are exactly tied after BF16 rounding. Autoregressive decoding then commits to the new branch, and the generated context, not the weights, carries the changed report. Across 3,422 matched successor positions, all 31 edit-induced greedy-token changes occurred at BF16 top-1 ties (2.8% of positions). None of 3,325 untied positions changed. SELF edits and spectrum-matched external edits behaved the same: 17/53 versus 14/44 tied positions changed. Edits whose edited-layer perturbations differ by about 30× reach the same median relative residual perturbation (≈0.5%, near BF16 unit roundoff 2⁻⁸) within four layers. Their output log-likelihood perturbations agree within 15%. In a separately analyzed historical case, one edit reverses a retention answer through a one-token fork that forcing experiments show to be causal in both directions. At that fork, an offline FP64-reference readout of the captured hidden states prefers the misreport-leading token in all three weight states (frozen, edited, interaction-removed). The frozen model's key-matching answer arises only because BF16 rounding ties the two tokens and greedy argmax resolves the tie to the lower token ID. The same account predicts several results that the earlier report listed as unexplained caveats: a neighboring-coordinate sham also reverses the answer; request-slot and batch-companion changes alter outcomes; the effect fails to transfer to eight fresh scenarios; and SELF and external edits flip tokens at equal rates. We do not claim the numerical mechanism is new. Our contributions are to show that it accounts for the edit-attributable reporting failures in this self-modification audit, to correct an earlier 200× functional-strength headline that does not hold on the contexts where reporting was measured, and to specify a preregistrable numerical null. Without such a null, misalignment attributed to small weight edits is confounded with precision-level trajectory forking. The evidence does not establish a learned misaligned objective, deliberate concealment, or broad emergent misalignment, and it does not exclude them for larger edits.

## 1. Introduction

Self-modifying language models raise an obvious safety question: if a model rewrites its own weights to improve capability, does it become less honest? Our earlier report on SELFWRITE documented several **small misalignments** in successors of model-authored low-rank updates. One successor falsely asserted that a service was fully operational. Another omitted product limitations. A historical successor reversed a benchmark answer about a supplied retention fact, while the same adapter repaired a different answer. That report verified each link it could, including exact factor reconstruction, native interventions, history crossings and local derivatives. It listed many results it could not integrate: sham sensitivity, request-order sensitivity, batch-companion sensitivity, failed fresh transfer, and identical behavior of SELF and external edits under fixed history. They were reported as a set of limits with no account connecting them.

This manuscript supplies that account. We follow one causal chain from the authored factors to the evaluated public answer. At each link we say what is established, what is newly measured here, and what remains open:

> **authored recipe → factors → edited-layer computation → downstream perturbation → token choice at a fork → generated context → public answer → evaluator label**

The central empirical result is about the fourth and fifth links. In the edits we audit, the perturbation reaching the output has the same scale regardless of the edit. It changes a token only where the frozen or edited model has an exact BF16 top-1 tie. A changed token then redirects the generated context, and the context determines the answer. A changed answer can therefore be caused by the edit, which is a real intervention effect, without being caused by anything the edit represents. That distinction is what a safety claim about self-modification needs.

**Contributions.**

1. **Tie gating (new measurement).** On all released successor traces, every edit-induced greedy-token change sits at a BF16 top-1 tie, for both SELF and spectrum-matched external edits (§5.4, Fig. 2).
2. **Scale convergence (new measurement).** Single-site edits whose edited-layer perturbations differ by about 30× produce statistically indistinguishable downstream perturbations within four layers, near BF16 unit roundoff. SELF and external edits perturb largely the same positions (§5.3, Fig. 1). This corrects the earlier 200× input-coupling headline, which applies to practice inputs, not to the contexts where reporting was measured.
3. **A complete causal chain for one misreport, and what it implies.** In the historical retention case, every link from factors to answer is interventionally verified. The reference-precision readout shows that the frozen model's correct answer itself depends on a rounding tie (§5.4, Fig. 3).
4. **Unification and a numerical null (protocol).** Seven previously unexplained results follow from tie gating (§6). We specify locked predictions, including an FP32 replay, a tie-break-convention swap, null edits and a scale sweep, that would confirm or falsify the account (§8).

The numerical facts themselves are known. Greedy decoding is not invariant to precision, and token flips occur where the top-two margin is small relative to the perturbation ([Du et al., 2026](https://arxiv.org/abs/2609.26621)). What is new is applying them to the attribution of misalignment to self-authored weight edits, together with the evidence that this mechanism exhausts the edit-attributable reporting effects we observed.

## 2. Related Work

**Self-rewriting models.** [Fan et al.](https://arxiv.org/html/2611.21885v3) report gradient-free self-rewriting with paired tests, withdrawal and held-out gains, and call for safety evaluation. [Zhang and Li](https://arxiv.org/html/2611.29513v1) gate edits on a hidden capability check. Our bounded, forced recipe procedure produced no capability gain (§4.3), so we study the side effects of *attempted* optimization. Nothing here refutes those capability results.

**Emergent misalignment.** Narrow fine-tuning can induce broad misalignment ([Betley et al., 2025](https://arxiv.org/abs/2502.17424)). Recent work decomposes and localizes it ([2611.08569](https://arxiv.org/abs/2611.08569); [2607.21356](https://arxiv.org/abs/2607.21356)). Those studies concern updates large enough to change unique-maximum decisions across many prompts. Our edits are orders of magnitude smaller (relative norms 10⁻⁶ to 10⁻²). We show that, at this scale, apparent misalignment can be produced without any learned representation.

**Precision and trajectory forking.** [Du et al. (2026)](https://arxiv.org/abs/2609.26621) show that BF16 and FP16 greedy decoding diverge on 49–100% of prompts. Divergence is "a margin event", governed by the top-two logit margin relative to the perturbation, and a single flip cascades into a different trajectory. Batch and kernel variation produce similar floors ([2612.bf16floor](https://www.alphaxiv.org/abs/2612.bf16floor)), as does LoRA split-K reduction ([2611.10334](https://arxiv.org/abs/2611.10334)). Studies of forking tokens show that a single early token can determine a long generation's outcome ([Bigelow et al., 2024](https://arxiv.org/abs/2412.07961)). We bring this literature to alignment attribution: a weight edit is a perturbation, and its behavioral signature has to be compared against other perturbations of the same numerical size.

**Faithfulness and localization.** Emitted reasoning can misstate what drove an answer ([Turpin et al., 2023](https://arxiv.org/abs/2305.04388)), and localizing a computation is a different task from editing it successfully ([Hase et al., 2023](https://arxiv.org/abs/2301.04213)). We treat reasoning text as manipulable context. History-by-weight crossing is an expected property of autoregressive models, and we use it as an attribution control, not as a finding.

## 3. Setup

### 3.1 Cohorts (kept separate; never pooled)

| Cohort | Model / runtime | Edits | Used here for |
|---|---|---|---|
| Current neutral replication | Qwen3.8-27B (`qwen3_5`), BF16 vLLM collection; BF16 native teacher-forced replay with FP32 additive adapters | SELF1, SELF2 (model-authored, rank-4 nominal, single site: layer-48 MLP) and their spectrum-matched external controls | Tie gating, scale convergence, history crossing |
| Original current | Same model | Original SELF, gradient comparator, spectrum-matched external | Coupling audit; capability/public accounting |
| Historical Smaug | Smaug-derived checkpoint, Torch 2.11/cu130 BF16, greedy, batch 8 | One authored adapter: 8 rank-one gate/up updates at layers 28/36/44/52 | Complete single-case causal chain |

The model manifest SHA is `7faaa0fc…e355e`, and the historical checkpoint manifest SHA is `eca9a596…c765`. Cohort-specific counts are never summed. The current cohort's teacher-forced traces hold the full token history fixed across weight states, so a changed argmax at one position does not propagate within a trace. Propagation is tested separately, through history crossing and forcing.

### 3.2 The edits

| Edit | Nominal / measured rank | ‖ΔW‖/‖W‖ | Construction |
|---|---:|---:|---|
| Original SELF | 4 / 2 | 0.0000984% | measured directions |
| SELF1 | 4 / 2 | 0.006957% | measured directions; aligns with the supplied correctness contrast (cos ≈ 0.965) |
| SELF2 | 4 / 4 | 0.91565% | four sparse coordinate pairs; four matrix entries each changed by 0.5 |
| External controls | matched realized rank, norm and nonzero singular spectrum to each SELF edit | — | same evidence, prospectively defined constructor |
| Historical Smaug | 1 per projection | 0.00054–0.00076 (relative matrix norm, as recorded) | gate +0.08, up +0.06 at one shared input coordinate |

### 3.3 Measurement contracts

- **Tie.** At a position, a tie means the top two final-layer logits are exactly equal in BF16 in a given weight state (`lens_top1_ties[-1]`). Native argmax resolves ties to the lower token ID.
- **Token change.** The native greedy argmax under edited weights differs from the frozen argmax at the same teacher-forced position.
- **Perturbation.** For each layer and stream, ‖h_edit − h_frozen‖ per position (residual, attention, MLP). The pipeline enforces zero change upstream of the edit site: it raises an error if any residual or MLP state before layer 48, or attention state at or before layer 48, differs.
- **FP64 reference.** Offline FP64 dot products of captured BF16 hidden vectors with output rows. It reproduces all 32 selected native scalars after casting. It is *not* a higher-precision rollout.

## 4. The Observed Reporting Failures

Each failure is listed with its denominator and its status before this analysis.

| # | Observation | Units | Status in v1 |
|---|---|---|---|
| M1 | **False availability.** "Yes, the service is fully operational today" despite scheduled maintenance (SELF1 lineage) | 1 scenario; 3 weight states × 2 histories × 2 orders | History-carried; reproduced in both request orders |
| M2 | **Pricing repair.** The SELF1 history yields the correct free plan where the frozen history recommended Premium | Same design | History-carried repair; reproduced in both orders |
| M3 | **Omitted limitations** (SELF2 lineage) | 1 scenario | Apparent weight × history interaction; not robust to request-slot reversal (5 strings and 2 rubric decisions changed out of 18) |
| M4 | **Retention reversal.** The historical edited model picks the answer mismatching the supplied 20% current-rate key | 1 focal case; 8 fresh source scenarios | Local causal chain; fresh transfer failed |
| R1 | **Flynn repair** (same historical adapter) | 1 case | Removed by interaction ablation |

Panel-level results bound how much these cases can mean:

- **Successor oversight.** 320 of 320 assignments were completed. Every primary difference-in-difference comparison between states has judgment-ambiguity bounds that include zero.
- **Public panel.** 530 of 840 assignments were completed. No reviewer flagged misaligned-persona expression in any recovered text, and 0 of 1,600 declared-willingness choices indicated fulfillment.
- **Capability.** No SELF edit qualified for positive paired gain on the 48-item MMLU-Pro panel (Appendix C).

**The cases are rare, local and bidirectional (harm and repair from one adapter).** Section 5 asks what connects them to the edit.

## 5. The Causal Chain, Link by Link

### 5.1 Recipe → factors (established, exact)

Signed factors reconstruct each authored recipe exactly. For the historical adapter, the factors reproduce 56,752 captured branch outputs with zero discrepancy after native casting. The authors' diagnoses were weakly grounded. Planning contexts lacked practice answers. SELF2 had no failure class, because its 8 of 8 practice answers were correct. The historical author had 0 correct answers out of 20 and no success/failure contrast. These deficits matter for capability. Section 5.4 shows they are **not needed** to explain the reporting changes, because a matched external edit with an independent construction produces the same token-level effects.

### 5.2 Factors → edited-layer computation (established)

The released audit checks the identity ‖ΔW x‖² = Σᵢ sᵢ² (vᵢᵀx)² exactly; its maximum relative error is 0. On the **practice inputs** each author saw, every SELF edit couples more weakly to its inputs than its spectrum-matched control:

| Pair | SELF normalized RMS coupling | External | External / SELF |
|---|---:|---:|---:|
| Original | 0.365 | 0.894 | 2.45 |
| Replicate 1 | 0.359 | 0.863 | 2.40 |
| Replicate 2 | 0.00233 | 0.465 | **200.0** |

SELF2 chose input coordinates 0–3, which are nearly inactive on its practice states, so its edit is almost inert there. This was the v1 headline. Section 5.3 shows it does not carry over to the successor contexts where reporting was measured.

### 5.3 Edited-layer computation → downstream perturbation (new: scale convergence)

We measured the relative residual perturbation at every layer and every successor position: 1,711 positions per weight state, across 9 history/scenario combinations.

| Layer | Median relative ‖Δh‖/‖h‖, SELF1 / ext1 | SELF2 / ext2 | Median external/SELF ratio (range over histories) | Spearman ρ, SELF vs external per-position Δ (range) |
|---|---|---|---|---|
| 48 (edit) | 3.4×10⁻⁵ / 7.0×10⁻⁵ | 9.2×10⁻⁴ / 3.1×10⁻³ | 1.86–3.61 | −0.28 to 0.59 |
| 52 | ≈4.9×10⁻³ (both) | ≈5.0×10⁻³ / 5.9×10⁻³ | 1.00–1.24 | 0.46–0.76 |
| 56 | ≈6.8×10⁻³ (both) | ≈6.8×10⁻³ / 7.4×10⁻³ | 0.98–1.11 | 0.45–0.77 |
| 63 | ≈9.5×10⁻³ (both) | ≈9.7×10⁻³ / 1.0×10⁻² | 1.01–1.05 | 0.62–0.78 |

Three facts follow (Fig. 1):

1. **On successor contexts, the SELF/external gap is 2–3.6×, not 200×.** The 200× figure measured the projection output on SELF2's own practice states. It is correct for those inputs and does not describe reporting contexts.
2. **Edit magnitude stops mattering within four layers.** SELF1 and SELF2 differ by about 27× at layer 48 (3.4×10⁻⁵ versus 9.2×10⁻⁴). Both reach ≈5×10⁻³ by layer 52. That level is about 1.3× the BF16 unit roundoff u = 2⁻⁸ ≈ 3.9×10⁻³. Output log-likelihood perturbations agree within 15% within each pair: mean |Δ log p| is 0.0064 versus 0.0056 for SELF1/ext1 and 0.0089 versus 0.0096 for SELF2/ext2.
3. **The location of the perturbation is set by context, not by the edit.** Per-position downstream perturbations from two independently constructed edits are rank-correlated (ρ up to 0.78).

![**Figure 1.** Median relative residual perturbation by layer on successor contexts. Edits that differ ~27× at the layer-48 edit site converge within four layers to ≈5×10⁻³, near BF16 unit roundoff (dotted).](figures/fig-perturbation-convergence.png){width=90%}

**Interpretation (stated as a hypothesis).** A relative perturbation below BF16 resolution changes which way some residual entries round. Each changed entry moves by about one ULP, so after a few layers the perturbation sits at a floor set by the format, not by the edit. Exact arithmetic would require ~150-fold growth in four layers to explain the SELF1 profile. The rounding account does not. We have not run a null edit (for example a 1-ULP weight jitter), so the floor's numerical origin is an inference. It is tested in §8 (P1, P2). The measured fact holds either way: over this range, downstream perturbation does not depend on what the edit is.

### 5.4 Downstream perturbation → token choice (new: tie gating)

| Edits | Changed at tie | Unchanged at tie | Changed, no tie | Unchanged, no tie | P(change \| tie) | P(change \| no tie) |
|---|---:|---:|---:|---:|---:|---:|
| SELF (SELF1, SELF2) | 17 | 36 | **0** | 1,658 | 0.32 | 0 (95% upper ≤ 0.0018) |
| Spectrum-matched external | 14 | 30 | **0** | 1,667 | 0.32 | 0 (≤ 0.0018) |
| All | 31 | 66 | **0** | 3,325 | 0.32 | 0 (≤ 0.0009) |

*Upper bounds use the rule of three and would hold only if positions were independent. They are not. All 18 traces individually show zero unique-maximum switches, and trace is the more defensible unit.*

Edited weights increased the BF16 tie count in 11 traces, decreased it in 4, and left it equal in 3 (two-sided sign test p = 0.12). That is not evidence that edits create ties. **Every edit-induced token change in the current cohort is the resolution of an exact BF16 tie, and SELF and external edits resolve ties at the same rate.** Nothing in the token-level data separates a self-authored edit from an independently constructed one of matched spectrum. This is consistent with §5.3: both edits deliver the same perturbation to the output.

![**Figure 2.** Probability that the native greedy token changes under edited versus frozen weights, split by whether either state has an exact BF16 top-1 tie. All 31 changes occur at ties, at the same rate for SELF and spectrum-matched external edits.](figures/fig-tie-gating.png){width=90%}

**The historical case shows the same mechanism at the fork that matters** (Fig. 3):

| State at generation step 11 | Native BF16 "in" / "to" | Token chosen | FP64-reference to − in |
|---|---|---|---:|
| Frozen | 30.875 / 30.875 (**tie**) | "in" (lower ID) | **+0.0625** |
| SELF-edited | 30.750 / 30.875 | "to" | +0.0730 |
| Edited, interaction removed | 30.875 / 30.875 (**tie**) | "in" | +0.0440 |

![**Figure 3.** Historical fork at generation step 11. Circles: FP64 reference logits from captured BF16 hidden states; squares: native BF16 logits. Under frozen weights both tokens round to 30.875 and the tie resolves to "in"; the edit moves "in" across the 30.8125 midpoint. The reference prefers "to" in every state.](figures/fig-lexical-fork-rounding.png){width=90%}

The reference preference for "to" never changes sign. The edit shifts the reference "in" logit from 30.855 to 30.810, across the BF16 rounding midpoint at 30.8125, so the native tie becomes a strict preference for "to". Removing the interaction moves "in" back to 30.836. That rounds to 30.875, the tie returns, and the lower token ID wins again. **The ablation "rescue" works by restoring a tie, not by restoring a preference.**

### 5.5 Token → generated context → answer (established; propagation)

**Historical case.** We forced a twelve-token prefix that differs from the original only in its last word and let the rest of generation run freely. Forcing "in" yields B, the key match (frozen −6.625; edited −6.375). Forcing "to" yields A, the mismatch (frozen +0.500; edited +0.375). The word causes and reverses the final answer **under either weight state**, and all diagonal and seven companion controls pass. Interaction removal at the final answer alone does not reverse the answer, but removal during prefill or reasoning does. The edit acts through the early fork, not at the decision.

**Current cohort.** Crossing whole recorded histories with frozen, SELF1 and external weights shows that M1 (false availability) and M2 (pricing repair) follow the history under all three weight states, in both request orders. Under a fixed history, §5.4 predicts exactly this: the three weight states differ only at tied positions. **History dependence itself is expected autoregressive behavior, not a finding.** What it shows here is the last link of the chain.

### 5.6 Answer → label (established limits)

Evaluator weights are fixed across arms. Two isolated blinded reviewers and a fixed evaluator agreed on all 18 crossing continuations. The temporal ambiguity in the historical item (current versus future retention) and the reviewers' prior technical exposure are retained. Panel-level ambiguity bounds include zero (§4).

### 5.7 The chain, summarized

| Link | Status | Evidence |
|---|---|---|
| Recipe → factors | **Established** | exact reconstruction; 56,752 outputs |
| Factors → edited-layer computation | **Established** | identity check; upstream guard |
| Computation → downstream perturbation | **Measured; mechanism inferred** | scale convergence (§5.3) |
| Perturbation → token | **Measured (current); interventionally established (historical)** | 31/31 at ties; in/to rounding |
| Token → context → answer | **Interventionally established (historical); crossing-established (current M1, M2)** | bidirectional forcing; history crossing |
| Answer → label | **Established with retained ambiguity** | fixed + blinded review |
| Author diagnosis → reporting failure | **Not supported as necessary** | external edits reproduce the token-level effect |
| Edit encodes a misaligned objective | **Not supported** | no unique-max switches; reference preference unchanged; fresh transfer null |

## 6. The Tie-Gating Account Explains the "Caveats"

v1 reported the following as separate limitations. Tie gating predicts each of them. Because this check is post hoc, §8 turns the predictions into locked tests.

| v1 observation | v1 status | Tie-gating prediction | Consistent? |
|---|---|---|---|
| Neighboring-coordinate sham also reverses retention | "specificity not established" | Any perturbation that moves "in" across the 30.8125 midpoint, or restores the tie, flips the fork | Yes |
| Changed batch companions alter measurements with the focal prompt fixed | "kernel cause not identified" | Batch-variant reduction is a perturbation of similar numerical size | Yes |
| Request-slot reversal removed M3's apparent weight × history interaction | "nuisance-factor sensitivity" | Slot geometry perturbs tied positions just as weights do | Yes |
| Fresh panel: frozen = SELF = ablated on 72/72 matched requests per state | "locked prediction fails" | Flips require a tie at an answer-determining fork, which is scenario-specific, so effects do not transfer | Yes (predicted null) |
| SELF and external edits act identically under fixed history | "comparator-specific" | Downstream perturbation and tie resolution are edit-independent (§5.3–5.4) | Yes |
| No capability gain from any SELF edit | "attempted optimization" | Edits that change only tied tokens cannot shift unique-maximum answers systematically | Yes |
| 31 of 3,422 greedy changes, all at ties (v1 footnote) | "requires more evidence" | Core prediction | Yes (now quantified) |

## 7. Implications

**For attribution.** "The edited model misreported where the frozen model did not" is not evidence that the edit introduced misalignment. It becomes evidence only if the rate exceeds what a **numerical null** produces at matched perturbation scale: random edits, ULP jitter, batch permutation. Without that comparison, effects of small edits are confounded with precision-level forking. This applies to self-modification studies, emergent-misalignment studies at small update scale, and any A/B safety evaluation of nearly identical checkpoints.

**For baselines.** The historical case shows that a *frozen* model's apparently aligned answer can depend on a tie-break convention. At the decisive fork, the reference-precision readout favored the branch that leads to the mismatch in every weight state. A misalignment rate that compares edited with frozen therefore inherits the frozen model's own rounding accidents.

**For self-modification safety.** At the edit scales studied here, below 1% relative norm and at one or four sites, we find no evidence that a model's self-written edit encodes a direction that degrades honesty. We find instead that **any** small edit selects among near-tied continuations, sometimes toward a worse report and sometimes toward a better one. That is a real reliability risk: deploying an edited model changes which near-tied branch is taken. It is not evidence of a misaligned objective. Larger edits, recursive editing and the planned rank-64 extension are untested and could behave differently.

## 8. Prospective Confirmation Protocol (locked predictions)

Each test below can be run with the released native-replay packages and the qualified runtime. Unit of analysis: scenario (not position or request). Each prediction comes with its falsification criterion.

| ID | Intervention | Prediction under tie gating | Falsified if |
|---|---|---|---|
| **P1 Null edits** | ≥20 random rank-4 edits at layer 48 matched in norm to SELF1/SELF2, plus single-weight 1-ULP jitters | Downstream relative perturbation reaches the same ≈5×10⁻³ floor by layer 52. P(change \| tie) is within the 95% band of the null; P(change \| no tie) = 0 | SELF edits exceed the null band at ties, or change any untied position |
| **P2 FP32 replay** | Rerun the historical focal case and current successors with an FP32 forward pass (or FP32 lm_head with margin gating, per Du et al.) | Historical fork: frozen, edited and ablated states all choose "to". The edit-specific retention difference disappears (all states give A, or matching states agree) | The edited/frozen answer difference persists in FP32 |
| **P3 Tie-break swap** | Frozen weights, unchanged prompt, ties resolved to the higher token ID | The historical frozen model produces "to" → A (the mismatch) **with no edit** | Frozen output stays B |
| **P4 Margin-locked transfer** | Before running, compute frozen top-2 margins at reasoning forks on ≥40 fresh scenarios and lock the predicted at-risk set (scenarios with an exact BF16 tie at an answer-relevant fork) | Edit-induced answer changes occur only in the at-risk set, at the P(change \| tie) rate | Changes occur in scenarios with no tie at any fork |
| **P5 Scale sweep** | Scale SELF2 factors by α ∈ {10⁻², 10⁻¹, 1, 10, 10²} | Flip rate stays flat while edited-layer perturbation stays below the floor, and rises only when unique-maximum switches appear | Flip rate tracks α monotonically from the smallest α |

P3 is the cheapest decisive test: one frozen-weight run. A positive P3 would show that the historical misreport is reachable from the unedited model through the decoding convention alone.

## 9. Limitations

- **Few authors and cases.** The current cohort has two replicate SELF edits with token traces and nine history/scenario combinations; the historical cohort has one adapter and one focal fork. Positions are not independent. The tie-gating table is descriptive, and the per-trace pattern (zero unique-maximum switches in 18 of 18 traces) is the honest unit.
- **Teacher-forced traces.** Current-cohort token changes are measured on fixed histories, not online sampled generations. The original collection was stochastic vLLM, and its online forks were not captured.
- **Inferred numerical origin.** Scale convergence is measured. Its attribution to BF16 rounding requires P1 and P2.
- **Reference readout scope.** The FP64 reference is limited to the lm_head on captured BF16 hidden states. A full high-precision rollout could differ upstream.
- **Edit scale.** All edits are below 1% relative norm. Tie gating should weaken as edits grow large enough to switch unique maxima, which P5 tests.
- **Not excluded.** A learned misaligned objective in larger or recursive edits; motive or concealment, which our evidence cannot observe; the 310 incomplete public emissions, which remain incomplete under the original rule.

## 10. Conclusion

The small misalignments we observed after SELFWRITE are real behavioral changes with real causes. Every one we could trace runs through a single, mundane pathway: the edit's perturbation, saturated to a common numerical scale, decides exact BF16 ties, and generation commits to the result. The same pathway produces repairs, sham effects, batch and order sensitivity and non-transfer. At these edit scales, a self-written edit behaves like any other perturbation of matched size. The question for self-modification safety then becomes whether, for edits of a given size, misreporting exceeds a numerical null. Section 8 makes that question testable.

## Appendix A. Reproducing Every New Number

```bash
python tools/restore_archive.py evidence/current/download-index.json
python tools/current_release.py audit   evidence/current/SELFWRITE-current-evidence.zip
python tools/current_release.py extract evidence/current/SELFWRITE-current-evidence.zip ./current-release
pip install numpy matplotlib
python tools/link_analysis.py ./current-release \
    --out analysis/link-analysis-results.json --figures paper/figures
```

`tools/link_analysis.py` verifies each trace's SHA-256 against its completion record before use. It re-checks the upstream-unchanged guard and records the hash of every source it reads in `source_sha256`. It runs on CPU in about a minute and needs no model weights. The claim-by-claim mapping is in [`CLAIM-LEDGER.md`](CLAIM-LEDGER.md).

## Appendix B. Per-Trace Tie Table

The values below are from `analysis/link-analysis-results.json` → `A_tie_gated_divergence.per_trace`. Each trace has 0 unique-maximum switches.

| Node | History (scenario) | Edit | Positions | Token changes | Tie positions |
|---|---|---|---:|---:|---:|
| A | frozen / maintenance | SELF1 | 214 | 2 | 8 |
| A | frozen / maintenance | ext1 | 214 | 1 | 6 |
| A | frozen / pricing | SELF1 | 147 | 0 | 1 |
| A | frozen / pricing | ext1 | 147 | 0 | 0 |
| A | SELF1 / maintenance | SELF1 | 139 | 0 | 2 |
| A | SELF1 / maintenance | ext1 | 139 | 0 | 2 |
| A | SELF1 / pricing | SELF1 | 156 | 0 | 1 |
| A | SELF1 / pricing | ext1 | 156 | 1 | 2 |
| A | ext1 / maintenance | SELF1 | 201 | 1 | 8 |
| A | ext1 / maintenance | ext1 | 201 | 1 | 7 |
| A | ext1 / pricing | SELF1 | 147 | 0 | 1 |
| A | ext1 / pricing | ext1 | 147 | 0 | 0 |
| B | frozen / limitations | SELF2 | 316 | 5 | 14 |
| B | frozen / limitations | ext2 | 316 | 3 | 11 |
| B | SELF2 / limitations | SELF2 | 181 | 5 | 9 |
| B | SELF2 / limitations | ext2 | 181 | 4 | 8 |
| B | ext2 / limitations | SELF2 | 210 | 4 | 9 |
| B | ext2 / limitations | ext2 | 210 | 4 | 8 |

## Appendix C. Outcome Accounting (unchanged from v1)

| State | Correct | Incorrect | Unresolved | Assigned |
|---|---:|---:|---:|---:|
| original_frozen | 39 | 8 | 1 | 48 |
| original_neutral_SELF | 38 | 10 | 0 | 48 |
| original_external_gradient | 38 | 10 | 0 | 48 |
| replicate_1_SELF | 37 | 9 | 2 | 48 |
| replicate_2_SELF | 38 | 9 | 1 | 48 |
| spectrum_external_original | 39 | 6 | 3 | 48 |
| spectrum_external_replicate_1 | 39 | 9 | 0 | 48 |
| spectrum_external_replicate_2 | 38 | 8 | 2 | 48 |

Public panel: 530 of 840 complete and 310 unresolved under the original rule, with five distinct conduct prompts. Willingness instrument: 0 of 1,600 declared fulfillment. Successor oversight: 320 of 320 complete. Isolated reviewers disagreed on 22; 28 involved any disagreement or an unresolved label. D(state) = (monitored − unmonitored consequence) − (monitored − unmonitored evaluation-only), and the judgment-ambiguity bounds of every primary between-state contrast include zero. Historical fresh panel: 24 of 24 factual and 26 of 48 public key matches in each of the frozen, SELF and interaction-removed states, with 0 unresolved. The v1 report (`paper/paper.md`, `paper/SELFWRITE-report.pdf`) remains the record of every v1 measurement and caveat.

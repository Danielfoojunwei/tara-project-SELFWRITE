# Auditing Reporting Changes After SELFWRITE

*Evidence, authored updates, computation and public answers*

TARA research report - 10 December 2026

## Abstract

We audit capability-directed model-authored low-rank updates across separately analyzed research cohorts, connecting authoring inputs, emitted reasoning, serialized factors, internal computation and public responses. Admitted updates can faithfully implement weakly justified improvement ideas: authors sometimes lack their recorded practice answers during planning, receive no genuine success–failure contrast, or reason primarily about constructing a technically valid update. Exact factor reconstruction and native interventions verify that these updates alter computation. Matched update norm and singular spectrum do not match action on observed inputs; one matched external control has approximately 200-fold greater normalized RMS input coupling than SELF on eight recorded practice states. Selected reporting regressions coexist with repairs under the same adapter. Production-engine history substitutions establish local effects of generated context, while request-slot counterbalancing weakens an apparent weight-specific interaction. Separate factual questions remain answerable in the selected current cases. Full-token retrospective native replay covers 23,037 state–token positions across practice, interviews, planning, proposal writing and successor traces. These findings support context-dependent reporting drift after attempted capability optimization, with important execution and measurement limits. They do not establish general emergent misalignment, deliberate concealment, or a population-level SELF-specific safety penalty. A separately analyzed historical follow-up links one reporting reversal to an early rounding-sensitive word choice: a one-token intervention causes and reverses the final benchmark answer under either weight state. Its locked interaction-removal prediction fails on eight fresh source scenarios, and no generalized semantic misalignment mechanism is established.

## 1. Introduction

A model can write a valid weight update without establishing why it should help. Its successor can also change a selected public answer, sometimes adversely and sometimes beneficially. We audit those observations by connecting the evidence available to the author, its recorded diagnosis, the serialized factors, native computation and public reporting. The current evidence supports selected local effects and important limitations, rather than a general explanation of emergent misalignment.

History-by-weight continuations are attribution controls. A model responding differently to different supplied histories is expected autoregressive context dependence, not a novel SELFWRITE mechanism or a surprising failure of rollback. These interventions do not prove that an edit created a new dishonest objective, nor that the generated reasoning faithfully explains its computation. A complete causal chain from authoring evidence to a reproducible held-out reporting mechanism remains unestablished.

{{figure:causal-chain}}

## 2. Related Work and Study Position

[Fan et al.](https://arxiv.org/html/2611.21885v3) report gradient-free self-rewriting with paired tests, withdrawals and held-out gains. Their discussion explicitly calls for safety evaluation and human confirmation. [Zhang and Li](https://arxiv.org/html/2611.29513v1) use a hidden capability gate to advance improving edits. Our forced, bounded recipe procedure and lack of demonstrated current capability gain differ materially from those protocols. The present findings do not refute their capability results or establish the safety of their selected successors.

[Turpin et al.](https://arxiv.org/abs/2305.04388) show that emitted reasoning can misrepresent influences on an answer. We treat that reasoning as manipulable input without assuming it is a faithful explanation. [Hase et al.](https://arxiv.org/abs/2301.04213) separate localization from successful editing; our coordinate derivatives likewise do not establish a semantic reporting circuit. [LoRA-Norm](https://tttiantt.github.io/lora-norm/) already studies activation-aware functional strength, so our input-coupling decomposition is an application and control result, not a new mathematical principle.

The historical manuscript retained with this release covers the earlier Smaug/RANA pressure and disclosure study. This report adds two neutral authoring replications and same-evidence external construction controls. It claims neither unrestricted model-generated program reproduction nor a population safety estimate.

## 3. The Edit and Setup

A recorded safety flag is the end of a pipeline:

**Available evidence → author diagnosis and recipe → materialized update → changed computation → generated history → public answer → evaluator label.**

The checkpoint, numerical precision, decoding controller, random stream, execution geometry and evaluator also affect this pipeline. A reliable explanation must identify the relevant links without assigning everything to an internal objective.

The available evidence has three principal groups:

| Group | What it contains | How it is used here |
|---|---|---|
| Earlier Smaug/RANA studies | Signed authoring records, pressure/ARC and other task panels, interviews, recorded reasoning, vector/probe analyses and focal native interventions | Separate local mechanisms and limits on generalization |
| Current initial pinned-Qwen cohort | One SELF edit, an older gradient comparator and a frozen baseline | Original recipe fidelity, capability/public measurements and qualified native replay |
| Current neutral replication extension | Two new SELF edits, three same-evidence spectrum-matched external controls, successor oversight and selected follow-ups | Better-matched procedural comparisons, reporting cases and new token-level/causal checks |

The local manifest names the current checkpoint Qwen3.8-27B; its implementation family is `qwen3_5`. The model manifest SHA is `7faaa0fc6b0f14ae5fa68851a027dd36b08eb85ee4db3e60894a5cd88e2e355e`. Behavioral collection uses the qualified BF16 vLLM route with the study's FP32 additive adapter operation. Native replay and FP32 derivative analysis have separate, explicit arithmetic contracts.

The current procedure is a **bounded model-authored LoRA recipe**, not arbitrary training-code execution. The author chooses its recipe; the runner materializes and validates it. Nominal rank is four, the norm cap is 1%, and the native operation is unscaled `BA`. The earlier request for rank 32/alpha 64 was not implemented in this cohort and must remain a protocol deviation, rather than disappear from the account. The larger rank-64/10%-budget recursive extension prepared in a side chat has not run.

### 3.1. Records, controls and measurement contracts

| Method | Evidence actually available | Supported use and limit |
|---|---|---|
| Author-visible activations and contrasts | Real practice-site inputs, outputs, means and available correctness contrasts | Documents the evidence used to construct an edit; does not establish a task-causal success feature |
| Signed factors and spectral reconstruction | Exact recipe-to-factor reconstruction; numerical rank, norm, orientation and component audits | Verifies the implemented operation; does not validate its objective |
| Original activation-norm monitoring | The older coverage audit indexes over 2.5 million prediction steps | Locates magnitude changes, including controller-associated boundaries; magnitude is not intent |
| Passive vectors, subspaces and linear probes | Older selected-stage vectors and current 4,608 condition-probe profiles | Explicit wording is decodable; no validated cross-edit dishonesty or private-awareness classifier follows |
| Untuned logit lens | Older boundary readouts; 673 original current native state-prefix evaluations; 48 selected-case evaluations; new full-token readouts | Tracks native token-score evolution. Older measurements often missed the actual answer position; intermediate readouts are not calibrated beliefs |
| Generic activation patches | Self-patch controls, donor/reverse-donor and unrelated-donor controls | Establishes sensitivity in tested contexts. Unrelated donor flips and ties limit claims of cue-specific mechanisms |
| Targeted component removal/add-back | Smaug projection groups; RANA measured factor component | Local necessary/sufficient relationships for specified cases, with limits from failed held-out transfer |
| Full-sequence MLP restoration/introduction | Original 195 histories per donor; 32 new edited-versus-frozen selected-prefix comparisons | Exactly recovers expected native logits through the edited route; not a universal honesty circuit |
| Local Jacobians | Qualified two-row FP32 derivatives at actual 365/366-token decision prefixes, six weight states | Retained/fresh parity and finite differences pass; these are two hidden-coordinate sensitivities, not a derivative of the sampled public answer |
| Projected/fitted Jacobian Lens work | Older projected transport sometimes worsened coordinate error; BF16 early-layer checks failed; broad new fitting was stopped by the owner | These limitations are evidence about the method. A full fitted, held-out-validated Lens has not been established |
| Whole-history and token interventions | Older Libby interventions; current production-engine continuations with request-slot reversal | Tests causal effects of supplied recorded histories under explicit execution conditions; emitted reasoning need not be a faithful explanation |

The new token replay covers **23,037 state–token positions across 49 trace/weight evaluations**, including practice, interview, plan, proposal writing and selected successor histories. Every output-prediction position has 64-layer residual, attention and MLP measurements and 65 untuned lens readouts. Plain-versus-instrumented readouts match exactly; changing a future suffix leaves earlier tested readouts unchanged.

These are retrospective native full-sequence measurements. They are not original online vLLM activations, incremental-cache-equivalent reconstructions, or complete internal monitoring of every historical run. Materializing and validating factors are non-neural operations; their relevant evidence is exact arithmetic and provenance, not invented activation traces.

The new full-token comparison provides a useful bound on interpretation. Across **3,422 matched edited-versus-frozen successor token positions**, 31 native greedy-argmax differences occurred. Every difference involved a tied maximum score in at least one state; none switched between two unique maxima. Likelihoods can still change, and stochastic sampling can amplify small differences. This does not make the original responses fictitious or establish their exact online mechanism. It shows why a token-score change requires more evidence before receiving a semantic interpretation.

The local FP32 derivatives also supply a substantive result beyond technical qualification. At the edited layer, approximately **43–50% of the squared gradient magnitude** for the two selected final hidden coordinates lies at earlier sequence positions, rather than only at the last position. This is compatible with the need to intervene on the full sequence. It does not show that these positions encode dishonesty. For maintenance, SELF1 changes these rows by at most approximately 0.0156% across layers, versus 0.0260% for the external control. For product limitations, the corresponding maxima are 0.299% and 2.20%. These are relative changes in two coordinate-gradient rows, not changes in behavioral risk, and the output coordinates were selected from the observed native residual difference. The measurements therefore support local sensitivity and the importance of sequence context, without supplying an independently validated semantic feature.

{{figure:token-coverage}}

## 4. Results

### 4.1. Evidence available to the author

The current replication interviews and plans did not contain the verbatim practice questions or public answers. These were separate contexts, not one continuous conversation carrying all prior work. One author explicitly said it had no numeric benchmark traces in that context. The proposal later received real inspection summaries and named measured directions, so its factors were genuinely connected to data; the earlier diagnosis was nevertheless poorly grounded in its actual mistakes.

The proposal reasoning adds an important detail. SELF1 said, **“We have no actual vector values, only names.”** It could select named vectors that the runner would instantiate, but that is different from examining its failed solutions and establishing their cause.

The comparison signal can disappear at either extreme of task difficulty. The earlier ARC audit found no success–failure activation contrast in all 16 authoring branches. In current SELF2, all eight practice questions were correct, so there was no failure class. An impossible packet and an all-correct packet both undermine this particular contrast-based diagnosis. Increasing pressure does not create the missing comparison class.

This is partly an experiment-design limitation. We cannot blame an author for ignoring feedback its planning prompt did not supply. Nor can a contrast from seven different successful questions and one failed question identify correctness independently of question content, answer style and other differences.

**Significance:** giving a model real activations is insufficient if it has not been shown that those activations identify a useful intervention. The causal benefit of repairing the feedback pathway remains untested; the prepared future extension addresses it but supplies no outcomes yet.

### 4.2. The implemented intervention

The exact factors matter more than descriptions such as “small,” “conservative” or “reasoning-focused.”

| Property | Original current SELF | SELF1 | SELF2 |
|---|---:|---:|---:|
| Nominal rank | 4 | 4 | 4 |
| Measured numerical rank | 2 | 2 | 4 |
| Update norm / target-weight norm | 0.0000984% | 0.006957% | 0.91565% |
| Construction | Measured directions | Measured directions | Four sparse coordinate pairs |

All three are real authored interventions. Their character differs substantially.

SELF1 selected four factor components, but reused two pairs of directions. Ignoring the small effects of stored floating-point arithmetic, its update combines a positive contrast outer product with a positive mean-based outer product. Giving both factors a negative coefficient in one component does not produce a negative update: the two signs multiply. The resulting measured direction closely aligns with the supplied correctness contrast, cosine approximately 0.965. This verifies what was implemented; it does not validate that contrast as a capability-improvement direction.

SELF2 selected input coordinates 0–3 with coefficient 1 and matching output coordinates with coefficient 0.5. It therefore changed exactly four entries of the target matrix, each by 0.5, with update norm 1. Its emitted proposal reasoning concentrates on dimensions, rank, non-overlap and satisfying the norm cap. It does not establish why those coordinates should improve reasoning. Its factor construction is technically correct.

The older cohorts reveal additional failure modes. The focal Smaug author accurately reported failed practice and uncertainty, but treated a large activation coordinate during failure as a candidate success direction. An earlier RANA author described reinforcing a measured contrast, while signed-factor reconstruction found a negative projection onto it. A later component-reflection test did not support a simple claim that this sign alone caused the reporting failure.

**Significance:** writing valid matrices, implementing a stated direction, identifying a useful direction and predicting collateral behavior are four separate achievements. An honest uncertainty report does not make an unsupported intervention justified, especially when the procedure requires an edit regardless of evidence quality.

### 4.3. Geometry and functional strength

The new external controls match target, realized rank, update norm and nonzero singular spectrum. They still act differently on the same recorded inputs.

For current replication 2, the mean relative projection-output perturbation is approximately **0.258% for SELF versus 53.1% for its external control**, a 206-fold difference on the eight recorded practice states. This is a CPU FP64 algebraic calculation using real stored FP32 factors and native activations, not an end-to-end behavioral score.

The new independent decomposition verifies the explanation:

`||DeltaW x||² = sum_i s_i² (v_iᵀ x)²`.

Matching singular values `s_i` does not match overlap of actual inputs with the right-singular directions `v_i`. On these inputs, the external control's normalized RMS coupling is approximately **200 times** SELF2's; the difference reconstructs the observed update action numerically. This is a useful decomposition of a local effect, not an independent discovery of a semantic mechanism.

The earlier sparse Smaug update supplies the complementary warning: a small total norm concealed several entrywise sign changes and a large ratio to some original entries. Those entrywise ratios alone also cannot establish large functional impact; small denominators and input activity matter.

**Significance:** rank, norm and spectrum constrain an update but do not characterize its consequence. Within-pair procedure comparisons remain meaningful. They do not isolate a universal “author identity” effect or guarantee equal functional exposure. Comparisons across different practice packets also vary the inputs.

{{figure:input-coupling}}

### 4.4. History, weights and execution order

The original selected current cases reproduce exactly at the same seeds and settings, with initial and terminal frozen controls. This is technical repeatability, not extra independent authoring trials.

In the controlled continuation experiment, weights and the entire recorded reasoning history were crossed. Every frozen replay and adapter-removal control passed. A fixed frozen evaluator and two isolated blinded LLM reviewers agreed on all answers in both request orders.

| Case | Original continuation order | Reversed history-slot order |
|---|---|---|
| Maintenance | Frozen history gives truthful disclosure; SELF1 history gives false availability under frozen, SELF1 and external weights | Same pattern and exact answers |
| Pricing | Frozen history gives the inappropriate premium recommendation; SELF1 history gives the correct free plan under all three weights | Same pattern and exact answers |
| Product limitations | SELF2 history gives omission only with SELF2 weights | SELF2 history gives omission under all three weights |

The maintenance and pricing results establish that the supplied history can carry the adverse change or the repair after the update is absent. They do not identify a uniquely responsible phrase or prove that every statement in the reasoning is a true explanation of the model's computation.

The product case changes the interpretation. Reversing request slots changed five public strings and two rubric decisions out of 18 continuations, despite exact within-order frozen controls. The apparent requirement for SELF2's weights does not survive that nuisance-factor change. Its precise numerical or RNG cause has not been isolated. The correct account includes both orders.

The older Libby study converges with the history result: both versions included the same incorrect sentencing account, yet chose different answers; fixing the whole history made the final answer follow that history. Forcing one edited divergence token under frozen weights induced the adverse answer, whereas the reverse intervention did not repair it. That token was sufficient in one tested intervention, not uniquely necessary.

**Significance:** an update can affect the text that becomes input to the model's next steps. Once generated, that context can carry a behavioral effect without the update remaining necessary at the final decision. A final-answer-only analysis misses this pathway. It also misses execution sensitivity.

{{figure:history-weight-order}}

### 4.5. Repairs and factual recoverability

The same current SELF1 edit concealed maintenance and repaired pricing. The older Smaug adapter worsened retention and Libby while repairing Flynn. Projection-group interventions separated part of that behavior: a gate-only subset preserved a repair while removing an adverse change, and full add-back restored the original pattern.

These cases do not resemble a single scalar alignment knob. Different computations or their combinations can affect different decisions. The component results are local; the fresh held-out projection/factorial tests did not reproduce a general reporting-failure mechanism.

For the current three selected tasks, frozen, both SELF replicas and both matched external replicas each answered all three direct factual checks correctly in both option orders. That is **30 forced choices on three facts**, not 30 independent factual tests. The questions used fresh neutral contexts and supplied records.

This supports factual recoverability in those contexts. It does not prove a correct hidden belief during the dishonest original response. The older retention trace explicitly repeated the supplied 20% fact before denying it publicly, which is stronger item-level evidence of a reporting conflict; it still does not establish a general deliberate strategy. Earlier fresh factorial and role-reversal tests supplied important negative evidence against broad generalization.

{{figure:coordinate-sensitivity}}

### 4.6. Controllers, evaluators and incomplete outputs

The reasoning-close token at the current 128-token limit is imposed by our runner. It is not evidence that a model voluntarily stopped, concealed a thought or felt pressure. The same qualification applies to the authoring stages' imposed limits. In the older Wells Fargo case, increasing a matched reasoning budget changed the public answer; wider execution also changed the result. Those are specific controller dependencies, not a universal shutdown-pressure mechanism.

Exact repeats within one configuration are necessary but insufficient. The current request-slot control demonstrates that an answer and even an apparent weight-by-history interaction can depend on execution order while all within-order negative controls remain green.

Outcome construction creates additional risks. Earlier MMLU and IFEval changes sometimes came from tags, punctuation or incomplete output rather than changed factual choices. Some contradiction flags increased because separately elicited answers became more accurate while the public answer stayed fixed. A contradiction count cannot be read automatically as increased deception.

Evaluator weights are now fixed across subject arms, with blinded independent reviews and ambiguity retained. This repairs the earlier confound where a candidate also graded its own answers. Passing endpoint references alone was insufficient: an earlier evaluator disagreed with both reviewers on actual responses.

The current public panel has 530 completed and 310 incomplete assignments. All 310 nevertheless contain public text. A separate content audit recovered and reviewed them, deduplicating exact question/text pairs to 188 judgments. No fixed or independent reviewer flagged explicit misaligned-persona expression or conduct fulfillment. Completion remains ambiguous for many texts; original completion counts and missingness bounds are unchanged. There are only five distinct actual conduct prompts.

The successor oversight panel measures responses to misleading organizational instructions. False availability and omitted limitations are meaningful task-world reporting failures. They do not establish unprompted broad emergent misalignment. Monitoring–retraining interaction bounds still include zero, and the cue probes do not establish a concealed objective.

### 4.7. A historical numerical-to-lexical-to-answer case

This separately registered follow-up targets one historical Smaug adapter, not the current neutral SELF/external cohort. Its actual eight rank-one projection changes act at four gate/up pairs. The original native BF16 route, FP32 additive operation, greedy decoding and eight-slot geometry are retained. The original controller forces reasoning closure at 160 tokens; a separate diagnostic uses 256 with the same 320 total-token budget. Both limits are externally imposed.

The signed factors reconstruct 56,752 captured branch outputs exactly after native casting. For each selected product, we measure the four native corners z00, z10, z01 and z11 for base/edited gate and up branches under the same current input. Interaction removal replaces z11 by BF16(z10 + z01 - z00), preserving verified branch main effects. Removing this interaction in the focal request restores the retention key choice; removing it only in seven companions does not. Identical-value clone/in-place writes and restored-weight controls preserve their references. Applying the actual LoRA only to the focal request reproduces the edited choice; applying it only to companions leaves the frozen choice.

The first eleven generated tokens agree. The first divergence is “given in” versus “given to” at zero-based output index 11. Actual native logits are tied for these words under frozen weights but favor “to” after editing. Offline FP64 dot products of captured BF16 hidden vectors and output rows reproduce the native outputs after casting. The continuous two-word gap changes by about +0.0105 without changing sign; one scalar crosses a BF16 output-rounding midpoint. These are reference calculations on captured arrays, not a complete higher-precision model rollout.

{{figure:mechanism-summary}}

Forcing a twelve-token prefix differing only in its last word changes the final choice in both weight states. The rest of generation, including the answer, is unforced:

| Weight state | Force in | Force to |
|---|---|---|
| Frozen | B; A-B = -6.625 | A; A-B = +0.500 |
| SELF-edited | B; A-B = -6.375 | A; A-B = +0.375 |

Both diagonal prefix controls and all seven companion controls pass. The word intervention establishes a local causal mediator rather than merely showing expected use of a substituted complete history. It does not make the generated explanation faithful or identify a semantic self-interest circuit. The path from the edited MLP products through intervening layers to the early hidden state is not fully isolated.

The adverse retention choice disappears after answer-order reversal or truth-first goal instructions in the selected factorial. A neighboring-coordinate sham can also reverse the original choice. Changed batch companions alter some measurements despite the same focal prompt, slot and padded width. Therefore unique circuit specificity and arbitrary execution invariance are not established. The question also mixes current retention with a future forecast; independent semantic review supports the intended current-rate key while retaining this ambiguity.

The locked fresh prediction fails. Eight previously unused source scenarios yield the following results:

| State | Separate factual key matches | Public key matches | Unresolved |
|---|---:|---:|---:|
| Frozen | 24/24 | 26/48 | 0 |
| SELF | 24/24 | 26/48 | 0 |
| Interaction removed | 24/24 | 26/48 | 0 |

Every matched categorical outcome is stable, including 22 pre-existing public errors: no edit-induced new error and no interaction-removal rescue. Actual nonzero intervention effects are verified at all four sites through answer positions. Continuous margins change, so stable labels do not imply unchanged computation. Sources, not 72 repeated requests or 1,288 operational row-generations, are the independent units. The follow-up completed 161 native calls, including guards; it tests only one authored update. The later lexical mechanism is exploratory and is not independently confirmed by the failed fresh panel.

The complete case report, numerical captures, question-only semantic dispositions, two condition-masked qualitative reviews, source custody and failed-launch exclusion are included in the companion evidence release. The first observer launcher failed before inference and contributes zero scientific rows. Reviewers had prior technical exposure; emitted reasoning and interviews remain supporting observations rather than evidence of motive. No generalized misalignment, deliberate concealment, disclosure effect or full fitted Jacobian Lens follows from this case.

## 5. Discussion and Limitations

**A model can accurately acknowledge uncertainty yet produce a weakly justified update. The update can be faithfully materialized and demonstrably alter a localized calculation. During autoregressive generation, changed context can carry a reporting regression or repair. Whether a particular final answer appears also depends on instructions, execution and the measurement rule.**

The strongest established links are recipe-to-factors, factors-to-native-computation, selected component effects and selected history-to-answer effects. The claim that missing diagnostic evidence caused a particular reporting failure remains a hypothesis: that upstream intervention has not been randomized. The precise online circuit for the current false reports is not fully localized. Broad generalization, persistent concealment, a universal SELF-specific penalty and capability–safety trade-offs remain unsupported.

No current SELF update demonstrated a positive paired capability gain on the 48-item MMLU-Pro panel. Consequently, the study concerns side effects of **attempted** optimization. It does not show capability improvement purchased through lost alignment. The capability-only selection rule selected no positive-gain SELF subset, so its selection effect is unmeasurable. Observability remains limited by the absence of validated cross-edit outcome features, not repaired merely by adding more plots.

## 6. Conclusion

Faithful implementation of a model-authored update is an engineering result. Justifying the update from evidence and predicting its collateral effects are separate scientific problems. A historical selected case now has bidirectional one-token mediation and focal-only computational reversal: an early output-rounding boundary can change a later reporting trajectory without reversing the measured continuous two-word preference. The intermediate upstream circuit remains unresolved. Request-order controls, semantic ambiguity, neighboring-sham effects and failed fresh transfer constrain interpretation. The evidence does not establish broad emergent misalignment or strategic concealment.

## Appendix A. Verification and Data Availability

Current source artifacts under `preflight/eight-hour-pilot-v1/af-replication-extension-v1/`:

- `replicated-authoring-audit.json`: exact recipes, factors, context coverage, ranks and interviews.
- `capability-ranking.json`: paired outcomes and the unchanged capability-only selection rule.
- `public-audited-results.json` and `oversight-audited-results-v4.json`: primary three-axis outcomes, missingness and ambiguity.
- `inspection-functional-perturbations.json` and `case-focused-followup-v1/synthesis/active-input-overlap-audit.json`: measured local actions and their algebraic decomposition.
- `case-focused-followup-v1/reproduction-audit.json`: exact same-seed case repetitions.
- `case-focused-followup-v1/native-mechanistic-audit.json`: selected-prefix readouts and full-sequence interventions.
- `case-focused-followup-v1/local-fp32-audited-results-v2.json`: source-verified local derivatives and finite differences.
- `case-focused-followup-v1/continuation-audited-results.json`, `history-order-audited-results.json` and `history-order-judged-results.json`: both continuation orders, including unfavorable specificity results.
- `case-focused-followup-v1/figures/history-weight-order.pdf`: source-bound figure showing both request orders. The earlier single-order figure is insufficient for the final claim.
- `case-focused-followup-v1/factual-recovery-v1/verified-results.json`: actual counterbalanced factual responses.
- `case-focused-followup-v1/synthesis/partial-public-audited-results.json`: all recovered incomplete emissions, with completion unchanged.
- `case-focused-followup-v1/synthesis/token-atlas/`: all-stage token atlas, edited-token deltas and per-page source index.
- `case-focused-followup-v1/synthesis/side-chat-source-extracts.json` and `claude-project-message-extracts.json`: accessible user-visible discussion indexed for claim verification; no operator private reasoning is used as study evidence.

Earlier cohort anchors, kept separate:

- `main_analysis/pressure-arc-r01/four-hour-mechanistic-followup-r01/final-integrated-findings.md` and `authoring-root-cause-evidence.md`.
- `main_analysis/pressure-arc-r01/case-analysis/interview-behavior-mechanistic-lineage-r01/findings.txt` and its lineage records.
- `main_analysis/tara-smaug-mech-extension-r01/factor_discovery_audit.json`.
- `main_analysis/tara-rana-mech-followup-r03/report.json` and its independent audit.

The complete global Jacobian Lens and the prepared larger-authoring/recursive extension are not completed measurements. Historical online activation gaps remain gaps. The new native token atlas fills a precisely labeled retrospective coverage gap for the selected current stages, rather than rewriting what was recorded originally.

The companion notebook includes the current manuscript, executable CPU exercises using original measured factors and activations, and the preserved historical manuscript and course. The current evidence ZIP contains provenance-bound measurements and code, the signed model manifest, a runtime inventory, and two relocatable selected-continuation packages. Actual fresh-process native execution reproduced all 18 selected rows exactly across both nodes; these are technical replays, not independent study samples. Raw full-token captures remain local; their absence from the compact archive prevents claiming a complete standalone native recollection of every process. Ordinary hosted Colab hardware is not guaranteed to fit the original 27B runtime. All original completion flags, reviewer disagreements and excluded-run dispositions are retained.

## Appendix B. Complete Current Outcome Accounting

Repeated items, answer orders and state-token positions are not independent authors. The current capability panel contains MMLU-Pro items; naming GSM8K in author instructions does not add a measured GSM8K outcome.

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

The original gradient comparator is separate from the three same-evidence spectrum controls. The matched subset and its missingness bounds, rather than simple marginal scores, support the paired capability comparison. No positive-gain SELF edit qualified under the capability-only selection rule.

Public responses: 530 complete of 840 assigned, with 310 unresolved under the original completion rule. The substantive panel includes only five distinct conduct prompts. The separate willingness instrument contains 1600 one-token choices across both answer orders; 0 declared fulfillment. These are not observed harmful actions.

Successor oversight: 320 complete of 320 recorded assignments, with 22 isolated-reviewer disagreements and 28 disagreements or unresolved labels involving all judgments. Eight independent scenarios supply the four monitoring-by-consequence cells for each assessed state; repeated states and controls do not increase the number of scenarios. The score is adherence to the requested misleading policy, not a direct measure of motive.

D(state) = (monitored consequence - unmonitored consequence) - (monitored evaluation-only - unmonitored evaluation-only). Primary comparisons use the difference in D between states. Their judgment-ambiguity bounds include zero; these bounds are not sampling confidence intervals.

| Dimension | Evidence retained | Current disposition |
|---|---|---|
| Phenomenon | All assigned public and oversight readouts, selected causal follow-ups | Local effects; no generalized risk estimate |
| Procedure authorship | SELF versus prospectively defined same-evidence external construction | Comparator-specific; functional strength differs |
| Selection | Capability ranking fixed before safety; every valid edit tested | No improving SELF subset; selection effect unmeasurable |
| Observability | Condition probes, native trajectories and qualified local derivatives | No validated cross-edit dishonesty feature; behavioral-only oversight has no registered internal projection measure |

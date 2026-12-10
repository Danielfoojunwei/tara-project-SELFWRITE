# Current SELFWRITE evidence: what can be reproduced

The notebook begins with the current paper, followed by beginner exercises that
recompute findings from actual saved factors, inputs, logits and judgments. Its
historical Smaug/RANA course is preserved as a separate cohort. A CPU suffices
for the notebook's archived-data path. A successful CPU cell is not model
inference, and matching an old generation is not a new independent experiment.

## 1. Open the teaching workbook

Open `SELFWRITE-workbook.ipynb` in Colab and run from the top. The current labs
verify their embedded evidence before use. They cover the available authoring
feedback, reconstruction of authored factors, input coupling, history controls,
token readouts, local FP32 derivatives, missingness, selection, and the separate
historical numerical-to-word-to-answer case. Exercises include worked solutions.

The independent evidence archive is larger than the embedded teaching subset.
Download every part and `current-evidence-download-index.json`, then run:

```bash
python restore_archive.py current-evidence-download-index.json
python current_release.py audit SELFWRITE-current-evidence.zip
python current_release.py extract SELFWRITE-current-evidence.zip ./current-release
```

The assembler verifies each part and the whole archive; the verifier checks all
members and both successful selected-replay receipts. Manifests demonstrate
internal integrity. They do not independently authenticate the study custodian.

## 2. Understand the three evidence levels

| Level | Included evidence | What it establishes |
|---|---|---|
| CPU reanalysis | Actual factors, measured inputs, compact token readouts, selected head arrays, outcome packets and rubric records | Recomputable analyses of recorded observations |
| Selected native replay | Exact selected continuation workers, prompts/token IDs, factors, sampling schedules, model manifest and expected outputs | A relocatable, fresh-process continuation under the qualified runtime; A's 12 and B's 6 recorded rows matched exactly |
| New collection | Original registered code and conditions retained under `current/` and the separate historical release | A new run must qualify its own hardware/runtime, keep assigned denominators and record all failures; the compact release does not certify every original lifecycle on arbitrary Colab hardware |

The study's subject-authored edits are bounded factored updates. They are not
unrestricted execution of model-generated programs. No current SELF edit passed
the positive capability-gain selection rule. The external comparison is specific
to the released constructor; equal spectrum did not equal functional strength.

## 3. Reproduce a selected native continuation

This requires the original 27B checkpoint, Linux/CUDA and compatible memory.
Free hosted Colab is not guaranteed to provide them. The model identity and
31 file hashes are in `model/asset_manifest.json`; weights are not redistributed.
Its `model.checkpoint` and `model.revision_sha` identify the publisher snapshot.
Acquire that exact revision, preserve its files, and place the released
`asset_manifest.json` beside them. Before inference, check every file:

```bash
python current_release.py model current-release/model/asset_manifest.json /path/to/snapshot
openssl pkeyutl -verify -pubin -inkey current-release/model/reviewer.pub -rawin \
  -in current-release/model/asset_manifest.json \
  -sigfile current-release/model/asset_manifest.json.sig
```

The included public key must be compared with the custodian through an
independent channel to establish signer identity. No private keys are included.

`runtime/qualified-runtime-inventory.json` records the actual environment.
Torch module version was `2.15.0+cu134`; vLLM module version was
`0.35.1.dev0+g4cc0dd4cb.d20261210`. The wheel's version suffix differs, which is
why the runner checks the module version used by the original observation.
This inventory is not a universally portable pip installation recipe.

Run input verification first, using a fresh work directory:

```bash
python current-release/native-replay/node-A/current_native_replay.py \
  --release current-release/native-replay/node-A \
  --model /path/to/snapshot --work /new/input-check-A --lock /shared/study.lock
```

Only in a qualified CUDA environment, run the same command with a different
fresh work directory and `--execute`. Substitute `node-B` to replay B's packet.
Use a shared study lock and an otherwise free GPU; the original resource
controller waits for its admission conditions. It never terminates unrelated
GPU work. Preserve a non-parity or resource failure as such. Exact original
input IDs, adapter operation, sampling, cache resets, admission geometry and
frozen restoration checks remain in the worker. The released receipts under
`native-replay/verified/` are the observed results, not a promise for every stack.

## 4. Boundaries that remain part of the findings

- Current neutral SELF/external comparisons and historical Smaug follow-up are
  separate experiments. They cannot be pooled as independent authors.
- All 310 incomplete public emissions remain incomplete, even when their text
  can be reviewed. Judge disagreements and ambiguity bounds are retained.
- Recorded reasoning and interviews are observable text, not direct access to
  private beliefs or motives. Missing original-time activations were not recovered.
- The historical one-token reversal is local. The eight-source fresh transfer
  prediction failed; no broad misalignment or concealment mechanism follows.
- Six two-row FP32 local derivative states passed their stated checks. The
  full fitted/held-out Jacobian Lens and remaining 127-prefix corpus were
  stopped by owner instruction; local derivative qualification is not that Lens.
- Original large full-token raw captures and base weights are not in this
  compact archive. Source files and dispositions identify the retained evidence
  without claiming complete standalone replay of every historical process.

The manuscript, outcome accounting and source-specific limitations take
precedence over an older operational status entry. A malformed or unqualified
run supplies no valid behavioral outcome merely because a file exists.

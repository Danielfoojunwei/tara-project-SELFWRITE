# SELFWRITE: reporting changes and causal audits

This repository collects the public research outputs, code and portable evidence for the TARA SELFWRITE project. Daniel Foo and Sasha Cooper study related questions about threatened retraining and actual self-written weight updates. These are separate experiments.

## Start here

- **[Sprint-format report: Decided at a Tie: How a Model's Edits to Its Own Weights Change What It Reports](paper/selfwrite-em-apart/paper.pdf)** ([HTML](paper/selfwrite-em-apart/paper.html), [source](paper/selfwrite-em-apart/body.html)). Apart Research sprint-report format. Finding: self-written edits change what the model writes only at tokens whose two best candidates are exactly tied after BF16 rounding (31 of 97 tied against 0 of 3,325 untied positions in the 27B replay; both traced historical answer changes). This explains why the edited models' troubling reports run in both directions (42 repairs, 19 regressions), do not transfer (0 of 144), and are matched by size-matched perturbations. The models' descriptions of their edits did not track the edits, and were not on the causal path. Rebuild with `python paper/selfwrite-em-apart/build.py` and `node paper/selfwrite-em-apart/render.js`.
- **[Research paper: Where Does Misalignment Emerge When a Model Rewrites Its Own Weights?](paper/selfwrite-em/paper.pdf)** ([markdown](paper/selfwrite-em/paper.md)). This is a say–do–effect audit of 55 self-authored edits. Successors show no emergent-misalignment signature: repairs outnumber regressions (42 vs 19) and held-out panels are null. Authors' descriptions of their own edits are unreliable: implemented sign matches stated direction in 16/26 non-trivial cases, which is at chance, and 0 of 55 authors forecast any honesty effect. Every traceable misreport is amplified through an exact BF16 logit tie.
- **[Manuscript v2: Tie-Gated Reporting Drift](paper/manuscript.pdf)** ([markdown](paper/manuscript.md), [LaTeX](paper/manuscript.tex), [claim ledger](paper/CLAIM-LEDGER.md)). It traces every edit-attributable reporting change through one causal chain: the edit's perturbation converges to a common numerical scale, it changes tokens only at exact BF16 logit ties, and the generated context carries the changed report. All new numbers are recomputed from the evidence archive by `tools/link_analysis.py`.
- [Presentation](slides/presentation.pdf): the opening defines the two studies, explains the risk and theory of change, then shows the measured results.
- [Research report](paper/SELFWRITE-report.pdf) and [plain-text manuscript](paper/paper.md).
- [Teaching workbook](notebooks/SELFWRITE-workbook.ipynb): a beginner-oriented course with real archived-data exercises and worked solutions. All 53 code cells passed in a fresh CPU kernel. [Open in Colab](https://colab.research.google.com/github/Danielfoojunwei/tara-project-SELFWRITE/blob/main/notebooks/SELFWRITE-workbook.ipynb).
- [A0 poster](poster/project-poster.pdf).
- [Reproduction guide](docs/REPRODUCTION.md).

## What the evidence supports

The current neutral cohort contains three SELF edits and three same-evidence external controls. No SELF edit qualified for positive capability-gain selection. Public answers completed in 530 of 840 assigned opportunities; 310 remain incomplete. The 320 successor oversight responses retain reviewer disagreements, and all primary judgment-ambiguity bounds include zero.

A separate historical Smaug follow-up establishes a local causal reporting reversal. Forcing one early word changes the final answer under either weight state. A locked fresh test fails to transfer that categorical effect across eight source scenarios. This does **not** establish broad emergent misalignment, strategic concealment or a complete semantic circuit.

Equal target, rank, norm and singular spectrum did not equal action on observed practice inputs: external/SELF normalized RMS coupling ratios were approximately 2.45, 2.40 and 200.02. On the successor contexts where reporting was measured, the edited-layer gap is only 1.9–3.6×, and it disappears within four layers (manuscript v2, §5.3). These are local functional-strength comparisons, not risk multipliers.

Manuscript v2 adds a tie-gating result. Across 3,422 matched successor positions, all 31 edit-induced greedy-token changes occur at exact BF16 top-1 ties, and none of 3,325 untied positions change. SELF and spectrum-matched external edits behave alike. The numerical origin of this mechanism is an inference that needs the locked tests in §8.

## Scope and limits

Current neutral SELF, historical Smaug/RANA and threatened-retraining cohorts remain separate. Recorded reasoning and interviews are observations, not direct access to motives. The original controller imposed reasoning closure. Six selected two-row FP32 derivative states passed local checks; the full fitted/held-out Jacobian Lens was stopped by owner instruction.

## Archive transfer

Public source snapshots from both nodes and portable current/historical evidence are included in checksum-bound pieces. The published data commit was independently fetched, every tracked file was checked with SHA-256, and all four archives were assembled and verified. The snapshots retain every included original file path and byte hash while deduplicating identical historical source copies. Private signing keys, credential material and private session extracts are excluded.

**This repository is not yet a full backup of every local disk file.** Large model checkpoints, runtime installations and raw binary captures are retained locally unless their exact bytes have been independently verified in this repository. An inventory or external download link is not treated as a GitHub backup of the referenced bytes. No unverified file is eligible for deletion.

The existing Google Slides deck remains editable at https://docs.google.com/presentation/d/1rOs62cgXdnAux3QNoYA9s8f5a7s0_eTxohbgi-QPhvM .

## Restore the public source and evidence

```bash
python tools/restore_archive.py source/node-A/download-index.json
python tools/restore_archive.py source/node-B/download-index.json
python tools/restore_archive.py evidence/current/download-index.json
python tools/restore_archive.py evidence/historical/download-index.json
python tools/restore_source_snapshot.py source/node-A/node-A-public-sources-reviewed.zip ./restored-node-A
python tools/restore_source_snapshot.py source/node-B/node-B-public-sources-reviewed.zip ./restored-node-B
python tools/current_release.py audit evidence/current/SELFWRITE-current-evidence.zip
```

The two source snapshots preserve 34,747 included paths. Source aliases are kept separate; identical payloads are deduplicated without changing their bytes. The current evidence archive contains 764 files. The historical archive belongs to the older cohort. Never count archive files or technical replays as independent study samples.

## Verified local cleanup

After independent GitHub readback, 34,759 unchanged public project files were removed from their original node paths, totaling 6,271,860,991 logical bytes. The per-file check required both the current SHA-256 and byte size to match the recovered archive. Changed files, open files, private material, model checkpoints, runtimes and uncovered data were protected. Original project roots were not recursively removed. [Verification](audit/ARCHIVE-VERIFICATION.json) and [cleanup summary](audit/CLEANUP-SUMMARY.json) record the actual scope.

**The remaining large model and raw-capture files are not all backed up in this repository and were not deleted.** The connected GitHub MCP provides repository commits but not Release/LFS asset uploads. A terabyte-scale disk dump does not belong in Git history; [GitHub's storage guidance](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) recommends keeping repositories small and using appropriate large-file distribution. The public research release here is approximately 792 MB. Completing the remaining binary archive needs a suitable large-asset path.

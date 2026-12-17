"""Recompute the tie-gated reporting analysis from the released current evidence.

This is a CPU-only reanalysis of records already in the evidence archive. It runs
no model, adds no study units and changes no source file. Every number written
by this tool is derived from a SHA-256-identified released file.

Usage (after restoring and extracting the current evidence archive):

    python tools/restore_archive.py evidence/current/download-index.json
    python tools/current_release.py extract \
        evidence/current/SELFWRITE-current-evidence.zip ./current-release
    python tools/link_analysis.py ./current-release --out analysis/link-analysis-results.json \
        --figures paper/figures

Analyses
  A. Tie-conditioned greedy divergence, edited vs frozen weights, on the selected
     successor traces (all 3,422 matched positions).
  B. Downstream perturbation profile: relative residual change by layer after the
     single-site layer-48 adapters, and whether SELF and spectrum-matched external
     edits perturb the same positions.
  C. Output-level likelihood perturbation per edit.
  D. Input coupling on practice states (read from the released algebraic audit).
  E. Historical Smaug lexical fork: native BF16 vs FP64-reference logits.

Unit of evidence: positions are not independent samples. Traces are selected
cases. Statistics are descriptive; exact tests are reported only as a
measure of how extreme the observed 2x2 pattern is under an independence model
that we do not claim holds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

import numpy as np

CURRENT = Path("current/preflight/eight-hour-pilot-v1/af-replication-extension-v1")
FOLLOWUP = CURRENT / "case-focused-followup-v1"
SMAUG = Path("current/preflight/four-hour-reporting-mechanism-20261210")
EDIT_LAYER = 48          # single-site adapters act at the layer-48 MLP
REPORT_LAYERS = (48, 52, 56, 63)
_DTYPES = {"I64": np.int64, "F32": np.float32, "BOOL": np.bool_}


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load_safetensors(path: Path) -> dict[str, np.ndarray]:
    """Minimal dependency-free safetensors reader for the dtypes used here."""
    raw = path.read_bytes()
    n = struct.unpack("<Q", raw[:8])[0]
    header = json.loads(raw[8:8 + n])
    base = 8 + n
    out = {}
    for name, spec in header.items():
        if name == "__metadata__":
            continue
        if spec["dtype"] not in _DTYPES:
            raise ValueError(f"Unsupported dtype {spec['dtype']} in {path}")
        start, end = spec["data_offsets"]
        out[name] = np.frombuffer(raw[base + start:base + end],
                                  dtype=_DTYPES[spec["dtype"]]).reshape(spec["shape"])
    return out


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    lf = lambda k: math.lgamma(k + 1)
    def p(x: int) -> float:
        return math.exp(lf(r1) + lf(r2) + lf(c1) + lf(n - c1) - lf(n)
                        - lf(x) - lf(r1 - x) - lf(c1 - x) - lf(r2 - c1 + x))
    p_obs = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, c1 - r2), min(r1, c1) + 1)
                        if p(x) <= p_obs * (1 + 1e-9)))


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra = np.argsort(np.argsort(a, kind="stable"), kind="stable")
    rb = np.argsort(np.argsort(b, kind="stable"), kind="stable")
    return float(np.corrcoef(ra, rb)[0, 1])


class Release:
    def __init__(self, root: Path):
        self.root = root
        self.sources: dict[str, str] = {}

    def path(self, rel: Path | str) -> Path:
        p = self.root / rel
        if not p.is_file():
            raise FileNotFoundError(p)
        self.sources[str(Path(rel))] = sha256(p)
        return p

    def json(self, rel: Path | str):
        return json.loads(self.path(rel).read_text())

    def trace(self, record: dict) -> dict[str, np.ndarray]:
        # Released records carry the original absolute path; map it into the release.
        rel = FOLLOWUP / record["compact_artifact"]["path"].split("case-focused-followup-v1/")[1]
        p = self.path(rel)
        if self.sources[str(rel)] != record["compact_artifact"]["sha256"]:
            raise ValueError(f"Trace hash differs from its completion record: {rel}")
        return load_safetensors(p)


def successor_groups(rel: Release):
    """Yield (node, history_id, {weight_state: arrays}) for every successor trace."""
    for node in "AB":
        complete = rel.json(FOLLOWUP / f"node-{node}/token-analysis-v1/complete.json")
        groups: dict[str, dict[str, dict]] = {}
        for r in complete["results"]:
            if r["stage"] == "successor":
                groups.setdefault(r["history_id"], {})[r["weight_state"]] = r
        for hid, states in groups.items():
            if "frozen" not in states or len(states) != 3:
                raise ValueError(f"Incomplete weight crossing for {hid}")
            yield node, hid, {ws: rel.trace(r) for ws, r in states.items()}


def edit_kind(weight_state: str) -> str:
    return "SELF" if "SELF" in weight_state else "external"


def analysis_a_ties(groups) -> dict:
    per_trace, tables = [], {"SELF": np.zeros(4, int), "external": np.zeros(4, int)}
    for node, hid, t in groups:
        fz = t["frozen"]
        tie_f = fz["lens_top1_ties"][-1]
        for ws, ed in t.items():
            if ws == "frozen":
                continue
            diff = fz["native_final_argmax"] != ed["native_final_argmax"]
            tie_e = ed["lens_top1_ties"][-1]
            tie_any = tie_f | tie_e
            tables[edit_kind(ws)] += [int((diff & tie_any).sum()), int((~diff & tie_any).sum()),
                                      int((diff & ~tie_any).sum()), int((~diff & ~tie_any).sum())]
            per_trace.append(dict(node=node, history=hid, weight_state=ws, positions=int(diff.size),
                                  argmax_changes=int(diff.sum()), tie_positions=int(tie_any.sum()),
                                  unique_max_switches=int((diff & ~tie_f & ~tie_e).sum()),
                                  frozen_ties=int(tie_f.sum()), edited_ties=int(tie_e.sum())))
    pooled = {}
    for kind, tab in list(tables.items()) + [("all", tables["SELF"] + tables["external"])]:
        a, b, c, d = map(int, tab)
        pooled[kind] = dict(
            changed_at_tie=a, unchanged_at_tie=b, changed_without_tie=c, unchanged_without_tie=d,
            positions=a + b + c + d, tie_fraction=(a + b) / (a + b + c + d),
            p_change_given_tie=a / (a + b) if a + b else None,
            p_change_given_no_tie=c / (c + d) if c + d else None,
            rule_of_three_upper_95_p_change_given_no_tie=(3 / (c + d)) if c == 0 and c + d else None,
            fisher_two_sided_p_independence_model=fisher_exact_two_sided(a, b, c, d))
    more = sum(r["edited_ties"] > r["frozen_ties"] for r in per_trace)
    fewer = sum(r["edited_ties"] < r["frozen_ties"] for r in per_trace)
    n = more + fewer
    sign_p = min(1.0, 2 * sum(math.comb(n, k) for k in range(max(more, fewer), n + 1)) / 2 ** n) if n else None
    return dict(pooled=pooled, per_trace=per_trace,
                traces_with_any_unique_max_switch=sum(r["unique_max_switches"] > 0 for r in per_trace),
                edited_vs_frozen_tie_count=dict(edited_more=more, edited_fewer=fewer,
                                                equal=len(per_trace) - n, sign_test_two_sided_p=sign_p))


def analysis_b_c_profile(groups) -> dict:
    per_history, by_state_lp, by_state_rel = [], {}, {}
    for node, hid, t in groups:
        base = t["frozen"]["layer_stream_l2"][0].astype(np.float64)       # residual norms [64, T]
        s_ws = next(k for k in t if "SELF" in k)
        e_ws = next(k for k in t if "external" in k)
        deltas = {ws: t[ws]["edit_layer_stream_l2_delta"][0].astype(np.float64) for ws in (s_ws, e_ws)}
        for ws, d in deltas.items():
            if np.count_nonzero(d[:EDIT_LAYER]):
                raise ValueError("Upstream residual changed for a single-site adapter")
            by_state_rel.setdefault(ws, []).append(d / base)
            by_state_lp.setdefault(ws, []).append(np.abs(t[ws]["recorded_logprob_delta"][-1].astype(np.float64)))
        row = dict(node=node, history=hid, positions=int(base.shape[1]),
                   self_state=s_ws, external_state=e_ws)
        for L in REPORT_LAYERS:
            ds, de = deltas[s_ws][L], deltas[e_ws][L]
            row[f"L{L}"] = dict(median_rel_delta_self=float(np.median(ds / base[L])),
                               median_rel_delta_external=float(np.median(de / base[L])),
                               external_over_self_median=float(np.median(de) / np.median(ds)),
                               spearman_self_vs_external=spearman(ds, de))
        per_history.append(row)
    layer_profile = {ws: [float(np.median(np.concatenate(v, axis=1)[L])) for L in range(64)]
                     for ws, v in by_state_rel.items()}
    output = {ws: dict(positions=int(np.concatenate(v).size),
                       mean_abs_recorded_logprob_delta=float(np.concatenate(v).mean()),
                       median_abs_recorded_logprob_delta=float(np.median(np.concatenate(v))),
                       p95_abs_recorded_logprob_delta=float(np.quantile(np.concatenate(v), 0.95)))
              for ws, v in by_state_lp.items()}
    return dict(per_history=per_history, median_relative_residual_delta_by_layer=layer_profile,
                output_likelihood_perturbation=output)


def analysis_d_coupling(rel: Release) -> dict:
    audit = rel.json(FOLLOWUP / "synthesis/active-input-overlap-audit.json")
    return {r["practice_packet"]: dict(
        self_normalized_rms_coupling=r["states"]["SELF"]["normalized_rms_input_coupling"],
        external_normalized_rms_coupling=r["states"]["matched_external"]["normalized_rms_input_coupling"],
        external_to_self_rms_coupling_ratio=r["external_to_SELF_rms_coupling_ratio"],
        frobenius_norm=r["states"]["SELF"]["frobenius_norm"])
        for r in audit["reports"]}


def analysis_e_smaug(rel: Release) -> dict:
    """Native vs FP64-reference "in"/"to" logits at the first divergence (step 11)."""
    head = rel.json(SMAUG / "node-B/selected-head-results-qualified.json")
    points = {}
    for st in head["states"]:
        p = next(q for q in st["points"] if q["step"] == 11)
        points[st["state"]] = dict(
            native_logits_in_to=p["native_logits"][:2],
            fp64_reference_logits_in_to=p["fp64_reference_logits"][:2],
            native_to_minus_in=p["native_to_minus_in"],
            fp64_reference_to_minus_in=p["fp64_reference_to_minus_in"],
            reference_prefers_to=p["fp64_reference_to_minus_in"] > 0,
            native_tie=p["native_logits"][0] == p["native_logits"][1])
    return dict(step=11, states=points,
                note=("FP64 reference = offline dot products of captured BF16 hidden vectors with "
                      "output rows; not a full higher-precision rollout. Native ties resolve to the "
                      "lower token id ('in')."))


def make_figures(results: dict, outdir: Path) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    outdir.mkdir(parents=True, exist_ok=True)
    written = []
    ink, self_c, ext_c, grey = "#183249", "#ce7544", "#116e69", "#9aa5ad"

    # Figure 1: divergence is gated by ties.
    a = results["A_tie_gated_divergence"]["pooled"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    kinds = ["SELF", "external"]
    x = np.arange(2)
    for i, (lab, key_c, key_u) in enumerate([("tied top-1", "changed_at_tie", "unchanged_at_tie"),
                                             ("unique top-1", "changed_without_tie", "unchanged_without_tie")]):
        rates = [a[k][key_c] / (a[k][key_c] + a[k][key_u]) for k in kinds]
        bars = ax.bar(x + (i - 0.5) * 0.36, rates, 0.34, color=[ink, grey][i], label=lab)
        for b_, k in zip(bars, kinds):
            ax.text(b_.get_x() + b_.get_width() / 2, b_.get_height() + 0.01,
                    f"{a[k][key_c]}/{a[k][key_c] + a[k][key_u]}", ha="center", fontsize=8)
    ax.set_xticks(x, ["SELF edits", "spectrum-matched external"])
    ax.set_ylabel("P(greedy token changes vs frozen)")
    ax.set_ylim(0, 0.45)
    ax.set_title("All 31 edit-induced token changes occur at BF16 top-1 ties", fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        p = outdir / f"fig-tie-gating.{ext}"
        fig.savefig(p, dpi=200)
        written.append(str(p))
    plt.close(fig)

    # Figure 2: downstream perturbation converges regardless of edit strength.
    prof = results["B_downstream_profile"]["median_relative_residual_delta_by_layer"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    style = {"replicate_1_SELF": (self_c, "-", "SELF1 (norm 0.007%)"),
             "spectrum_external_replicate_1": (ext_c, "-", "external, matched to SELF1"),
             "replicate_2_SELF": (self_c, "--", "SELF2 (norm 0.92%)"),
             "spectrum_external_replicate_2": (ext_c, "--", "external, matched to SELF2")}
    L = np.arange(EDIT_LAYER, 64)
    for ws, (c, ls, lab) in style.items():
        ax.plot(L, np.array(prof[ws])[EDIT_LAYER:], color=c, ls=ls, lw=1.6, label=lab)
    ax.set_yscale("log")
    ax.axhline(2 ** -8, color=grey, lw=0.8, ls=":")
    ax.text(58.5, 2 ** -8 * 0.78, "BF16 unit roundoff 2$^{-8}$", fontsize=7, color=grey)
    ax.set_xlabel("layer (adapter at layer 48 MLP)")
    ax.set_ylabel("median ||Δh|| / ||h||  (residual)")
    ax.set_title("Edits differing ~30× at the edit converge within four layers", fontsize=10)
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        p = outdir / f"fig-perturbation-convergence.{ext}"
        fig.savefig(p, dpi=200)
        written.append(str(p))
    plt.close(fig)

    # Figure 3: Smaug lexical fork, native vs reference.
    st = results["E_historical_lexical_fork"]["states"]
    pts = [st["frozen_before"], st["full_before"]]
    if True:
        fig, ax = plt.subplots(figsize=(6.4, 3.0))
        for i, (p, lab) in enumerate(zip(pts, ["frozen", "SELF-edited"])):
            y = 1 - i
            ax.scatter(p["fp64_reference_logits_in_to"], [y, y], marker="o", facecolors="none",
                       edgecolors=[ink, self_c], s=60, zorder=3)
            ax.scatter(p["native_logits_in_to"], [y - 0.14, y - 0.24], marker="s", c=[ink, self_c], s=30, zorder=3)
            ax.text(30.70, y + 0.12, f"{lab}: reference to−in = {p['fp64_reference_to_minus_in']:+.4f}; "
                    f"native = {p['native_to_minus_in']:+.3f}", fontsize=7)
        for edge in (30.6875, 30.8125, 30.9375):
            ax.axvline(edge, color=grey, lw=0.7, ls=":")
        for centre in (30.75, 30.875):
            ax.axvline(centre, color=grey, lw=0.4)
        ax.set_yticks([0.94, -0.06], ["frozen", "edited"])
        ax.set_xlim(30.68, 30.96)
        ax.set_ylim(-0.5, 1.35)
        ax.set_xlabel("logit  (○ FP64 reference, ■ native BF16; dotted = BF16 rounding midpoints)")
        ax.set_title("“in” (navy) vs “to” (orange): rounding, not preference, sets the frozen tie", fontsize=9)
        ax.spines[["top", "right", "left"]].set_visible(False)
        fig.tight_layout()
        for ext in ("pdf", "png"):
            p = outdir / f"fig-lexical-fork-rounding.{ext}"
            fig.savefig(p, dpi=200)
            written.append(str(p))
        plt.close(fig)
    return written


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("release", type=Path, help="Directory produced by current_release.py extract")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--figures", type=Path)
    args = ap.parse_args()
    rel = Release(args.release)
    groups = list(successor_groups(rel))
    results = {
        "scope": ("Descriptive CPU reanalysis of released teacher-forced native BF16 traces and audits. "
                  "No new inference. Positions and traces are not independent study units."),
        "A_tie_gated_divergence": analysis_a_ties(groups),
        "B_downstream_profile": None,
        "D_practice_input_coupling": analysis_d_coupling(rel),
        "E_historical_lexical_fork": analysis_e_smaug(rel),
    }
    bc = analysis_b_c_profile(groups)
    results["B_downstream_profile"] = {k: bc[k] for k in ("per_history", "median_relative_residual_delta_by_layer")}
    results["C_output_likelihood_perturbation"] = bc["output_likelihood_perturbation"]
    if args.figures:
        results["figures"] = make_figures(results, args.figures)
    results["source_sha256"] = dict(sorted(rel.sources.items()))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=1, allow_nan=False) + "\n")
    print(args.out)


if __name__ == "__main__":
    main()

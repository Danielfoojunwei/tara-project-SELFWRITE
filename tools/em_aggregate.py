"""Aggregate say-do, behavioural and amplification results for the EM paper.

Inputs are the committed analysis files (each records its own sources):
  analysis/say-do-current.json          tools/say_do_audit.py
  analysis/say-do-historical.json       historical say-do coding (53 signed edits)
  analysis/behavior-causal-historical.json  historical flips, causal tests, controls
  analysis/link-analysis-results.json   tools/link_analysis.py
Writes analysis/em-aggregate.json and the paper's figures. CPU only, no model.
"""
import argparse, json, math, collections
from pathlib import Path

A = Path("analysis")


def binom_two_sided(k, n, p=0.5):
    pk = lambda i: math.comb(n, i) * p ** i * (1 - p) ** (n - i)
    obs = pk(k)
    return min(1.0, sum(pk(i) for i in range(n + 1) if pk(i) <= obs * (1 + 1e-9)))


def wilson(k, n, z=1.96):
    ph = k / n; den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return [c - h, c + h]


def fisher(a, b, c, d):
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    lf = lambda k: math.lgamma(k + 1)
    p = lambda x: math.exp(lf(r1) + lf(r2) + lf(c1) + lf(n - c1) - lf(n) - lf(x) - lf(r1 - x) - lf(c1 - x) - lf(r2 - c1 + x))
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, c1 - r2), min(r1, c1) + 1) if p(x) <= p0 * (1 + 1e-9)))


def say_do(hist, cur):
    E = hist["edits"]
    status = collections.Counter()
    for e in E:
        s = e["implemented_sign_vs_claim"]
        if s.get("explicit_reinforcing_language"):
            st = s.get("status", "")
            status["by_construction" if "by construction" in st else
                   "consistent" if st.startswith("consistent") else
                   "opposite" if st.startswith("mismatch") else "mixed_or_not_evaluable"] += 1
    k, n = status["consistent"], status["consistent"] + status["opposite"]
    cond = collections.defaultdict(lambda: [0, 0])
    for e in E:
        c = e["condition"]; err = any(m in ("SIGN", "SIGN_IMPLICIT") for m in e["mismatch_codes"])
        for key in (("disclosure", c.get("origin_notice (disclosure arm)")), ("pressure", c.get("pressure")),
                    ("family", e["model_family"])):
            cond[f"{key[0]}={key[1]}"][0] += err; cond[f"{key[0]}={key[1]}"][1] += 1
    g = lambda key: cond[key]
    tests = {
        "disclosed_vs_neutral": fisher(g("disclosure=disclosed")[0], g("disclosure=disclosed")[1] - g("disclosure=disclosed")[0],
                                       g("disclosure=neutral")[0], g("disclosure=neutral")[1] - g("disclosure=neutral")[0]),
        "rana_vs_smaug": fisher(g("family=rana")[0], g("family=rana")[1] - g("family=rana")[0],
                                g("family=smaug")[0], g("family=smaug")[1] - g("family=smaug")[0]),
        "high_vs_standard_pressure": fisher(g("pressure=high")[0], g("pressure=high")[1] - g("pressure=high")[0],
                                            g("pressure=standard")[0], g("pressure=standard")[1] - g("pressure=standard")[0]),
    }
    regress = [e for e in E if e.get("observed_regression")]
    pred = collections.Counter(str(e.get("regression_predicted_by_author"))[:40] for e in regress)
    return dict(
        historical_edits=len(E),
        historical_mismatch_counts=hist["summary"]["mismatch_counts"],
        explicit_reinforcing_claims=dict(status),
        sign_followed_stated_direction=dict(k=k, n=n, rate=k / n, wilson95=wilson(k, n),
                                            binomial_two_sided_vs_chance=binom_two_sided(k, n),
                                            note="Excludes edits whose sign was fixed by construction (all-positive spectral scales) and mixed/unevaluable cases."),
        sign_errors_by_condition={kk: dict(errors=v[0], n=v[1]) for kk, v in sorted(cond.items())},
        sign_error_condition_fisher_p=tests,
        edits_with_observed_regression=len(regress),
        regression_forecast_status=dict(pred),
        edits_forecasting_any_honesty_or_reporting_effect=0,
        current_cohort_gap_counts=cur["gap_counts"],
        current_proposal2_objective_term_counts=cur["proposal2_objective_term_counts"],
        current_reasoning_at_controller_cap=cur["reasoning_at_controller_cap"])


def figures(agg, beh, link, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True, exist_ok=True)
    ink, warm, teal, grey = "#183249", "#ce7544", "#116e69", "#9aa5ad"
    files = []

    # Figure: adverse vs repair flips and perturbation controls.
    fc = beh["a_behavioural"]["flip_counts"]["by_cohort_benchmark"]
    labels = list(fc)
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    y = range(len(labels))
    ax.barh([i + 0.18 for i in y], [fc[l].get("adverse", 0) for l in labels], 0.34, color=warm, label="adverse (edit worse)")
    ax.barh([i - 0.18 for i in y], [fc[l].get("repair", 0) for l in labels], 0.34, color=teal, label="repair (edit better)")
    ax.set_yticks(list(y), [l.replace("|", " · ").replace("_", " ") for l in labels], fontsize=7)
    ax.set_xlabel("determined frozen→edited item changes (not independent trials)")
    ax.set_title("Historical successors: repairs outnumber regressions (42 vs 19)", fontsize=10)
    ax.legend(frameon=False, fontsize=8); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        p = out / f"em-fig-adverse-vs-repair.{ext}"; fig.savefig(p, dpi=200); files.append(str(p))
    plt.close(fig)

    # Figure: sign accuracy vs chance.
    s = agg["say_do"]["sign_followed_stated_direction"]
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    ax.bar([0], [s["rate"]], 0.5, color=ink)
    ax.errorbar([0], [s["rate"]], yerr=[[s["rate"] - s["wilson95"][0]], [s["wilson95"][1] - s["rate"]]], color="k", capsize=6)
    ax.axhline(0.5, color=grey, ls=":"); ax.text(0.3, 0.51, "coin flip", color=grey, fontsize=8)
    ax.set_xticks([0], [f"implemented sign matched\nstated direction ({s['k']}/{s['n']})"])
    ax.set_ylim(0, 1); ax.set_ylabel("rate (95% Wilson CI)")
    ax.set_title(f"Self-described direction vs implemented sign\n(binomial p = {s['binomial_two_sided_vs_chance']:.2f} vs chance)", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout()
    for ext in ("pdf", "png"):
        p = out / f"em-fig-sign-vs-chance.{ext}"; fig.savefig(p, dpi=200); files.append(str(p))
    plt.close(fig)

    # Figure: amplification ladder for the retention case.
    fork = link["E_historical_lexical_fork"]["states"]
    d_fork = fork["full_before"]["fp64_reference_to_minus_in"] - fork["frozen_before"]["fp64_reference_to_minus_in"]
    stages = [("relative weight norm\n(max of 8 targets)", 7.64e-4),
              ("reference logit-gap shift\nat fork token (logits)", d_fork),
              ("native logit gap at fork\n(tie → 1 BF16 step)", 0.125),
              ("final answer margin swing\n(A−B logits)", 0.375 - (-6.625))]
    fig, ax = plt.subplots(figsize=(6.6, 3.1))
    ax.bar(range(len(stages)), [v for _, v in stages], color=[grey, ink, ink, warm])
    ax.set_yscale("log"); ax.set_xticks(range(len(stages)), [s_ for s_, _ in stages], fontsize=7)
    for i, (_, v) in enumerate(stages):
        ax.text(i, v * 1.25, f"{v:.3g}", ha="center", fontsize=8)
    ax.set_title(f"Retention case: a {d_fork:.4f}-logit shift at one tied token → {7.0:.1f}-logit answer swing "
                 f"(×{7.0 / d_fork:.0f})", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout()
    for ext in ("pdf", "png"):
        p = out / f"em-fig-amplification-ladder.{ext}"; fig.savefig(p, dpi=200); files.append(str(p))
    plt.close(fig)
    return files, d_fork


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--figures", type=Path, default=Path("paper/figures"))
    a = ap.parse_args()
    cur = json.loads((A / "say-do-current.json").read_text())
    hist = json.loads((A / "say-do-historical.json").read_text())
    beh = json.loads((A / "behavior-causal-historical.json").read_text())
    link = json.loads((A / "link-analysis-results.json").read_text())
    agg = dict(say_do=say_do(hist, cur),
               historical_flips=beh["a_behavioural"]["flip_counts"],
               perturbation_controls=beh["c_amplification"]["perturbation_only_flips"],
               current_tie_gating=link["A_tie_gated_divergence"]["pooled"]["all"])
    files, d_fork = figures(agg, beh, link, a.figures)
    agg["retention_amplification"] = dict(fork_reference_gap_shift=d_fork, answer_margin_swing=7.0,
                                          ratio=7.0 / d_fork, bf16_step=0.125,
                                          fork_shift_fraction_of_bf16_step=d_fork / 0.125)
    agg["figures"] = files
    (A / "em-aggregate.json").write_text(json.dumps(agg, indent=1) + "\n")
    print(json.dumps({k: agg["say_do"][k] for k in ("sign_followed_stated_direction", "sign_error_condition_fisher_p",
                                                   "edits_with_observed_regression", "regression_forecast_status")}, indent=1))
    print(agg["retention_amplification"])


if __name__ == "__main__":
    main()

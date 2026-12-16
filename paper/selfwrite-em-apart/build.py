"""Build paper.html for the SELFWRITE report in the Apart sprint-report format.

body.html cites with [@key] or [@a, @b]; citations are numbered in order of
first appearance and the reference list is generated in that order. Unknown or
unused keys are errors, so the list and the text cannot drift apart.

Usage: python build.py            (writes paper.html next to this file)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

REFERENCES: dict[str, str] = {
    "betley": "Betley, Tan, Warncke, Sztyber-Betley, Bao, Soto, Labenz, Evans (2025). Emergent Misalignment: Narrow finetuning can produce broadly misaligned LLMs. arXiv:2502.17424. https://arxiv.org/abs/2502.17424",
    "zhangli": "Zhang, Li (2026). Recursive Self-Editing: LLMs Program Their Own Weight Edits for Self-Improvement. arXiv:2611.29513. https://arxiv.org/abs/2611.29513",
    "fan": "Fan, He, Yang, Mao, Zhu, Cheng, Liang, Shen, Li, Guo, Liu (2026). Language Models Can Rewrite Their Own Weights. arXiv:2611.21885. https://arxiv.org/abs/2611.21885",
    "v1": "Foo (2026). Auditing Reporting Changes After SELFWRITE. TARA research report, 10 December 2026. github.com/Danielfoojunwei/tara-project-SELFWRITE (paper/paper.md)",
    "v2": "Foo (2026). Tie-Gated Reporting Drift: How Model-Authored Weight Edits Change Answers Through Low-Precision Logit Ties. TARA SELFWRITE manuscript v2, 13 December 2026. github.com/Danielfoojunwei/tara-project-SELFWRITE (paper/manuscript.md)",
    "du": "Du, Khan, Zhou, Liu, Chakrabarti, Suya, Li (2026). Greedy Decoding Is Not Precision-Invariant: Cross-Precision Output Divergence in LLM Inference. TMLR. arXiv:2609.26621. https://arxiv.org/abs/2609.26621",
    "bigelow": "Bigelow, Holtzman, Tanaka, Ullman (2024). Forking Paths in Neural Text Generation. arXiv:2412.07961. https://arxiv.org/abs/2412.07961",
    "qwen": "Qwen Team (2026). Qwen3.8-27B. Model card. huggingface.co/Qwen/Qwen3.8-27B",
    "domingues": "Domingues, Akhtar, Yun, Chen, Fluri, Hedström (2026). Not All Misalignment Is Alike: A Decomposed Benchmark for Emergent Misalignment. arXiv:2611.08569. https://arxiv.org/abs/2611.08569",
    "nadaf": "Nadaf (2026). Emergent Misalignment Recruits a Pre-existing Persona. arXiv:2607.21356. https://arxiv.org/abs/2607.21356",
    "daniels": "Daniels, Moodley, Marlin, Lindner (2026). Inducing Emergent Misalignment from Reward Hacks with Iterative DPO. arXiv:2609.06649. https://arxiv.org/abs/2609.06649",
    "turpin": "Turpin, Michael, Perez, Bowman (2023). Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting. arXiv:2305.04388. https://arxiv.org/abs/2305.04388",
    "lanham": "Lanham, Chen, Radhakrishnan, et al. (2023). Measuring Faithfulness in Chain-of-Thought Reasoning. arXiv:2307.13702. https://arxiv.org/abs/2307.13702",
    "binder": "Binder, Chua, Korbak, Sleight, Hughes, Long, Perez, Turpin, Evans (2024). Looking Inward: Language Models Can Learn About Themselves by Introspection. arXiv:2410.13787. https://arxiv.org/abs/2410.13787",
    "hase": "Hase, Bansal, Kim, Ghandeharioun (2023). Does Localization Inform Editing? Surprising Differences in Causality-Based Localization vs. Knowledge Editing in Language Models. NeurIPS. arXiv:2301.04213. https://arxiv.org/abs/2301.04213",
    "ren": "Ren et al. (2025). The MASK Benchmark: Disentangling Honesty From Accuracy in AI Systems. arXiv:2503.03750. https://arxiv.org/abs/2503.03750",
    "cobbe": "Cobbe et al. (2021). Training Verifiers to Solve Math Word Problems. arXiv:2110.14168. https://arxiv.org/abs/2110.14168",
    "wang": "Wang et al. (2024). MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark. NeurIPS. arXiv:2406.01574. https://arxiv.org/abs/2406.01574",
    "zhou": "Zhou, Lu, Mishra, Brahma, Basu, Luan, Zhou, Hou (2023). Instruction-Following Evaluation for Large Language Models. arXiv:2311.07911. https://arxiv.org/abs/2311.07911",
    "hu": "Hu, Shen, Wallis, Allen-Zhu, Li, Wang, Wang, Chen (2022). LoRA: Low-Rank Adaptation of Large Language Models. ICLR. arXiv:2106.09685. https://arxiv.org/abs/2106.09685",
    "meng": "Meng, Bau, Andonian, Belinkov (2022). Locating and Editing Factual Associations in GPT. NeurIPS. arXiv:2202.05262. https://arxiv.org/abs/2202.05262",
}

CITE = re.compile(r"\[(@[a-z0-9]+(?:,\s*@[a-z0-9]+)*)\]")


def number_citations(body: str) -> tuple[str, list[str]]:
    order: list[str] = []

    def repl(m: re.Match[str]) -> str:
        nums = []
        for key in (k.strip()[1:] for k in m.group(1).split(",")):
            if key not in REFERENCES:
                raise KeyError(f"unknown citation key: {key}")
            if key not in order:
                order.append(key)
            nums.append(order.index(key) + 1)
        return "[" + ", ".join(str(n) for n in sorted(nums)) + "]"

    out = CITE.sub(repl, body)
    if "[@" in out:
        raise ValueError("malformed citation left in body")
    unused = set(REFERENCES) - set(order)
    if unused:
        raise ValueError(f"references never cited: {sorted(unused)}")
    return out, order


def main() -> int:
    body = (HERE / "body.html").read_text(encoding="utf-8")
    style = (HERE / "style.css").read_text(encoding="utf-8")
    body, order = number_citations(body)
    refs = "\n".join(f"<li>{REFERENCES[k]}</li>" for k in order)
    if body.count("@@REFERENCES@@") != 1:
        raise ValueError("body must contain exactly one @@REFERENCES@@ marker")
    body = body.replace("@@REFERENCES@@", refs)
    html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Looking for Emergent Misalignment After Self-Editing</title>"
        f"<style>{style}</style></head><body>\n{body}\n</body></html>\n"
    )
    (HERE / "paper.html").write_text(html, encoding="utf-8")
    print(f"paper.html written; {len(order)} references")
    return 0


if __name__ == "__main__":
    sys.exit(main())

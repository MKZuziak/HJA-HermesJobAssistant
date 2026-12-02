"""Measure the user's writing samples, as grounding for the my-voice skill.

Run by `make voice` before the agent builds the skill:
    python3 style_stats.py > /opt/data/scout/voice/stats.md

Reads text samples (.md, .txt, .tex) from /opt/data/materials/samples/ (and, if
that folder is empty or missing, from the whole materials folder except criteria,
guides and CVs). PDFs and Word files are listed for the agent to read itself.
Standard library only; prints a markdown report.
"""
from __future__ import annotations

import os
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

HOME = Path(os.environ.get("HERMES_HOME", "/opt/data"))
MATERIALS = HOME / "materials"
SAMPLES = MATERIALS / "samples"
TEXT_EXT = {".md", ".txt", ".tex"}
OTHER_EXT = {".pdf", ".docx", ".odt", ".rtf"}
SKIP_NAMES = {"criteria.md", "README.md", "radar.json"}

HEDGES = ["perhaps", "possibly", "might", "may", "could", "somewhat", "relatively", "arguably",
          "i believe", "i think", "it seems", "likely", "potentially", "to some extent"]
INTENSIFIERS = ["very", "highly", "extremely", "truly", "deeply", "particularly", "especially",
                "strongly", "greatly", "really"]
CLICHES = ["passionate", "excited to", "thrilled", "dynamic", "cutting-edge", "cutting edge",
           "world-class", "synergy", "leverage", "fast-paced", "team player", "hard-working",
           "i am writing to", "i would like to express", "unique opportunity", "perfect fit"]
# Spelling markers, matched as word prefixes (e.g. "optimis" matches optimise, optimisation).
BRITISH = ["analyse", "analysing", "organis", "recognis", "realis", "optimis", "minimis",
           "behaviour", "colour", "centre", "favour", "programme", "modelling", "licence", "defence"]
AMERICAN = ["analyz", "organiz", "recogniz", "realiz", "optimiz", "minimiz",
            "behavior", "color", "center", "favor", "modeling", "license", "defense"]
PASSIVE_RE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+\w+(?:ed|en)\b", re.IGNORECASE)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'(\[])")


def strip_latex(text: str) -> str:
    text = re.sub(r"(?m)%.*$", "", text)                                 # comments
    text = re.sub(r"\\begin\{(?:figure|table|equation|align)\*?\}.*?\\end\{[^}]*\}", " ", text, flags=re.DOTALL)
    text = re.sub(r"\\(?:cite|ref|label|eqref|url)\{[^}]*\}", "", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?\{([^}]*)\}", r"\1", text)  # \cmd{x} -> x
    text = re.sub(r"\\[a-zA-Z]+\*?", "", text)
    return re.sub(r"[{}$~]", " ", text)


def strip_markdown(text: str) -> str:
    text = re.sub(r"(?m)^\s*#+\s*", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[*_`>|]", "", text)


def load_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    return strip_latex(raw) if path.suffix == ".tex" else strip_markdown(raw)


def paragraphs(text: str) -> list[str]:
    return [" ".join(p.split()) for p in re.split(r"\n\s*\n", text) if len(p.split()) >= 8]


def sentences(paras: list[str]) -> list[str]:
    return [s for p in paras for s in SENT_SPLIT.split(p) if len(s.split()) >= 3]


def count_terms(text_lower: str, terms: list[str]) -> Counter:
    counts: Counter = Counter()
    for term in terms:
        n = len(re.findall(rf"\b{re.escape(term)}\b", text_lower))
        if n:
            counts[term] = n
    return counts


def count_stems(text_lower: str, stems: list[str]) -> int:
    return sum(len(re.findall(rf"\b{re.escape(stem)}\w*", text_lower)) for stem in stems)


def per_1000(n: int, words: int) -> float:
    return round(1000 * n / words, 1) if words else 0.0


def analyse(texts: dict[str, str]) -> dict:
    paras = [p for t in texts.values() for p in paragraphs(t)]
    sents = sentences(paras)
    words = sum(len(s.split()) for s in sents)
    lower = " ".join(sents).lower()
    sent_lens = [len(s.split()) for s in sents] or [0]
    para_lens = [len(p.split()) for p in paras] or [0]
    openers = Counter(" ".join(s.split()[:2]).strip(",;:").lower() for s in sents)
    return {
        "files": len(texts),
        "words": words,
        "sentences": len(sents),
        "sentence_mean": round(statistics.mean(sent_lens), 1),
        "sentence_median": statistics.median(sent_lens),
        "sentence_p90": sorted(sent_lens)[int(0.9 * (len(sent_lens) - 1))],
        "paragraph_mean": round(statistics.mean(para_lens), 1),
        "first_person_i": per_1000(len(re.findall(r"\bi\b", lower)), words),
        "first_person_we": per_1000(len(re.findall(r"\bwe\b", lower)), words),
        "passive": per_1000(len(PASSIVE_RE.findall(lower)), words),
        "questions": sum(s.endswith("?") for s in sents),
        "semicolons": per_1000(lower.count(";"), words),
        "dashes": per_1000(len(re.findall(r"\s[-\u2013\u2014]\s|\u2014", lower)), words),
        "hedges": count_terms(lower, HEDGES),
        "intensifiers": count_terms(lower, INTENSIFIERS),
        "cliches": count_terms(lower, CLICHES),
        "british": count_stems(lower, BRITISH),
        "american": count_stems(lower, AMERICAN),
        "openers": [o for o, n in openers.most_common(8) if n > 1],
    }


def render(stats: dict, files: list[str], other: list[str]) -> str:
    def top(counter: Counter) -> str:
        return ", ".join(f"{k} ({v})" for k, v in counter.most_common(8)) or "none"

    spelling = ("British" if stats["british"] > stats["american"]
                else "American" if stats["american"] > stats["british"] else "mixed/unclear")
    words = stats["words"]
    lines = [
        "# Writing sample statistics",
        "",
        f"Text samples analysed ({stats['files']}): {', '.join(files) or 'none'}",
        f"Not analysed here (read them yourself): {', '.join(other) or 'none'}",
        "",
        "| Measure | Value |",
        "|---|---|",
        f"| Words / sentences | {words} / {stats['sentences']} |",
        f"| Sentence length (mean / median / 90th pct, words) | {stats['sentence_mean']} / "
        f"{stats['sentence_median']} / {stats['sentence_p90']} |",
        f"| Paragraph length (mean, words) | {stats['paragraph_mean']} |",
        f"| 'I' / 'we' per 1000 words | {stats['first_person_i']} / {stats['first_person_we']} |",
        f"| Passive constructions per 1000 words (approx.) | {stats['passive']} |",
        f"| Semicolons / dashes per 1000 words | {stats['semicolons']} / {stats['dashes']} |",
        f"| Questions | {stats['questions']} |",
        f"| Spelling | {spelling} ({stats['british']} British vs {stats['american']} American forms) |",
        "",
        f"Hedges: {top(stats['hedges'])}",
        f"Intensifiers: {top(stats['intensifiers'])}",
        f"Cover-letter clichés found: {top(stats['cliches'])}",
        f"Frequent sentence openings: {', '.join(stats['openers']) or 'none repeated'}",
    ]
    if words < 1500:
        lines += ["", f"Warning: only {words} words of text samples; the profile will be tentative. "
                  "3 to 10 samples (about 3000+ words) give a reliable picture."]
    return "\n".join(lines)


def collect() -> tuple[dict[str, str], list[str]]:
    has_samples = SAMPLES.is_dir() and any(
        p.is_file() and p.name not in SKIP_NAMES for p in SAMPLES.rglob("*")
    )
    root = SAMPLES if has_samples else MATERIALS  # the template README alone doesn't count
    texts: dict[str, str] = {}
    other: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name in SKIP_NAMES or {"guides", "papers"} & set(path.parts):
            continue
        if any(part.lower().startswith("cv") for part in path.relative_to(MATERIALS).parts):
            continue  # a CV is not prose; it would skew the numbers
        rel = str(path.relative_to(MATERIALS))
        if path.suffix.lower() in TEXT_EXT:
            texts[rel] = load_text(path)
        elif path.suffix.lower() in OTHER_EXT:
            other.append(rel)
    return texts, other


def main() -> int:
    texts, other = collect()
    if not texts and not other:
        print(f"NO_SAMPLES: put writing samples in {SAMPLES}")
        return 0
    print(render(analyse(texts), list(texts), other))
    return 0


if __name__ == "__main__":
    sys.exit(main())

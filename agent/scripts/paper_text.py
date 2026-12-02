#!/usr/bin/env python3
"""Extract the full text of the user's papers so the agent can read them, not their titles.

Runs inside the sandbox container (it needs pdftotext from poppler-utils); `make papers`
pipes it in with `docker exec -i hermes-sandbox python3 - < agent/scripts/paper_text.py`.

  (no arguments)  Scan the papers folder, (re)extract new or changed papers into
                  <out>/text/<slug>.txt, update <out>/manifest.json, and print the slugs
                  whose digest is missing or stale, one per line.
  --done SLUG     Mark SLUG's digest as current (after the agent wrote digests/<slug>.md).

A paper is a PDF, a Markdown file, or a LaTeX source tree (a .tex file with
\\documentclass; its \\input/\\include files are inlined). PDFs inside a LaTeX source
tree are figures or build output and are skipped, as are PDFs under 1500 words.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

PAPERS = Path(os.environ.get("HJA_PAPERS_DIR", "/opt/data/materials/papers"))
OUT = Path(os.environ.get("HJA_PAPERS_OUT", "/opt/data/scout/papers"))
MIN_PDF_WORDS = 1500
MIN_DIGEST_BYTES = 800

INPUT_RE = re.compile(r"\\(?:input|include)\{([^}]+)\}")
COMMENT_RE = re.compile(r"(?<!\\)%.*")


def log(msg: str) -> None:
    print(msg, file=sys.stderr)


def slugify(rel: Path) -> str:
    stem = rel.with_suffix("") if rel.suffix else rel
    slug = re.sub(r"[^a-z0-9]+", "-", str(stem).lower()).strip("-")
    return slug[:80] or "paper"


def dehyphenate(text: str) -> str:
    """Join words split across lines by PDF extraction: 'pri-\\nvacy' -> 'privacy'."""
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    text = text.replace("\f", "\n")
    return re.sub(r"\n{3,}", "\n\n", text)


def inline_tex(path: Path, seen: set[Path] | None = None) -> str:
    """Return a .tex file's text with \\input/\\include files inlined, comments removed."""
    seen = seen if seen is not None else set()
    path = path.resolve()
    if path in seen or not path.is_file():
        return ""
    seen.add(path)
    lines = [COMMENT_RE.sub("", line) for line in path.read_text(errors="replace").splitlines()]
    text = "\n".join(lines)

    def repl(m: re.Match[str]) -> str:
        target = path.parent / m.group(1).strip()
        if target.suffix != ".tex":
            target = target.with_suffix(".tex")
        return inline_tex(target, seen)

    return INPUT_RE.sub(repl, text)


def is_main_tex(path: Path) -> bool:
    try:
        return "\\documentclass" in path.read_text(errors="replace")
    except OSError:
        return False


def pdf_text(path: Path) -> tuple[str, int]:
    out = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", str(path), "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    pages = 0
    info = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True, check=False)
    m = re.search(r"^Pages:\s+(\d+)", info.stdout, re.MULTILINE)
    if m:
        pages = int(m.group(1))
    return dehyphenate(out.stdout), pages


def find_papers(root: Path) -> dict[str, Path]:
    """Map slug -> source file (main .tex, .pdf or .md)."""
    if not root.is_dir():
        return {}
    files = [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]
    tex_roots = [p.parent for p in files if p.suffix == ".tex" and is_main_tex(p)]
    papers: dict[str, Path] = {}
    for p in sorted(files):
        if p.name.lower() == "readme.md":
            continue
        if p.suffix == ".tex" and not is_main_tex(p):
            continue
        if p.suffix == ".pdf" and any(t in p.parents for t in tex_roots):
            continue  # figure or compiled output of a LaTeX source tree
        if p.suffix not in {".pdf", ".tex", ".md"}:
            continue
        rel = p.relative_to(root)
        # A LaTeX tree is named after its folder (paper-x/main.tex -> paper-x).
        slug = slugify(rel.parent) if p.suffix == ".tex" and rel.parent != Path() else slugify(rel)
        if slug in papers:
            slug = slugify(rel)
        papers[slug] = p
    return papers


def extract(path: Path) -> tuple[str, int]:
    if path.suffix == ".pdf":
        return pdf_text(path)
    if path.suffix == ".tex":
        return inline_tex(path), 0
    return path.read_text(errors="replace"), 0


def digest_hash(path: Path) -> str:
    h = hashlib.sha256()
    if path.suffix == ".tex":
        h.update(inline_tex(path).encode())
    else:
        h.update(path.read_bytes())
    return h.hexdigest()[:16]


def load_manifest() -> dict[str, dict]:
    try:
        return json.loads((OUT / "manifest.json").read_text())
    except (OSError, ValueError):
        return {}


def save_manifest(manifest: dict[str, dict]) -> None:
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


def scan() -> list[str]:
    (OUT / "text").mkdir(parents=True, exist_ok=True)
    (OUT / "digests").mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    papers = find_papers(PAPERS)
    if not papers:
        log(f"NO_PAPERS: put your papers in {PAPERS} (PDF, LaTeX source or Markdown)")

    for slug in sorted(set(manifest) - set(papers)):
        log(f"removed: {slug} (source gone; its digest stays in digests/)")
        manifest.pop(slug)

    now = datetime.now(UTC).strftime("%Y-%m-%d")
    for slug, path in papers.items():
        sha = digest_hash(path)
        entry = manifest.get(slug, {})
        if entry.get("sha") == sha and (OUT / "text" / f"{slug}.txt").is_file():
            continue
        text, pages = extract(path)
        words = len(text.split())
        if path.suffix == ".pdf" and words < MIN_PDF_WORDS:
            log(f"skipped: {path.relative_to(PAPERS)} ({words} words: a figure, poster or scan?)")
            manifest.pop(slug, None)
            continue
        (OUT / "text" / f"{slug}.txt").write_text(text)
        manifest[slug] = {
            **entry,
            "source": str(path.relative_to(PAPERS)),
            "sha": sha,
            "words": words,
            "pages": pages,
            "extracted": now,
        }
        log(f"extracted: {slug} ({words} words)")

    save_manifest(manifest)
    pending = [
        slug
        for slug, entry in sorted(manifest.items())
        if entry.get("digest_sha") != entry["sha"] or not (OUT / "digests" / f"{slug}.md").is_file()
    ]
    log(f"{len(manifest)} papers, {len(pending)} to digest")
    return pending


def mark_done(slug: str) -> int:
    manifest = load_manifest()
    digest = OUT / "digests" / f"{slug}.md"
    if slug not in manifest:
        log(f"unknown paper: {slug}")
        return 1
    if not digest.is_file() or digest.stat().st_size < MIN_DIGEST_BYTES:
        log(f"no usable digest for {slug} at {digest}; it will be retried next time")
        return 1
    manifest[slug]["digest_sha"] = manifest[slug]["sha"]
    save_manifest(manifest)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "--done":
        return mark_done(argv[1])
    if argv:
        log(__doc__ or "")
        return 2
    for slug in scan():
        print(slug)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""
Academic Paper Audit Script (De-AI Quotas, Abstract Budget, LaTeX/Bib Integrity, Double-Blind PDF Check).

Usage:
    python audit_paper.py --tex main.tex [--bib refs.bib] [--pdf main.pdf] [--max-abstract-words 200]
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


def strip_comments(tex: str) -> str:
    """Remove unescaped LaTeX % comments line by line."""
    lines = []
    for line in tex.splitlines():
        # Match first unescaped %
        m = re.search(r"(?<!\\)%", line)
        lines.append(line[: m.start()] if m else line)
    return "\n".join(lines)


def load_tex_recursive(path: Path, seen: Optional[Set[Path]] = None) -> str:
    """Load a .tex file and recursively expand \\input{} and \\include{} directives."""
    if seen is None:
        seen = set()
    resolved = path.resolve()
    if resolved in seen or not resolved.exists():
        return ""
    seen.add(resolved)
    text = strip_comments(resolved.read_text(encoding="utf-8", errors="replace"))

    def repl(match: re.Match[str]) -> str:
        target = match.group(2).strip()
        cand = resolved.parent / target
        if not cand.suffix:
            cand = cand.with_suffix(".tex")
        if cand.exists():
            return "\n" + load_tex_recursive(cand, seen) + "\n"
        return match.group(0)

    return re.sub(r"\\(input|include)\{([^}]+)\}", repl, text)


def tex_to_plain(text: str) -> str:
    """Roughly strip LaTeX markup to plain English prose for word/pattern analysis."""
    s = re.sub(r"\\(cite|citep|citet|ref|eqref|autoref|cref|label)\{[^}]*\}", " ", text)
    s = re.sub(r"\\(textbf|textit|emph|texttt|textsc|underline)\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\$[^$]+\$", " MATH ", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", s)
    s = re.sub(r"[{}~]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_body(tex: str) -> str:
    m = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", tex, re.S)
    return m.group(1) if m else tex


def split_sentences(plain: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", plain)
    return [p.strip() for p in parts if p.strip()]


def audit_abstract(tex: str, max_words: int) -> List[str]:
    findings: List[str] = []
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    if not m:
        findings.append("[WARN] No \\begin{abstract}...\\end{abstract} block found.")
        return findings

    plain = tex_to_plain(m.group(1))
    words = re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", plain)
    count = len(words)
    status = "PASS" if count <= max_words else "FAIL"
    findings.append(f"[{status}] Abstract word count: {count} / {max_words}")

    sents = split_sentences(plain)
    if sents:
        findings.append("       Sentence breakdown (check Why<=35%, Findings>=40%):")
        for idx, sent in enumerate(sents, 1):
            sw = len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", sent))
            pct = (sw / count * 100.0) if count else 0.0
            preview = sent[:75] + ("..." if len(sent) > 75 else "")
            findings.append(f"         S{idx}: {sw:2d}w ({pct:4.1f}%) | {preview}")
    return findings


def audit_prose_de_ai(tex: str) -> List[str]:
    findings: List[str] = []
    body = extract_body(tex)
    # Remove equations, tables, and bibliography for prose scanning
    prose_tex = re.sub(
        r"\\begin\{(equation|align|gather|multline|tabular|thebibliography)\*?\}.*?\\end\{\1\*?\}",
        " ",
        body,
        flags=re.S,
    )
    plain = tex_to_plain(prose_tex)

    # 1. Defensive antithesis ("X, not Y" / "rather than")
    antithesis = re.findall(r",\s+not\s+[a-zA-Z]|rather than", plain, re.I)
    st = "PASS" if len(antithesis) <= 3 else "WARN"
    findings.append(f"[{st}] Defensive antithesis (', not ...' / 'rather than'): {len(antithesis)} (quota <= 3)")

    # 2. Enumeration skeletons (First ... Second)
    first_hits = len(re.findall(r"\bFirst,", plain))
    second_hits = len(re.findall(r"\bSecond,", plain))
    enum_groups = min(first_hits, second_hits)
    st = "PASS" if enum_groups <= 1 else "WARN"
    findings.append(
        f"[{st}] 'First, ... Second,' enumeration skeletons: {enum_groups} "
        f"(First={first_hits}, Second={second_hits}; quota <= 1)"
    )

    # 3. Self-certifying qualifiers
    qualifiers = ["pre-specified", "carefully", "rigorously", "systematically", "thoroughly"]
    over_q = []
    for q in qualifiers:
        c = len(re.findall(rf"\b{re.escape(q)}\b", plain, re.I))
        if c > 1:
            over_q.append(f"{q}={c}")
    if over_q:
        findings.append(f"[WARN] Repeated self-certifying qualifiers (quota <= 1 each): {', '.join(over_q)}")
    else:
        findings.append("[PASS] Self-certifying qualifiers within quota (<= 1 each).")

    # 4. Textbook clichés
    cliches = [
        r"remains poorly understood",
        r"little is known about",
        r"underpins? applications",
        r"plays a (?:crucial|vital|pivotal) role",
    ]
    cliche_hits = []
    for pat in cliches:
        c = len(re.findall(pat, plain, re.I))
        if c > 0:
            cliche_hits.append(f"'{pat}'={c}")
    if cliche_hits:
        findings.append(f"[WARN] Cliché / textbook phrasing found: {', '.join(cliche_hits)}")
    else:
        findings.append("[PASS] No flagged textbook clichés found.")

    # 5. Packed semicolon+colon sentences and stacked parentheses
    sents = split_sentences(plain)
    packed = [s for s in sents if ";" in s and ":" in s]
    nested_parens = [s for s in sents if len(re.findall(r"\([^)]*\)", s)) >= 2]
    if packed:
        findings.append(f"[WARN] Sentences packing both ';' and ':': {len(packed)}")
        for s in packed[:3]:
            findings.append(f"       -> {s[:110]}{'...' if len(s) > 110 else ''}")
    else:
        findings.append("[PASS] No sentences packing both ';' and ':'.")

    if nested_parens:
        findings.append(f"[WARN] Sentences with >=2 parenthetical clauses: {len(nested_parens)}")
        for s in nested_parens[:3]:
            findings.append(f"       -> {s[:110]}{'...' if len(s) > 110 else ''}")
    else:
        findings.append("[PASS] No sentences with stacked parenthetical clauses.")

    # 6. Caption minimalism check
    captions = re.findall(r"\\caption(?:\[[^\]]*\])?\{((?:[^{}]|\{[^{}]*\})*)\}", body, re.S)
    long_caps = []
    for idx, cap in enumerate(captions, 1):
        cplain = tex_to_plain(cap)
        wc = len(cplain.split())
        has_caveat = bool(re.search(r"\b(however|although|note that|pre-specified|whereas)\b", cplain, re.I))
        if wc > 45 or has_caveat:
            long_caps.append((idx, wc, has_caveat, cplain[:80]))
    if long_caps:
        findings.append(f"[WARN] Verbose or caveat-heavy captions ({len(long_caps)}/{len(captions)}):")
        for idx, wc, cav, prev in long_caps[:4]:
            findings.append(f"       -> Caption #{idx} ({wc}w, caveat={cav}): {prev}...")
    else:
        findings.append(f"[PASS] All {len(captions)} captions look concise and mechanical.")

    return findings


def audit_latex_and_bib(tex: str, bib_paths: List[Path]) -> List[str]:
    findings: List[str] = []

    # Labels vs refs
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
    refs: Set[str] = set()
    for m in re.finditer(r"\\(?:ref|eqref|autoref|cref|Cref|pageref)\{([^}]+)\}", tex):
        for r in m.group(1).split(","):
            r = r.strip()
            if r:
                refs.add(r)
    dangling = sorted(refs - labels)
    if dangling:
        findings.append(f"[FAIL] Dangling \\ref labels ({len(dangling)}): {', '.join(dangling)}")
    else:
        findings.append(f"[PASS] All {len(refs)} referenced labels exist.")

    # LNCS-specific checks
    if re.search(r"\\documentclass(?:\[[^\]]*\])?\{llncs\}", tex):
        if not re.search(r"\\usepackage(?:\[[^\]]*\])?\{microtype\}", tex):
            findings.append("[WARN] LNCS detected without \\usepackage{microtype}.")
        if re.search(r"\\usepackage(?:\[[^\]]*\])?\{natbib\}", tex) and not re.search(
            r"\\renewcommand\{\\bibsection\}", tex
        ):
            findings.append(
                "[WARN] LNCS + natbib without \\renewcommand{\\bibsection}{\\section*{References}} "
                "(risk of forced page break before References)."
            )
        m_amss = re.search(r"\\usepackage(?:\[[^\]]*\])?\{amssymb\}", tex)
        m_newtx = re.search(r"\\usepackage(?:\[[^\]]*\])?\{newtxmath\}", tex)
        if m_amss and m_newtx and m_amss.start() > m_newtx.start():
            findings.append("[FAIL] \\usepackage{amssymb} appears AFTER newtxmath (causes \\Bbbk conflict).")

    # Citations vs BibTeX
    cited_keys: Set[str] = set()
    for m in re.finditer(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", tex):
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                cited_keys.add(k)

    if bib_paths:
        bib_entries: Dict[str, str] = {}
        for bp in bib_paths:
            if not bp.exists():
                findings.append(f"[WARN] Bib file not found: {bp}")
                continue
            btxt = bp.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"@\w+\s*\{\s*([^,\s]+)\s*,(.*?)\n\}", btxt, re.S):
                bib_entries[m.group(1).strip()] = m.group(2)

        missing_cites = sorted(cited_keys - set(bib_entries.keys()))
        uncited = sorted(set(bib_entries.keys()) - cited_keys)

        if missing_cites:
            findings.append(f"[FAIL] Undefined citation keys ({len(missing_cites)}): {', '.join(missing_cites)}")
        else:
            findings.append(f"[PASS] All {len(cited_keys)} cited keys exist in .bib.")

        if uncited:
            findings.append(f"[INFO] Uncited .bib entries ({len(uncited)}): {', '.join(uncited[:10])}")

        arxiv_eprint_bad = []
        arxiv_url_bad = []
        vol_num_conflict = []
        for key, fields in bib_entries.items():
            has_eprint = bool(re.search(r"\beprint\s*=", fields, re.I))
            has_arxiv_note = bool(re.search(r"\bnote\s*=\s*[\{\"'][^\}\"']*arXiv preprint arXiv:", fields, re.I))
            is_arxiv = has_eprint or bool(re.search(r"arxiv", fields, re.I))
            has_url = bool(re.search(r"\burl\s*=", fields, re.I))
            has_vol = bool(re.search(r"\bvolume\s*=", fields, re.I))
            has_num = bool(re.search(r"\bnumber\s*=", fields, re.I))

            if has_eprint and not has_arxiv_note:
                arxiv_eprint_bad.append(key)
            if is_arxiv and has_url:
                arxiv_url_bad.append(key)
            if has_vol and has_num:
                vol_num_conflict.append(key)

        if arxiv_eprint_bad:
            findings.append(
                f"[WARN] Bib entries with eprint missing 'note={{arXiv preprint arXiv:...}}' (splncs04): "
                f"{', '.join(arxiv_eprint_bad[:8])}"
            )
        if arxiv_url_bad:
            findings.append(f"[WARN] arXiv entries still containing 'url' field: {', '.join(arxiv_url_bad[:8])}")
        if vol_num_conflict:
            findings.append(
                f"[INFO] Bib entries with both volume and number (check BibTeX warnings): "
                f"{', '.join(vol_num_conflict[:8])}"
            )

    return findings


def audit_pdf(pdf_path: Path, text_bottom: float) -> List[str]:
    findings: List[str] = []
    if not pdf_path.exists():
        return [f"[FAIL] PDF not found: {pdf_path}"]

    # 1. Pure-Python binary scan for leaked paths / tools
    raw = pdf_path.read_bytes()
    ascii_chunks = re.findall(rb"[ -~]{4,}", raw)
    joined = b"\n".join(ascii_chunks).decode("ascii", errors="ignore")
    leak_pats = [
        r"/home/[a-zA-Z0-9._-]+",
        r"/Users/[a-zA-Z0-9._-]+",
        r"C:\\Users\\[a-zA-Z0-9._-]+",
        r"\.git[/\\]",
        r"WPS\s*(?:Office|Presentation)",
    ]
    leaks = []
    for pat in leak_pats:
        hits = re.findall(pat, joined, re.I)
        if hits:
            leaks.append(f"{pat} -> {hits[0]}")
    if leaks:
        findings.append(f"[FAIL] Possible PDF binary/metadata leaks: {'; '.join(leaks)}")
    else:
        findings.append("[PASS] No obvious path or WPS metadata leaks in PDF bytes.")

    # 2. Optional pdfinfo check
    pdfinfo = shutil.which("pdfinfo")
    pages = None
    if pdfinfo:
        proc = subprocess.run([pdfinfo, str(pdf_path)], capture_output=True, text=True, check=False)
        if proc.returncode == 0:
            for line in proc.stdout.splitlines():
                if line.startswith("Pages:"):
                    try:
                        pages = int(line.split(":", 1)[1].strip())
                    except ValueError:
                        pass
                if re.match(r"^(Author|Creator|Producer|Title):", line):
                    val = line.split(":", 1)[1].strip()
                    if line.startswith("Author:") and val:
                        findings.append(f"[FAIL] Non-empty PDF Author metadata (double-blind risk): {val}")
                    elif line.startswith("Creator:") and re.search(r"wps|powerpoint|word|user", val, re.I):
                        findings.append(f"[WARN] Suspicious PDF Creator metadata: {val}")
            if pages is not None:
                findings.append(f"[INFO] PDF page count: {pages}")
    else:
        findings.append("[INFO] 'pdfinfo' not on PATH; skipped PDF metadata & page count check.")

    # 3. Optional pdftotext self-reference & last-page fill rate
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        proc = subprocess.run([pdftotext, str(pdf_path), "-"], capture_output=True, text=True, check=False)
        if proc.returncode == 0:
            self_refs = re.findall(
                r"(?:github\.com|gitlab\.com|our previous|our prior|in our earlier|code is available at)",
                proc.stdout,
                re.I,
            )
            if self_refs:
                findings.append(f"[WARN] Possible double-blind self-references in PDF text: {set(self_refs)}")
            else:
                findings.append("[PASS] No obvious self-identifying phrases in PDF text.")

        if pages:
            bproc = subprocess.run(
                [pdftotext, "-bbox", "-f", str(pages), "-l", str(pages), str(pdf_path), "-"],
                capture_output=True,
                text=True,
                check=False,
            )
            if bproc.returncode == 0:
                ymaxes = [float(v) for v in re.findall(r'yMax="([0-9.]+)"', bproc.stdout)]
                if ymaxes:
                    max_y = max(ymaxes)
                    fill = min(max_y / text_bottom * 100.0, 100.0)
                    findings.append(
                        f"[INFO] Last page (p.{pages}) fill estimate: max yMax={max_y:.1f}pt "
                        f"/ {text_bottom:.1f}pt ({fill:.1f}%)"
                    )
    else:
        findings.append("[INFO] 'pdftotext' not on PATH; skipped text self-ref and bbox fill check.")

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit academic paper LaTeX, BibTeX, and PDF.")
    parser.add_argument("--tex", type=Path, help="Main .tex file")
    parser.add_argument("--bib", type=Path, action="append", default=[], help="One or more .bib files")
    parser.add_argument("--pdf", type=Path, help="Compiled .pdf file for double-blind & layout checks")
    parser.add_argument("--max-abstract-words", type=int, default=200, help="Abstract word limit (default: 200)")
    parser.add_argument(
        "--text-bottom", type=float, default=700.0, help="Expected text block bottom yMax in pt (default: 700 for LNCS)"
    )
    args = parser.parse_args()

    if not args.tex and not args.pdf:
        parser.error("Provide at least --tex or --pdf.")

    all_lines: List[str] = []

    if args.tex:
        if not args.tex.exists():
            print(f"[FAIL] TeX file not found: {args.tex}", file=sys.stderr)
            return 2
        tex = load_tex_recursive(args.tex)

        # Auto-discover .bib if not explicitly provided
        bib_paths = list(args.bib)
        if not bib_paths:
            for m in re.finditer(r"\\bibliography\{([^}]+)\}", tex):
                for item in m.group(1).split(","):
                    item = item.strip()
                    if not item:
                        continue
                    cand = args.tex.resolve().parent / item
                    if not cand.suffix:
                        cand = cand.with_suffix(".bib")
                    if cand.exists():
                        bib_paths.append(cand)

        all_lines.append("=== 1. Abstract Audit ===")
        all_lines.extend(audit_abstract(tex, args.max_abstract_words))
        all_lines.append("\n=== 2. Prose & De-AI Quota Audit ===")
        all_lines.extend(audit_prose_de_ai(tex))
        all_lines.append("\n=== 3. LaTeX & BibTeX Integrity ===")
        all_lines.extend(audit_latex_and_bib(tex, bib_paths))

    if args.pdf:
        all_lines.append("\n=== 4. PDF Double-Blind & Layout Audit ===")
        all_lines.extend(audit_pdf(args.pdf, args.text_bottom))

    report = "\n".join(all_lines)
    print(report)
    return 1 if "[FAIL]" in report else 0


if __name__ == "__main__":
    raise SystemExit(main())

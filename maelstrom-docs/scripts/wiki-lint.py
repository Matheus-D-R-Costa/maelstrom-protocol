#!/usr/bin/env python3
"""
wiki-lint — verificador do segundo cérebro do Maelstrom.

Checa 6 coisas que já quebraram no passado e que degradam em silêncio:

  1. Links quebrados          (markdown e wikilinks remanescentes)
  2. Páginas órfãs            (sem nenhum link de entrada)
  3. Cobertura do index       (toda página listada)
  4. Index duplicado          (mesmo alvo duas vezes)
  5. Frontmatter              (presente e válido)
  6. Convenções de links      (sem wikilinks ou caminhos absolutos)

Uso:
    python3 maelstrom-docs/scripts/wiki-lint.py            # relatório
    python3 maelstrom-docs/scripts/wiki-lint.py --strict   # exit 1 se houver erro

Não corrige nada. Só reporta — corrigir é decisão humana.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]
WIKI = DOCS / "wiki"
INDEX = DOCS / "index.md"
DECISIONS = DOCS / "DECISIONS.md"

# Só convenções inequívocas; coerência de prosa exige revisão humana.
RETIRED = [
    (re.compile(r"\[\[[^\]]+\]\]"), "wikilink [[...]] — use [Título](arquivo.md)"),
]

# Caminho absoluto em link quebra para qualquer outra máquina e em CI.
ABSOLUTE_PATH = re.compile(r"\]\((?:file://|/|[A-Za-z]:[\\/])")

LINK_MD = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


class Report:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []

    def add(self, level: str, where: str, message: str) -> None:
        self.items.append((level, where, message))

    def errors(self) -> int:
        return sum(1 for level, _, _ in self.items if level == "ERRO")

    def render(self) -> str:
        if not self.items:
            return "OK — nenhum problema encontrado."
        order = {"ERRO": 0, "AVISO": 1}
        self.items.sort(key=lambda i: (order.get(i[0], 9), i[1]))
        lines = []
        for level, where, message in self.items:
            lines.append(f"[{level}] {where}: {message}")
        return "\n".join(lines)


def wiki_pages() -> list[Path]:
    return sorted(WIKI.glob("*.md"))


def check_links(report: Report) -> None:
    names = {p.stem for p in wiki_pages()}
    for page in wiki_pages():
        text = page.read_text(encoding="utf-8")
        for _, target in LINK_MD.findall(text):
            if target.startswith(("http://", "https://", "#", "mailto:", "file://")):
                continue
            clean = target.split("#")[0].strip()
            if not clean:
                continue
            candidate = (page.parent / clean).resolve()
            if not candidate.exists():
                report.add("ERRO", page.name, f"link quebrado → {target}")
            elif candidate.parent == WIKI and candidate.stem not in names:
                report.add("ERRO", page.name, f"link aponta para página fora da wiki → {target}")


def check_orphans(report: Report) -> None:
    inbound: dict[str, set[str]] = {p.stem: set() for p in wiki_pages()}
    for page in wiki_pages():
        text = page.read_text(encoding="utf-8")
        for _, target in LINK_MD.findall(text):
            clean = target.split("#")[0].strip()
            stem = Path(clean).stem
            if stem in inbound and stem != page.stem:
                inbound[stem].add(page.name)
    if INDEX.exists():
        index_text = INDEX.read_text(encoding="utf-8")
        for _, target in LINK_MD.findall(index_text):
            stem = Path(target.split("#")[0].strip()).stem
            if stem in inbound:
                inbound[stem].add("index.md")
    for stem, sources in sorted(inbound.items()):
        if not sources:
            report.add("AVISO", f"{stem}.md", "órfã — nenhum link de entrada")


def check_index_coverage(report: Report) -> None:
    if not INDEX.exists():
        report.add("ERRO", "index.md", "não existe")
        return
    index_text = INDEX.read_text(encoding="utf-8")
    listed = {Path(t.split("#")[0].strip()).stem for _, t in LINK_MD.findall(index_text)}
    for page in wiki_pages():
        if page.stem not in listed:
            report.add("AVISO", page.name, "não listada no index.md")


def check_index_duplicates(report: Report) -> None:
    if not INDEX.exists():
        return
    seen: dict[str, int] = {}
    for line_no, line in enumerate(INDEX.read_text(encoding="utf-8").splitlines(), 1):
        for _, target in LINK_MD.findall(line):
            stem = Path(target.split("#")[0].strip()).stem
            if stem in seen:
                report.add("AVISO", "index.md", f"alvo duplicado '{stem}' (linhas {seen[stem]} e {line_no})")
            else:
                seen[stem] = line_no


FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)
REQUIRED_KEYS = {"titulo", "tipo", "status", "atualizado", "decisoes", "supersede"}


def check_frontmatter(report: Report) -> None:
    for page in wiki_pages():
        text = page.read_text(encoding="utf-8")
        match = FRONTMATTER.match(text)
        if not match:
            report.add("ERRO", page.name, "frontmatter ausente")
            continue
        block = match.group(1)
        keys = {line.split(":", 1)[0].strip() for line in block.splitlines() if ":" in line}
        missing = REQUIRED_KEYS - keys
        if missing:
            report.add("ERRO", page.name, f"frontmatter sem {', '.join(sorted(missing))}")


def check_retired_patterns(report: Report) -> None:
    for page in wiki_pages():
        for line_no, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            for pattern, message in RETIRED:
                if pattern.search(line):
                    report.add("ERRO", f"{page.name}:{line_no}", message)


def check_absolute_paths(report: Report) -> None:
    for page in wiki_pages():
        for line_no, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            if ABSOLUTE_PATH.search(line):
                report.add("ERRO", f"{page.name}:{line_no}", "link com caminho absoluto — use caminho relativo")


def check_decision_refs(report: Report) -> None:
    if not DECISIONS.exists():
        report.add("AVISO", "DECISIONS.md", "não existe")
        return
    known = set(re.findall(r"\bD-\d{3}\b", DECISIONS.read_text(encoding="utf-8")))
    for page in wiki_pages():
        text = page.read_text(encoding="utf-8")
        match = FRONTMATTER.match(text)
        if not match:
            continue
        for ref in re.findall(r"\bD-\d{3}\b", match.group(1)):
            if ref not in known:
                report.add("ERRO", page.name, f"referencia decisão inexistente {ref}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint do segundo cérebro do Maelstrom")
    parser.add_argument("--strict", action="store_true", help="exit 1 se houver ERRO")
    args = parser.parse_args()

    report = Report()
    if not WIKI.is_dir():
        report.add("ERRO", "wiki/", "diretório não existe")
    check_links(report)
    check_orphans(report)
    check_index_coverage(report)
    check_index_duplicates(report)
    check_frontmatter(report)
    check_retired_patterns(report)
    check_absolute_paths(report)
    check_decision_refs(report)

    print(f"wiki-lint · {len(wiki_pages())} páginas")
    print(report.render())

    if args.strict and report.errors():
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

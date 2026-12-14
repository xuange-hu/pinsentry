"""pinsentry - unpinned dependency and action reference sentinel.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("PS001", 'action uses mutable tag', "high", 'GitHub Action referenced by tag instead of commit SHA'),
    Rule("PS002", 'npx without exact version', "high", 'npx -y resolves the latest matching tag each run'),
    Rule("PS003", 'unpinned package install', "medium", 'install command has no version constraint'),
    Rule("PS004", 'floating version range', "medium", 'dependency uses a floating range instead of a lock'),
)
RULE_BY_ID = {r.id: r for r in RULES}


_SHA_RE = re.compile(r"@[0-9a-f]{40}$", re.I)
_USES_RE = re.compile(r"uses:\s*([^\s]+)", re.I)


def audit_text(text: str, source: str = "ci.yml") -> Report:
    findings = []
    for i, raw in enumerate(text.splitlines(), 1):
        low = raw.lower()
        m = _USES_RE.search(raw)
        if m and "@" in m.group(1) and not _SHA_RE.search(m.group(1)):
            findings.append(make(RULE_BY_ID, source, i, "PS001", raw.strip()))
        if "npx" in low and "-y" in low and not re.search(r"npx[^\n]*@\d+\.\d+\.\d+\s*$", low):
            findings.append(make(RULE_BY_ID, source, i, "PS002", raw.strip()))
        if re.search(r"\bpip\s+install\s+[a-z0-9._-]+(\s|$)", low):
            findings.append(make(RULE_BY_ID, source, i, "PS003", raw.strip()))
        if re.search(r"@(\^|~|latest|x\b|\*)", low):
            findings.append(make(RULE_BY_ID, source, i, "PS004", raw.strip()))
    return build_report(findings, scanned=len(text.splitlines()))


def audit_file(path, *extra):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        report = Report()
        report.errors.append(str(exc))
        return report
    return audit_text(text, path.replace("\\", "/").split("/")[-1], *extra)

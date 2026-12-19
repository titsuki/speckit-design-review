"""Memory Document API 2.0. Derive an index from filtered evidence, never raw files."""
import json
import re
import sys

TARGET = "design-review.md"
ENGLISH = "design-review.en.md"


def excerpt(line):
    # Reject embedded IDs too, since truncation can turn one into a citation.
    line = line.strip()
    if re.search(r"specs[/\\]|E\d{5}|\[REDACTED\]|[<>]|\]\s*[(\[]", line, re.I):
        return ""
    return line[:180]


def summarize(text, legacy=False):
    # Memory masks the checksum in the opening marker. Never index manual
    # regions even if they contain a heading identical to a generated one.
    start, end = "<!-- design-review:begin ", "<!-- design-review:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        return []
    region, sep, _ = text.partition(start)[2].partition(end)
    if not sep:
        return []
    journal = "対話で確認した判断と保留事項" if legacy else "Interview History"
    summary, decisions, findings = (
        ("## 1. 設計概要", "## 3. 設計判断", "## 10. レビュー結果") if legacy else
        ("## 1. Executive Summary", "## 3. Design Decisions", "## 10. Review Findings")
    )
    body, sep, _ = region.partition(f"\n\n## {journal}\n\n")
    if not sep:
        return []
    entries = []
    heading = ""
    in_code = False
    seen = set()
    for line in body.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if line.startswith("## "):
            heading = line
            continue
        if heading == decisions and re.match(r"^### DD-\d+\s", line):
            value = excerpt(line[4:])
            if value and len(entries) < 5:
                entries.append("Decision: " + value)
        if heading in (summary, findings) and heading not in seen:
            if not line.strip() or line.startswith(("#", "|")):
                continue
            if value := excerpt(line):
                seen.add(heading)
                label = "Summary:" if heading == summary else "Finding:"
                entries.append(f"{label} {value}")
    return entries


def generate(payload):
    doc = payload["document"]
    if (payload["schema_version"], payload["plugin"], doc["target"]) != ("2.0", "design-review", TARGET):
        raise ValueError("unexpected request")
    ids = set(doc["evidence"])
    sources = [s for s in payload["sources"] if s["id"] in ids and re.fullmatch(r"E\d{5}", s["id"])]
    if not sources:
        raise ValueError("no evidence")
    # Prefer the English source for each feature. Never index its translation.
    reports = {}
    for source in sources:
        directory, _, name = source["path"].rpartition("/")
        if source["kind"] == "spec" and name in (ENGLISH, TARGET):
            if name == ENGLISH or directory not in reports:
                reports[directory] = source
    output = ["# Design Review Index", "", "These reviews describe design intent. Verify implementation and approval separately."]
    if not reports:
        output += ["", f"No reviews were collected. Sample evidence: {sources[0]['id']}"]
    used = 0
    for source in reports.values():
        lines = summarize(source["content"], legacy=source["path"].endswith("/" + TARGET))
        record = ["", f"## {source['id']}", ""]
        record += ["- " + line for line in lines] or ["No managed summary, decisions or findings could be extracted."]
        used += len("\n".join(record).encode()) + 1
        if used > 120_000:
            output += ["", "Remaining reviews omitted due to the size limit."]
            break
        output.extend(record)
    return {"schema_version": "2.0", "target": TARGET, "content": "\n".join(output) + "\n"}


if __name__ == "__main__":
    try:
        json.dump(generate(json.load(sys.stdin)), sys.stdout, ensure_ascii=False)
    except (KeyError, TypeError, ValueError):
        raise SystemExit(1)

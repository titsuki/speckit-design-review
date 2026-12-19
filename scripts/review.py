"""Spec Kit review persistence. The calling agent supplies the analysis and questions."""
import argparse
import html
import json
import os
import re
import sys
import tempfile
from pathlib import Path

import translation
from translation import checksum as digest

REPORT = "design-review.en.md"
TRANSLATION = "design-review.ja.md"
LEGACY = "design-review.md"
TOPICS = ("architecture", "decisions", "confidence", "risks", "simplicity",
          "quality", "traceability", "stakeholders", "security", "usability")
HEADINGS = ("Executive Summary", "Architecture", "Design Decisions", "Strengths and Weaknesses",
            "Risks and Failure Modes", "What Would We Have to Rewrite if Our Assumptions Changed?",
            "Quality Assessment",
            "Traceability", "Stakeholder Concerns", "Review Findings")
START = "<!-- design-review:begin "
END = "<!-- design-review:end -->"
LOG = "## Interview History"
QUESTION = re.compile(r"- (Q\d+) \[([a-z]+)\] (.+)")
RESPONSE = re.compile(r"  - (Confirmed|Deferred|Unresolved|Proposed) — (.+)")


def within(root, name):
    """Reject symlinks, even if they happen to point back into this project."""
    path = Path(name)
    if path.is_absolute():
        path = path.relative_to(root)
    if ".." in path.parts:
        raise ValueError("Choose a directory inside the project.")
    current = root
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("Symbolic links are not allowed.")
    return current


def feature_dir(root, explicit):
    name = explicit or os.getenv("SPECIFY_FEATURE_DIRECTORY")
    if not name:
        state = within(root, ".specify/feature.json")
        if state.is_file():
            name = json.loads(state.read_text(encoding="utf-8"))["feature_directory"]
        else:
            branch = os.getenv("SPECIFY_FEATURE")
            if branch:
                name = "specs/" + branch
            else:
                matches = list(within(root, "specs").glob("*/spec.md"))
                if len(matches) == 1:
                    name = matches[0].parent
    if not isinstance(name, (str, Path)) or not name:
        raise ValueError("Select a feature with --feature specs/NNN-name.")
    folder = within(root, name)
    if folder == root or folder.relative_to(root).parts[0] == ".specify":
        raise ValueError("Select a feature directory.")
    for file in ("spec.md", "plan.md"):
        if not within(root, folder / file).is_file():
            raise ValueError(f"Missing required file: {file}")
    return folder


def unpack(raw):
    if not raw:
        return "# Design Review\n\n", "", [], "\n\n## Manual Notes\n"
    if raw.count(START) != 1 or raw.count(END) != 1:
        raise ValueError("Refusing to overwrite an unmanaged or damaged review.")
    prefix, _, tail = raw.partition(START)
    marker, _, tail = tail.partition("\n")
    section, _, suffix = tail.partition(END)
    if marker != digest(section.encode()) + " -->":
        raise ValueError("The managed section was edited. Reconcile the changes before proceeding.")
    body, sep, journal = section.partition("\n\n" + LOG + "\n\n")
    if not sep:
        raise ValueError("Missing interview history.")
    entries = []
    for line in journal.splitlines():
        if match := QUESTION.fullmatch(line):
            qid, topic, text = match.groups()
            entries.append(dict(id=qid, topic=topic, question=html.unescape(text), status="Unresolved", note=""))
        elif entries and (match := RESPONSE.fullmatch(line)):
            entries[-1].update(status=match[1], note=html.unescape(match[2]))
        elif line and line != "No entries.":
            raise ValueError("Invalid interview history.")
    return prefix, body, entries, suffix


def pack(prefix, body, entries, suffix):
    lines = []
    for q in entries:
        lines.append(f"- {q['id']} [{q['topic']}] {html.escape(q['question'], quote=False)}")
        if q['note']:
            lines.append(f"  - {q['status']} — {html.escape(q['note'], quote=False)}")
    journal = "\n".join(lines) or "No entries."
    section = f"{body}\n\n{LOG}\n\n{journal}\n"
    if START in section or END in section or section.count(LOG) != 1 or "\x00" in section:
        raise ValueError("Reserved marker in input.")
    return prefix + START + digest(section.encode()) + " -->\n" + section + END + suffix


def validate_body(text, *, allow_legacy=False):
    expected = [f"{n}. {title}" for n, title in enumerate(HEADINGS, 1)]
    headings = re.findall(r"^## (.+)$", text, re.M)
    legacy = allow_legacy and headings[5:6] == ["6. Simplicity and Evolution"]
    if legacy:
        expected[5] = headings[5]
    if headings != expected or not text.startswith("## 1. "):
        raise ValueError("Use the ten English headings in references/report.md in order.")
    sections = re.split(r"^## .+\n?", text, flags=re.M)[1:]
    for part in sections:
        if not part.strip():
            raise ValueError("Each section must have content.")
    diagrams = re.findall(r"^```mermaid\n(.*?)^```$", sections[1], re.M | re.S)
    if not any(diagram.strip() for diagram in diagrams):
        raise ValueError("Section 2 requires a Mermaid diagram.")
    decisions = re.findall(r"^### (DD-[0-9]{3,})[ \t]+\S", sections[2], re.M)
    if not decisions or len(set(decisions)) != len(decisions):
        raise ValueError("Section 3 requires unique headings like ### DD-001 Decision title.")
    if not legacy:
        scenarios = re.findall(r"^### (.*)$", sections[5], re.M)
        if not scenarios or any(not title.rstrip().endswith("?") for title in scenarios):
            raise ValueError("Section 6 requires a question heading (### ...?) for each change.")


def one_line(value):
    text = " ".join(value.split())
    if not text or len(text) > 1000:
        raise ValueError("Questions and summaries must contain 1 to 1000 characters.")
    return text


def read_optional(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Expected a regular file: {path.name}")
    return path.read_bytes() if path.exists() else None


def persist(path, original, content, evidence, *, english=None):
    # Serialize writers and check the inputs again before replacing the report.
    import fcntl
    fd = os.open(path.parent, os.O_RDONLY)
    tmp = None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if source_hashes(Path.cwd(), path.parent) != evidence:
            raise ValueError("The source documents changed. Reload context.")
        if english is not None and read_optional(path.parent / REPORT) != english:
            raise ValueError("English review changed during translation. Reload context.")
        if read_optional(path) != original:
            raise ValueError("The review changed. Reload context.")
        if content == original:
            return
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            tmp = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        if original is not None:
            tmp.chmod(path.stat().st_mode & 0o777)
        tmp.replace(path)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)
        os.close(fd)


def source_hashes(root, folder):
    files = [folder / f for f in ("spec.md", "plan.md", "research.md", "tasks.md",
                                  "data-model.md", "quickstart.md")]
    contracts = within(root, folder / "contracts")
    if contracts.is_dir():
        files.extend(sorted(contracts.rglob("*")))
    sources = [within(root, file) for file in files if file.is_file()]
    return {str(file.relative_to(root)): digest(file.read_bytes()) for file in sources}


def execute(args):
    root = Path.cwd()
    folder = feature_dir(root, args.feature)
    evidence = source_hashes(root, folder)
    encoded_sources = json.dumps(evidence, sort_keys=True).encode()
    sources = dict(feature=str(folder.relative_to(root)), sources=list(evidence),
                   source_revision=digest(encoded_sources),
                   tasks="available" if str(folder.relative_to(root) / "tasks.md") in evidence else "deferred")
    if args.action == "sources":
        if args.resume:
            raise ValueError("Use context to resume an interview.")
        return sources
    path = within(root, folder / REPORT)
    previous = read_optional(path)
    ja_path = within(root, folder / TRANSLATION)
    japanese = read_optional(ja_path)
    legacy = within(root, folder / LEGACY) if previous is None else None
    prefix, body, entries, suffix = unpack((previous or b"").decode())

    def revision(data):
        return digest(encoded_sources + (data or b""))[:20]

    if args.resume and not body:
        raise ValueError("No English review to resume.")
    if args.action != "context":
        if args.revision != revision(previous):
            raise ValueError("Sources or review changed. Reload context.")
        if args.action == "translate":
            if not body:
                raise ValueError("Save the English report first.")
            validate_body(body, allow_legacy=True)
            status = translation.status(body, japanese)
            if status == "protected":
                raise ValueError("Refusing to overwrite an edited or unmanaged Japanese report.")
            if status != "current":
                translated = sys.stdin.read().strip()
                if not translated:
                    raise ValueError("Supply the ten Japanese report sections on standard input.")
                updated = translation.render(body, translated)
                persist(ja_path, japanese, updated, evidence, english=previous)
                japanese = updated
        elif args.action == "save":
            body = sys.stdin.read().strip()
            validate_body(body)
        else:
            if not body:
                raise ValueError("Save the English report first.")
            if not args.interactive:
                raise ValueError("Recording answers requires --interactive.")
            text = one_line(sys.stdin.read())
            if args.action == "ask":
                if any(q["status"] == "Unresolved" and not q["note"] for q in entries):
                    raise ValueError("Answer or defer the outstanding question first.")
                entries.append(dict(id=f"Q{len(entries)+1:03}", topic=args.topic,
                                    question=text, status="Unresolved", note=""))
            else:
                q = next((q for q in entries if q["id"] == args.id), None)
                if not q or q["status"] == "Confirmed":
                    raise ValueError("Choose an unconfirmed question. Record corrections as new questions.")
                q.update(status=args.status, note=text)
        if args.action != "translate":
            updated = pack(prefix, body, entries, suffix).encode()
            persist(path, previous, updated, evidence)
            previous = updated

    pending = [q for q in entries if q["status"] in ("Deferred", "Unresolved")]
    pending.sort(key=lambda q: (bool(q["note"]), q["topic"] != args.focus))
    return dict(sources, review=str(path.relative_to(root)),
                revision=revision(previous), exists=bool(previous),
                legacy_review=str(legacy.relative_to(root)) if legacy and legacy.is_file() else None,
                translation=str(ja_path.relative_to(root)), translation_status=translation.status(body, japanese),
                mode="interactive" if args.interactive else "auto", focus=args.focus,
                pending=pending, history=entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--feature")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--auto", action="store_true")
    mode.add_argument("--interactive", action="store_true")
    parser.add_argument("--focus", choices=TOPICS)
    parser.add_argument("--resume", action="store_true")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("sources", help="List feature sources without reading reviews or interviews")
    actions.add_parser("context")
    for name in ("save", "ask", "record", "translate"):
        sub = actions.add_parser(name)
        sub.add_argument("--revision", required=True)
        if name == "ask":
            sub.add_argument("--topic", choices=TOPICS, required=True)
        if name == "record":
            sub.add_argument("--id", required=True)
            sub.add_argument("--status", required=True,
                             choices=("Confirmed", "Deferred", "Unresolved", "Proposed"))
    args = parser.parse_args()
    if args.resume and not args.interactive:
        parser.error("--resume requires --interactive")
    try:
        print(json.dumps(execute(args), ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"review: {error}\n")


if __name__ == "__main__":
    main()

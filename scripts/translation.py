"""Validate Japanese Markdown supplied by the reviewing agent and track local edits."""
import hashlib
import re

HEADER = re.compile(r"<!-- design-review:ja source=([a-f0-9]{64}) content=([a-f0-9]{64}) -->\n")
JAPANESE = re.compile(r"[ぁ-んァ-ヶ一-龯]")
TOKENS = re.compile(
    r"`[^`\n]+`|\]\([^)]+\)|(?:DD-|DR-|[A-Z]+-|Q|T)[0-9]+|"
    r"Documented|Confirmed|Inferred|Proposed|Unresolved|Deferred|[0-9]+(?:\.[0-9]+)*"
)


def structure(line):
    prefix = re.match(r"^(?:#{1,6} (?:\d+\. )?|\s*[-*+] |\s*\d+\. |\|)?", line)
    return prefix[0], line.count("|"), sorted(TOKENS.findall(line))


def validate(body, japanese):
    source = body.split("\n")
    target = japanese.split("\n")
    if len(source) != len(target):
        raise ValueError(f"Expected {len(source)} Japanese report lines, got {len(target)}.")
    fence = None
    for number, (line, translated) in enumerate(zip(source, target), 1):
        literal = True
        if fence:
            if re.fullmatch(fence[0] + "{%d,}" % len(fence), line.strip()):
                fence = None
        elif match := re.match(r"^\s*(`{3,}|~{3,})", line):
            fence = match[1]
        elif line.strip() and not re.fullmatch(r"\|[ |:-]+\|", line):
            literal = False
        if literal:
            if line != translated:
                raise ValueError(f"Preserve code, blank lines and separators at report line {number}.")
        elif (not translated.strip() or translated.splitlines() != [translated]
              or "\x00" in translated or re.search(r"^\s*(`{3,}|~{3,})|<!--", translated)
              or re.findall(r"<[^>]+>", line) != re.findall(r"<[^>]+>", translated)
              or structure(line) != structure(translated)
              or (line.startswith("## ") and not JAPANESE.search(translated))):
            raise ValueError(f"Invalid Japanese translation at report line {number}.")
    if fence:
        raise ValueError("Close the English report's code fences before translating.")


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def render(body, japanese):
    validate(body, japanese)
    content = ("# 設計レビュー\n\n" + japanese + "\n").encode()
    header = f"<!-- design-review:ja source={checksum(body.encode())} content={checksum(content)} -->\n"
    return header.encode() + content


def status(body, existing):
    if existing is None:
        return "missing"
    header, _, content = existing.partition(b"\n")
    match = HEADER.fullmatch(header.decode("ascii", errors="replace") + "\n")
    if not match or checksum(content) != match[2]:
        return "protected"
    return "current" if checksum(body.encode()) == match[1] else "stale"

"""Generate backend/src/data/oa.json from the vendored OA-practice mocks.

Run once (and re-run if the mocks change):  python -I tools/build_oa.py

Each mock is split across the app's two trees: its server code + README live in
backend/src/oa-practice/<mock>/, and its (reference-only) client in
frontend/src/oa-practice/<mock>/ when it has one. This parses the collection's
top-level README table (domain / tests / stack / zip) and each mock's README
(title + first paragraph) into a static catalog the "OA Practice" area serves.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "backend" / "src" / "oa-practice"          # backend tree holds READMEs + table
FRONTEND_SRC = ROOT / "frontend" / "src" / "oa-practice"  # only mocks with a client
OUT = ROOT / "backend" / "src" / "data" / "oa.json"

EMOJI = {
    "mock-01-returns-desk": "📦",
    "mock-02-leave-desk": "🏖️",
    "mock-03-stock-count-desk": "📊",
    "mock-04-help-desk": "🎫",
    "mock-05-equipment-loan-desk": "🎒",
    "mock-06-shift-roster-desk": "🗓️",
    "mock-07-event-signup-desk": "🎟️",
    "mock-08-work-order-desk": "🛠️",
    "mock-09-room-booking-desk": "🏢",
}

# Shared, read-only "assessment helper" rules, summarized from each mock's
# AI_ASSISTANT_RULES.md (identical in spirit across mocks).
RULES = [
    "The AI assistant acts as a read-only assessment helper: it reads the repo and your pasted output, but never edits files, runs commands, or writes the fix.",
    "It points to the likely problem by file and line (path:start-end) and says how the code differs from the README — it does not give step-by-step fixes or exact lines to type.",
    "It does not teach, summarize tests, name which test to do next, or say how many bugs there are.",
    'Your first message to it must be: "Read AI_ASSISTANT_RULES.md and follow it."',
]


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def first_heading(md: str) -> str:
    m = re.search(r"^#\s+(.+)$", md, re.M)
    title = m.group(1).strip() if m else ""
    # Drop a trailing "(stack)" note from the heading, e.g. "Returns Desk (React + Django)".
    return re.sub(r"\s*\(.*\)\s*$", "", title).strip()


def first_paragraph(md: str) -> str:
    lines = md.split("\n")
    seen_heading = False
    for line in lines:
        if line.startswith("# "):
            seen_heading = True
            continue
        if seen_heading and line.strip():
            return line.strip()
    return ""


def how_to(md: str) -> list:
    """Extract the numbered list under '## How to practice'."""
    m = re.search(r"##\s+How to practice\s*\n(.*?)(?:\n##\s|\Z)", md, re.S)
    if not m:
        return []
    steps = re.findall(r"^\d+\.\s+(.*)$", m.group(1), re.M)
    # Strip markdown bold/links, collapse whitespace.
    clean = []
    for s in steps:
        s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
        s = re.sub(r"\[(.+?)\]\([^)]+\)", r"\1", s)
        clean.append(re.sub(r"\s+", " ", s).strip())
    return clean


def main():
    main_md = read_text(SRC / "README.md")

    # Table rows: | [id](id) | domain | tests | stack | [zip](url) |
    row = re.compile(
        r"\|\s*\[(mock-[^\]]+)\]\([^)]+\)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*\[[^\]]+\]\(([^)]+)\)\s*\|"
    )
    mocks = []
    for n, m in enumerate(row.finditer(main_md), start=1):
        mid, domain, tests, stack, url = m.groups()
        mock_md = read_text(SRC / mid / "README.md")
        has_frontend = (FRONTEND_SRC / mid).is_dir()
        mocks.append({
            "id": mid,
            "n": n,
            "emoji": EMOJI.get(mid, "🧩"),
            "title": first_heading(mock_md),
            "domain": domain.strip(),
            "stack": stack.strip(),
            "tests": int(tests),
            "description": first_paragraph(mock_md),
            "backendPath": f"backend/src/oa-practice/{mid}",
            "frontendPath": f"frontend/src/oa-practice/{mid}" if has_frontend else None,
            "downloadUrl": url.strip(),
        })

    data = {
        "meta": {
            "id": "oa",
            "emoji": "🧑‍💻",
            "name": "OA Practice",
            "tagline": "9 full-stack debugging mocks for AI-assisted assessments",
            "color": "#14b8a6",
        },
        "intro": (
            "Practice mocks for AI-assisted coding online assessments: an unfamiliar full-stack "
            "repo with failing tests and an AI assistant in the editor. About 60 minutes to find "
            "the bugs and make the tests pass. Each mock's server code lives under "
            "backend/oa-practice/ and its client (when it has one) under frontend/oa-practice/; "
            "each card below also links to a downloadable copy."
        ),
        "howTo": how_to(main_md),
        "rules": RULES,
        "mocks": mocks,
    }

    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} with {len(mocks)} mocks")
    for m in mocks:
        print(f"  {m['n']:>2}. {m['emoji']} {m['title']} [{m['stack']}] — {m['tests']} tests")


if __name__ == "__main__":
    main()

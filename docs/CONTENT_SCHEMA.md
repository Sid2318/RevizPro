# algoura: content schema

Content lives in `server/data/subjects/<subject>/` as **JSON files only** (strict JSON: double quotes, no comments, no trailing commas, `\n` for newlines inside strings).

```
subjects/<id>/meta.json            (already created, do not edit)
subjects/<id>/topics/NN-name.json  each file = JSON ARRAY of Topic objects (NN = ordering prefix)
subjects/<id>/quiz-<x>.json        JSON ARRAY of quiz questions   (any file starting with "quiz")
subjects/<id>/cheatsheet-<x>.json  Cheat sheet object             (any file starting with "cheatsheet")
```
Validate with:  `python3 tools/validate_content.py <subject>`   (must print OK before you finish).

IMPORTANT for correctness: **frames of algorithm dry runs must be produced by running real code**. Write a Python generator script in `tools/gen/<subject>_<name>.py` that executes the algorithm, records a frame per step, and writes the topic JSON. Run it. Do not hand-write long frame lists (they will be wrong). Hand-written frames are OK only for short (<8 frame) conceptual animations.

## Topic
```json
{
  "id": "bubble-sort",              // unique slug within the subject
  "section": "Sorting",             // group heading in the sidebar (topics with same section must be adjacent)
  "emoji": "🫧",
  "title": "Bubble Sort",
  "summary": "One line: what it is and why it matters.",
  "concepts": [ {"h": "Idea", "p": "2-4 sentences, plain language.", "analogy": "optional one-liner real-life analogy"} ],   // 3-6 items
  "complexity": {"time": "O(n^2)", "space": "O(1)", "notes": "best O(n) with early exit"},   // optional (DSA mostly; others may use it for cost facts)
  "visuals": [ Visual ],            // 1-3 animated visuals (see below)
  "examples": [ Example ],          // 1-3 worked examples
  "takeaways": ["short bullet", "..."],   // 2-5
  "pitfalls": ["common mistake", "..."]   // optional
}
```
## Example
```json
{ "title": "Sort [5,1,4,2]", "problem": "optional statement",
  "code": {"lang": "python", "text": "def f(a):\n    ..."},        // or "codes": {"python": "...", "java": "...", "cpp": "..."} for multi-language tabs
  "dryRun": [ {"step": "i=0, j=0", "state": "[5,1,4,2] -> compare 5>1 -> swap -> [1,5,4,2]"} ],   // optional table
  "explanation": "optional short text" }
```
`lang` values: python, java, cpp, c, js, sql, bash, text.  At least one example per topic should contain code (or SQL for DBMS, pseudo-code for OS/CN).

## Visual (animated, step-by-step player; the user can play/pause/step/scrub)
```json
{ "title": "Dry run on [5,1,4,2]", "kind": "array|grid|diagram|sequence|timeline|table|code",
  "code": {"lang": "python", "lines": ["def f(a):", "    ..."]},   // optional (required for kind=code). Lines are 1-based in frames.
  ...kind specific base data...,
  "frames": [ Frame, ... ] }                                    // 2..60 frames
```
### Fields allowed in EVERY frame
- `"note"`: string, explanation of this step (always provide!).
- `"line"`: int or [ints], 1-based code line(s) to highlight.
- `"vars"`: object name -> value (shown as a variable watch table), e.g. {"i":0,"sum":7}.
- `"out"`: string, console output / extra status line.
- `"lists"`: [{"name":"Stack","items":[1,2,3],"kind":"stack|queue|list"}], auxiliary data structures shown as boxes (stack = vertical, queue/list = horizontal).

### State names (for highlighting) — only these are allowed
active, compare, swap, found, done, dim, pivot, window, visited, match, mismatch, error, current, new, remove

### kind = "array"
Frame: `"cells": [..]` (inherits previous frame if omitted), `"states": {"0":"compare","3":"swap"}` (index -> state; NOT inherited), `"pointers": {"i":1,"j":3}` (label -> index, drawn as arrows under cells; NOT inherited).
For several arrays use `"arrays": [{"name":"arr","cells":[..],"states":{},"pointers":{}}, {"name":"dp", ...}]` instead (arrays inherits if omitted).
Cells may be numbers or short strings (chars). Keep arrays <= 16 cells.

### kind = "grid"   (2D: DP tables, matrices, memory/page tables, flood fill)
Visual-level optional: `"rowLabels": [..]`, `"colLabels": [..]`.
Frame: `"grid": [[..],[..]]` (inherits if omitted), `"states": {"1,2":"active"}` ("row,col" -> state; NOT inherited). Keep <= 12 x 12.

### kind = "diagram"  (graphs, trees, linked lists, class diagrams, layers, state machines, ER diagrams, B+ trees)
Visual-level required: `"diagram": {"viewBox":[640,360], "nodes":[{"id":"A","x":100,"y":60,"label":"A","sub":["optional","extra lines (class fields etc.)"],"shape":"circle|box","w":90,"h":40}], "edges":[{"from":"A","to":"B","label":"5","directed":true,"dashed":false}]}`
(circle default radius 22; box uses w,h; if `sub` is given the box grows to fit; coordinates are the node CENTER, keep inside viewBox.)
Frame: `"states": {"A":"visited"}` (node id -> state), `"edgeStates": {"A-B":"active"}` (edge "from-to" -> state; undirected edges also match "to-from"), `"labels": {"A":"d=0"}` (small text shown above a node), all NOT inherited.

### kind = "sequence"  (message sequence: TCP handshake, TLS, DNS, HTTP, 2PC, client/server)
Visual-level: `"actors": ["Client","Server"]`, `"messages": [{"from":"Client","to":"Server","label":"SYN seq=100","dashed":false}, ...]`
Frame: `"step": n` (0..len(messages): the first n messages are drawn, message n highlighted), `"states": {"Client":"SYN_SENT"}` (small label under actor; NOT inherited).

### kind = "timeline"  (Gantt chart: CPU scheduling, disk head moves, schedules of transactions)
Visual-level: `"rows": ["P1","P2","CPU"]`, `"bars": [{"row":"CPU","start":0,"end":3,"label":"P1","color":1}]` (color = integer 0..7 for consistent hues per process), optional `"maxTime": 12`.
Frame: `"time": t` (bars are drawn clipped at time t; a vertical cursor at t).

### kind = "table"  (SQL results, joins, normalization, buffer pools)
Frame: `"tables": [{"name":"Students","columns":["id","name"],"rows":[[1,"Ann"],[2,"Bob"]],"rowStates":{"0":"match"},"cellStates":{"1,1":"active"}}]` (inherits previous frame if omitted; rowStates/cellStates are taken from the current frame's table object only).

### kind = "code"  (pure code tracing: OOP, SQL, pseudo-code; needs `code`)
Frame only uses common fields: line, vars, out, lists, note. Optionally also `"states"` ignored.

## Quiz question
`{"topic":"Sorting","q":"...?","options":["a","b","c","d"],"answer":1,"explain":"why"}`  (exactly 4 options, answer = 0-based index). Provide >= 25 questions per subject-agent covering all its topics, mixed difficulty, some with code snippets inline in the question text (use \n).

## Cheat sheet
`{"sections":[{"title":"Sorting","items":[["Bubble","O(n^2) time, stable, O(1) space"],["Merge","O(n log n), stable, O(n) space"]]}], "extra":[{"title":"Big-O ranking","rows":[["O(1)","constant"],["O(log n)","binary search"]]}]}`

## Style rules
- Beginner friendly, but technically correct. Use concrete numbers in examples. Short sentences. No filler.
- Plain ASCII in code. Emoji only in the topic `emoji` field and optional analogies.
- Every concept topic: concepts first, then visuals, then examples with code and dry runs.

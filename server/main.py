"""FastAPI backend (replaces the old Express server). Run: uvicorn main:app --port 4000"""
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DIST = ROOT.parent / "client" / "dist"


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def pick(items, *keys):
    return [{k: x.get(k) for k in keys} for x in items]


# ---------- System Design (area "sd") ----------
topics = read(DATA / "topics.json") + read(DATA / "concepts.json")
cases = read(DATA / "cases.json")
exercises = read(DATA / "exercises.json")
cheatsheet = read(DATA / "cheatsheet.json")
cheatsheet["sections"] += read(DATA / "cheatsheet2.json")["sections"]
quiz = read(DATA / "quiz.json")
for i, q in enumerate(read(DATA / "quiz2.json")):
    quiz.append({**q, "id": len(quiz) + i + 1})

# ---------- Other subjects ----------
SUBJ = DATA / "subjects"
ORDER = ["dsa", "os", "cn", "oop", "dbms"]


def load_subject(d: Path):
    meta = read(d / "meta.json")
    tp = []
    for f in sorted((d / "topics").glob("*.json")):
        tp += read(f)
    qz = []
    for f in sorted(d.glob("quiz*.json")):
        qz += read(f)
    for i, q in enumerate(qz):
        q["id"] = i + 1
    cheat = {"sections": [], "extra": []}
    for f in sorted(d.glob("cheatsheet*.json")):
        c = read(f)
        cheat["sections"] += c.get("sections", [])
        cheat["extra"] += c.get("extra", [])
    return {"meta": meta, "topics": tp, "quiz": qz, "cheat": cheat}


subjects = {d.name: load_subject(d) for d in SUBJ.iterdir() if (d / "meta.json").exists()}
sids = sorted(subjects, key=lambda s: ORDER.index(s) if s in ORDER else 99)

app = FastAPI(title="Study Material API")


class Check(BaseModel):
    id: int
    choice: int


def find(items, key, val, msg):
    for x in items:
        if x["id"] == val:
            return x
    raise HTTPException(404, msg)


def check(items, body: Check):
    item = find(items, "id", body.id, "Question not found")
    return {"correct": item["answer"] == body.choice, "answer": item["answer"], "explain": item.get("explain")}


def quiz_public(items):
    return pick(items, "id", "topic", "q", "options")


def subj(sid):
    if sid not in subjects:
        raise HTTPException(404, "Subject not found")
    return subjects[sid]


# System design
@app.get("/api/topics")
def list_topics():
    return pick(topics, "id", "emoji", "title", "tagline")


@app.get("/api/topics/{tid}")
def get_topic(tid: str):
    return find(topics, "id", tid, "Topic not found")


@app.get("/api/cases")
def list_cases():
    return pick(cases, "id", "emoji", "title", "tagline")


@app.get("/api/cases/{cid}")
def get_case(cid: str):
    return find(cases, "id", cid, "Case study not found")


@app.get("/api/exercises")
def get_exercises():
    return exercises


@app.get("/api/cheatsheet")
def get_cheatsheet():
    return cheatsheet


@app.get("/api/quiz")
def get_quiz():
    return quiz_public(quiz)


@app.post("/api/quiz/check")
def post_quiz_check(body: Check):
    return check(quiz, body)


# Subjects
@app.get("/api/subjects")
def list_subjects():
    return [{**subjects[s]["meta"], "topicCount": len(subjects[s]["topics"]), "quizCount": len(subjects[s]["quiz"])} for s in sids]


@app.get("/api/subjects/{sid}")
def get_subject(sid: str):
    s = subj(sid)
    return {**s["meta"], "topics": pick(s["topics"], "id", "section", "emoji", "title", "summary")}


@app.get("/api/subjects/{sid}/topics/{tid}")
def get_subject_topic(sid: str, tid: str):
    return find(subj(sid)["topics"], "id", tid, "Topic not found")


@app.get("/api/subjects/{sid}/cheatsheet")
def get_subject_cheat(sid: str):
    return subj(sid)["cheat"]


@app.get("/api/subjects/{sid}/quiz")
def get_subject_quiz(sid: str):
    return quiz_public(subj(sid)["quiz"])


@app.post("/api/subjects/{sid}/quiz/check")
def post_subject_check(sid: str, body: Check):
    return check(subj(sid)["quiz"], body)


# Built React app (after `npm run build` in client/)
if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        f = (DIST / path).resolve()
        if path and f.is_file() and DIST in f.parents:
            return FileResponse(f)
        return FileResponse(DIST / "index.html")

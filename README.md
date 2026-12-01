# FRIDAY remembers

FRIDAY keeps its tasks and chats in one SQLite file, `friday.db`, so a restart no longer wipes them.
It is for me, every time I come back to FRIDAY the next day and my tasks and last conversation are still there.

## Schema

![The three tables: tasks, chats, messages, with messages.chat_id pointing at chats.id](db/schema.png)

Three tables:
- **tasks** — `id` (primary key), `title`, `done` (0 or 1), `created_at`.
- **chats** — `id` (primary key), `created_at`.
- **messages** — `id` (primary key), `chat_id` (points at `chats.id`), `who` ("me" or "friday"), `text`, `created_at`.

One chat has many messages; each message belongs to exactly one chat.

## Run the tests


FRIDAY keeps its tasks and chats in one SQLite file, `friday.db`, so a restart no longer wipes them.
It is for me, every time I come back to FRIDAY the next day and my tasks and last conversation are still there.

## Schema

![The three tables: tasks, chats, messages, with messages.chat_id pointing at chats.id](db/schema.png)

Three tables:

- **tasks** — `id` (primary key), `title`, `done` (0 or 1), `created_at` (filled in by SQLite).
- **chats** — `id` (primary key), `created_at`.
- **messages** — `id` (primary key), `chat_id` (points at `chats.id`), `who` ("me" or "friday"),
  `text`, `created_at`.

One chat has many messages; each message belongs to exactly one chat.

## What is in this repo

- `friday_db.py` — the database module: `connect`, `migrate`, `add_task`, `list_tasks`,
  `add_chat`, `add_message`, `last_messages`, `start_chat`.
- `db/migrations/` — numbered migrations, one statement each, never edited after they run.
- `db/schema.png` — the schema drawing.
- `tests/test_db.py` — restart, sneaky-name, transaction, migration and foreign-key tests.
- `server/server.py` — the FastAPI server: `/health`, `/chat`, `/tasks`, `/chats/{id}/messages`.
- `requirements.txt` — pinned versions.
- `.github/workflows/tests.yml` — runs the tests on every push.

## Run the tests

python -m pip install -r requirements.txt
python -m pytest

With uv: `uv pip install -r requirements.txt`. On a Mac or Linux, use `python3`.

## Run the server

Start from this top folder so `server/server.py` can `import friday_db`:
python -m uvicorn server.server:app --reload --port 8000

text

Open `http://localhost:8000/docs`, add a task, stop the server (Ctrl+C), start it again —
`GET /tasks` still lists it.

## Reset the database

`friday.db` only holds what you typed while trying FRIDAY out. Stop the server and delete
the file: the next start creates it again, empty, and runs every migration.
Your job: insert db/schema.png and check the image renders on GitHub's preview. Rewrite the first two lines in your own voice if you like — that's the brief's example, but it says "in your own words."

6. tests/test_db.py — add one test of your own
The starter has 7 tests (the brief asks for at least 5 — you're covered). It also asks you to add one of your own. Here's a small, meaningful one: a task saved before closing is also visible with a done=True filter after reopening — it proves the restart works and the filter works on a reopened connection, not just the same one.

Paste this at the bottom of tests/test_db.py:

python
def test_a_done_filter_survives_a_restart(tmp_path):
    """A task I finished, then closed and reopened the database, is still visible as done."""
    db = fresh(tmp_path)
    task_id = friday_db.add_task(db, "buy milk")
    with db:
        db.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
    db.close()
    db = friday_db.connect(tmp_path / "t.db")
    done = friday_db.list_tasks(db, done=True)
    not_done = friday_db.list_tasks(db, done=False)
    assert [t["title"] for t in done] == ["buy milk"], f"after a restart, done=True should give ['buy milk'], got {done!r}"
    assert not_done == [], f"after a restart, done=False should give [], got {not_done!r}"
    db.close()
7. .gitignore — confirm this line exists
The starter should already have it, but check:

text
friday.db
.env
After your first server run, git status should not list friday.db. If it does, add the line and commit.

Now the sequence — what your helper does, in order
Paste friday_db.py (file 1). Run python -m pytest. Expected: all 7 pass, or the FK test fails on TODO 3 — if so, that's fine, next step fixes it.

Paste 003_messages.sql (file 2). Delete friday.db if it exists. Run python -m pytest again. Expected: all 7 pass.

Paste server/server.py (file 3), restoring your friday_reply model call. Start the server: python -m uvicorn server.server:app --reload --port 8000. Open /docs.

In /docs: POST /tasks with title buy milk. GET /tasks — it's there. Stop the server. Start it again. GET /tasks — still there. That's the restart proof.

POST /chat with {"message": "hello"} — note the chat_id it returns. GET /chats/{id}/messages — you see "me: hello" and "friday: ...". Restart. GET /chats/{id}/messages again — still there.

Paste the extra test (file 6). python -m pytest — 8 pass.

Paste PLAN.md Part 5 (file 4) — rewrite the five questions in your words. Paste README.md (file 5) — add db/schema.png.

Draw db/schema.png — dictate to your helper: "three boxes. Left box tasks: id (underlined), title, done, created_at. Middle box chats: id (underlined), created_at. Right box messages: id (underlined), chat_id, who, text, created_at. Arrow from messages.chat_id to chats.id, label one-chat-many-messages." Photograph it, save as db/schema.png.

Commit across 2+ days (Owned check needs 5 commits). Run .converge setup with the code word from your project page.

Write the write-up — when you're ready, I'll draft it and you correct.

Tell me two things after step 1 and step 2 run:

Is pytest green after friday_db.py + 003_messages.sql?

Did GET /tasks survive a restart in /docs?

If both are yes, everything left is yours (drawing, commits, write-up) and I'll draft the write-up on request.


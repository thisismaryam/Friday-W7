"""FRIDAY's memory tests. Run them from the repo's top folder (the one that holds friday_db.py):

    python -m pytest

Every test gets its own empty folder from pytest (tmp_path, Week 7 deck 5, test-memory), so none of them ever
touches your real friday.db. They fail until you fill in the TODOs in friday_db.py and
db/migrations/003_messages.sql, and each message names the TODO to look at.
Add your own tests too: a bug you find is a test you can write.
"""
import sqlite3

import friday_db

SNEAKY = "x' OR '1'='1"


def fresh(tmp_path, name="t.db"):
    """A brand-new database file, migrated, like a first start of the server."""
    db = friday_db.connect(tmp_path / name)
    friday_db.migrate(db)
    tables = []
    for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"):
        tables.append(row[0])
    for table in ("chats", "messages", "tasks"):
        assert table in tables, f"TODO 2 in friday_db.py: after migrate() a new database should have the tables chats, messages and tasks, but it has {tables}. migrate() should run every file in db/migrations in number order."
    return db


def test_migrate_reaches_the_last_file_and_a_second_run_changes_nothing(tmp_path):
    db = fresh(tmp_path)
    assert friday_db.version(db) == 3, f"TODO 2: after migrate() PRAGMA user_version should be 3 (the number of the last file in db/migrations), but it is {friday_db.version(db)}."
    try:
        friday_db.migrate(db)
    except sqlite3.Error as e:
        raise AssertionError(f"TODO 2: running migrate() a second time crashed ({e}). Skip every file whose number is not bigger than version(db).") from None
    assert friday_db.version(db) == 3, "TODO 2: a second migrate() should leave the version at 3."


def test_a_task_survives_a_restart(tmp_path):
    db = fresh(tmp_path)
    task_id = friday_db.add_task(db, "buy milk")
    assert isinstance(task_id, int), f"TODO 4 in friday_db.py: add_task() should return the new task's id (cursor.lastrowid), but it returned {task_id!r}."
    db.close()  # FRIDAY stops
    db = friday_db.connect(tmp_path / "t.db")  # and starts again, on the same file
    tasks = friday_db.list_tasks(db)
    assert tasks == [{"id": task_id, "title": "buy milk", "done": False}], f"TODO 4 and TODO 5: after closing and opening the file again, list_tasks() should give [{{'id': {task_id}, 'title': 'buy milk', 'done': False}}], but it gave {tasks!r}. Did add_task() save inside with db:?"


def test_a_sneaky_title_is_stored_as_plain_text(tmp_path):
    db = fresh(tmp_path)
    friday_db.add_task(db, "plain task")
    friday_db.add_task(db, SNEAKY)
    titles = []
    for task in friday_db.list_tasks(db):
        titles.append(task["title"])
    assert titles == ["plain task", SNEAKY], f"TODO 4 and TODO 5: list_tasks() should return exactly the two titles added, ['plain task', {SNEAKY!r}], but it returned {titles!r}. Every value goes in through a ? placeholder."


def test_list_tasks_can_keep_only_done_or_not_done(tmp_path):
    db = fresh(tmp_path)
    friday_db.add_task(db, "buy milk")
    second = friday_db.add_task(db, "call Gran")
    with db:
        db.execute("UPDATE tasks SET done = 1 WHERE id = ?", (second,))
    done = friday_db.list_tasks(db, done=True)
    not_done = friday_db.list_tasks(db, done=False)
    assert [t["title"] for t in done] == ["call Gran"], f"TODO 5: list_tasks(db, done=True) should give only the finished task, call Gran, but it gave {done!r}."
    assert [t["title"] for t in not_done] == ["buy milk"], f"TODO 5: list_tasks(db, done=False) should give only buy milk, but it gave {not_done!r}."


def test_last_messages_are_the_newest_shown_oldest_first(tmp_path):
    db = fresh(tmp_path)
    chat_id = friday_db.add_chat(db)
    assert isinstance(chat_id, int), f"TODO 6 in friday_db.py: add_chat() should return the new chat's id, but it returned {chat_id!r}."
    for word in ("one", "two", "three", "four", "five"):
        friday_db.add_message(db, chat_id, "me", word)
    got = friday_db.last_messages(db, chat_id, n=3)
    texts = []
    for message in got:
        texts.append(message["text"])
    assert texts == ["three", "four", "five"], f"TODO 7 and TODO 8: last_messages(db, chat_id, n=3) should give the newest three, oldest first: ['three', 'four', 'five'], but it gave {texts!r}."
    assert got[0]["who"] == "me" and got[0]["at"], f"TODO 8: each message should be a dict with who, text and at (when it was saved), but the first was {got[0]!r}."


def test_a_message_for_a_chat_that_does_not_exist_is_refused(tmp_path):
    db = fresh(tmp_path)
    try:
        friday_db.add_message(db, 999, "me", "hello?")
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("TODO 1 and TODO 3 (and TODO 7): a message for chat 999, which doesn't exist, should be refused with sqlite3.IntegrityError. Turn foreign keys on in connect(), and add REFERENCES chats(id) to chat_id in db/migrations/003_messages.sql.")
    count = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    assert count == 0, f"TODO 7: the refused message should not be saved, but the messages table holds {count} rows."


def test_a_chat_and_its_first_message_are_saved_together_or_not_at_all(tmp_path):
    db = fresh(tmp_path)
    chat_id = friday_db.start_chat(db, "me", "hello, FRIDAY")
    assert isinstance(chat_id, int), f"TODO 9 in friday_db.py: start_chat() should return the new chat's id, but it returned {chat_id!r}."
    try:
        friday_db.start_chat(db, "me", None)  # None breaks the message's NOT NULL rule, so the second write fails
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("TODO 9: start_chat(db, 'me', None) should stop with sqlite3.IntegrityError: a message's text can't be empty (NOT NULL).")
    chats = db.execute("SELECT COUNT(*) FROM chats").fetchone()[0]
    assert chats == 1, f"TODO 9: when the message fails, its chat must not be saved either (one with db: block for both), but there are {chats} chats instead of 1."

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
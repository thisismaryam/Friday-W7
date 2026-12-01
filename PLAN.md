# My plan

## Week 7 — Memory

### What FRIDAY must remember after a restart
...

### What FRIDAY must remember after a restart

- **Tasks.** Each task has a `title` and a `done` flag (finished or not).
- **Chats.** Each chat has an id and a `created_at` when it started.
- **Messages.** Each message belongs to one chat, and has `who` said it ("me" or "friday"),
  the `text`, and `created_at` when it was saved. A chat has many messages; each message
  belongs to exactly one chat.

### The five questions I will ask the database

1. Which tasks are not done yet?
2. Which tasks did I finish this week?
3. What are the last 20 messages of this chat, oldest first?
4. How many chats did I start?
5. What did I say in this chat, and when?

(SQL guesses for these go under them in step 2, next to the schema drawing.)

### Done lines I can check

- After a restart, `GET /tasks` still lists yesterday's tasks.
- After a restart, `GET /chats/{id}/messages` still shows the last messages of that chat.
- A task titled `x' OR '1'='1` is stored as plain text and `list_tasks` returns exactly what was added.
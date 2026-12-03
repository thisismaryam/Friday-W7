## Part 5 — Memory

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

What was the last project I worked on, and what progress did I make?
What problems or errors did I encounter recently?
What tasks did I plan to complete but haven't finished yet?
What instructions or advice did I receive from my teacher?
What tools, technologies, and programming languages did I use this week?

(SQL guesses for these go under them in step 2, next to the schema drawing.)

### Done lines I can check

- After a restart, `GET /tasks` still lists yesterday's tasks.
- After a restart, `GET /chats/{id}/messages` still shows the last messages of that chat.
- A task titled `x' OR '1'='1` is stored as plain text and `list_tasks` returns exactly what was added.


#adding changes to the file so i can commit 
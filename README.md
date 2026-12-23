# STUDYSYSTEM

An MCP server that plans and tracks a student's semester: courses, past exams, topics, a ranked
study plan, logged hours. Python 3.13 or later, official `mcp` SDK v2, managed with `uv`.

The server never calls a model. The host (Claude Desktop, Cowork...) does all the generation; the
server stores, validates and schedules. Generation is a two-tool contract: the host asks
`study_start_generation` for a task, does it, and hands the result to `study_submit_generation`,
which keeps what passes the schema.

## Install

You need Windows or macOS, and [Claude Desktop](https://claude.com/download). The steps below use
Cowork, which is part of Claude Desktop and needs a
[paid Claude plan](https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork).
You do not need this repo, and you do not need Python: uv brings its own.

On Windows, Cowork also needs Windows' Virtual Machine Platform, and a Claude that was installed with
administrator rights ([Claude's requirements](https://support.claude.com/en/articles/12622703)).

1. **Open a terminal outside Claude.** On Windows: Start menu, Windows PowerShell. On a Mac: Terminal.
   Do every step there. Windows keeps what is made inside Claude private to it: uv's Python download
   fails there, and step 4 refuses.
2. **Install [uv](https://docs.astral.sh/uv/getting-started/installation/)**, then close the terminal
   and open a new one, so that it finds `uv`.

   Windows:

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   macOS:

   ```sh
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Install the study system:**

   ```sh
   uv tool install studysystem
   ```

   If uv warns that its folder is not on your PATH, run `uv tool update-shell` and open a new
   terminal.
4. **Set up this computer.** Create a folder for your notes first (an Obsidian vault's study folder
   works too). Start Claude once if you never did. Then run:

   ```sh
   study setup
   ```

   It asks for the full path of that folder, tells you how to quit Claude, connects Claude, and asks
   whether the dashboard starts every time you sign in.
5. **Check it.** Start Claude and open a new Cowork task. Newer versions of Claude have no "Cowork"
   choice at the message box: there, start a new chat. Write: *Call study_ping.* The answer is the
   current time.

Run `study setup` before you paste an entry into any host by hand. Setup makes the data folder; on
Windows, a server that Claude starts first makes one that only Claude sees.

If setup finds no Claude config, start Claude, quit it, and run `study setup` again.

### The slash commands

The step-by-step flows are slash commands in a plugin: `/study-plan`, `/study-day`, `/add-chapter`
and `/explain-chapter`. Each one names the tools to call and their order, so the hours land on the
plan's item.

In Cowork: Customize > Plugins > Add marketplace, enter `mohammadmassaf/STUDYSYSTEM`, then install
`studysystem` from it. In Claude Code:

```sh
claude plugin marketplace add mohammadmassaf/STUDYSYSTEM
claude plugin install studysystem@studysystem
```

### Other hosts

The server speaks MCP on stdio. At its end, `study setup` prints the entry to paste into the host's
MCP config (Claude Code, Gemini CLI). It holds the full path of `study`:

```json
{
  "mcpServers": {
    "studysystem": {
      "command": "/full/path/to/study",
      "args": ["serve"]
    }
  }
}
```

For Codex, whose config is not JSON, `study setup` prints a line to run instead:

```sh
codex mcp add studysystem -- "/full/path/to/study" serve
```

### What setup decides

- **The output folder.** Notes and summaries are written under it as markdown and PDF, in each
  course's `vault_folder`; a course with none gets `<semester>/<code> - <name>`. With no output
  folder, notes are still saved in the database, but every export reports it. Outside code, the
  files hold no image, HTML or live block: a picture becomes `[image: its text]`.
  `STUDYSYSTEM_VAULT_DIR` is used only while no folder is saved. To change the folder, run
  `study setup` again.
- **The start at sign-in.** On Windows and macOS (not yet tested on a Mac). Your computer's startup
  settings turn it off.
  Without it, `study start` starts the dashboard in the background.
- **The dashboard's lock.** The dashboard answers only a browser that the study system opened:
  ask your AI to open the dashboard, or open the link that `study start` prints (each link works
  once). A bookmark of http://127.0.0.1:8765 works in that browser after that.
- **PDFs** are printed with a local Chrome, Chromium or Edge. If none is found on the usual paths,
  set `STUDYSYSTEM_CHROME` to the browser's executable.

## Get the most out of it

### Keep your notes in Obsidian

When `study setup` asks for the folder, give a folder inside an [Obsidian](https://obsidian.md)
vault, for example `C:\Users\you\Documents\MyVault\Study`. Create that folder first: setup takes
only a folder that exists. Every note and summary then lands there, one folder per course.
Obsidian shows each file as soon as it is written. You can search your notes, link them to your
own, and keep each course in one place.

Already set up with another folder? Run `study setup` again and give the vault's folder. New notes
go there; notes already written stay where they are.

### Teach it your way

By default, `/explain-chapter` teaches in depth, one section at a time. Each section has examples,
a picture where it helps, and a question at its end. To change that, write how you want it after
the command:

```text
/explain-chapter MATH201 C:\Study\chapter3.pdf Keep each section short, give two worked examples for each idea, and skip the questions.
```

Your words come first for the teaching. The plan, the note and the logged minutes still work as
usual. For a style you want every time, keep your text in a file and paste it after the command.

### Write the notes your way

`/add-chapter` makes each chapter's note, aimed at your past exams. To change one note, write what
you want after the command:

```text
/add-chapter MATH201 C:\Study\chapter3.pdf Focus on the algorithms, and leave out the history part.
```

`/explain-chapter` takes the same words when it makes a note. If you leave out a part that a past
exam asked, the note keeps one line that names it.

For every chapter of a course, tell your AI: "From now on, in my MATH201 notes, ...". It saves
that as a rule. The rule counts only after you press Confirm on the dashboard's Plan page.

## Upgrade

1. Quit Claude. Closing its window is not enough: on Windows use the icon near the clock, then Quit;
   on a Mac press Cmd+Q.
2. In a terminal outside Claude, paste this line:

   ```sh
   study stop; uv tool upgrade studysystem; study migrate; study start
   ```

3. Start Claude. In Cowork, Customize > Plugins, choose "Check for updates" on the marketplace.

`study migrate` copies the database first, then updates it. After an upgrade that changes the
database, the tools and the dashboard refuse until you run it, and name this command.
[CHANGELOG.md](https://github.com/mohammadmassaf/STUDYSYSTEM/blob/main/CHANGELOG.md) says which
versions do.

## Try it without your own data

See a working dashboard on invented data. After the install, run `study demo` and open
http://127.0.0.1:8766. Without installing it, uv alone is enough:

```sh
uvx --from studysystem study demo
```

The data is shaped like a real semester: nine courses, past papers, topics, a ranked plan and a month
of logged hours, all dated relative to the day you run it. The command builds its own database in a
folder of its own (`studysystem-demo` beside the real data folder) and rebuilds it on every run. It
never opens, reads or changes your own database.

## Tools

All tools start with `study_`. A failure comes back as `{code, message, field_errors[], fix}`.

- **Setup:** `study_add_course`, `study_drop_course`, `study_set_course_input`,
  `study_add_assessment`, `study_set_assessment_input`, `study_set_capacity`,
  `study_accept_capacity_suggestion`
- **Evidence:** `study_add_past_exam`, `study_add_material`, `study_add_instructor_statement`
- **Generation:** `study_start_generation`, `study_submit_generation` (transcription, notes,
  tagging), `study_confirm_transcription`, `study_rescope_generation`, `study_export_notes`,
  `study_get_summary_task`, `study_save_summary`
- **Feedback:** `study_submit_feedback` (a rule it proposes counts only after you confirm it on the
  dashboard's Plan page)
- **Topics and profiles:** `study_get_topics`, `study_confirm_topic_proposal`,
  `study_add_syllabus_topics`, `study_merge_topics`, `study_split_topic`, `study_derive_profile`
- **Plan and study loop:** `study_get_plan`, `study_respond_to_offer`, `study_start_session`,
  `study_submit_attempt`, `study_log_hours` (the only way minutes are recorded), `study_get_gate`
- **Dashboard:** `study_dashboard`
- **Generator trials:** `study_set_trials` (off by default; see below)
- **Smoke test:** `study_ping`

### Generator trials (optional)

`study_set_trials` (or the switch on the dashboard's Plan page) turns on discrimination trials.
With them on, every walkthrough of a past paper hides one generated question among the paper's
questions. After each answer the host asks "real or generated?", the server records the guess,
and then it shows where the question came from. The guesses test how real the generated
questions look. They are off by default, because they add a question to every walkthrough
answer: turn them on only if you want to judge the generator.

## Where the data lives

- The database is `studysystem.db` in the platform data folder (on Windows
  `%LOCALAPPDATA%\studysystem`). The first start of the server or the dashboard builds it. Set
  `STUDYSYSTEM_DATA_DIR` to use another folder (`study setup` refuses while it is set). Keep it out
  of cloud-synced folders.
- `snapshots/` next to it holds restore points: one copy per day at server start, plus one
  before every `study migrate` (`-premigrate-`) and `study downgrade` (`-predowngrade-`).
  To restore one, stop every server and the dashboard, move `studysystem.db`,
  `studysystem.db-wal` and `studysystem.db-shm` (those that are there) to another folder, then
  copy the snapshot back as `studysystem.db`: an old `-wal` file changes or damages the copy. If the database goes missing while a copy is here, the server
  refuses to start instead of building an empty one;
  to start over with an empty one, run `study migrate`.
- `papers/` holds the server's own copy of every past paper and material, named by its hash.

## Commands

- `study setup` - set up this computer: the output folder, Claude, the start at sign-in.
- `study start`, `study stop` - start and stop the dashboard in the background. `study start` prints
  the link that opens it.
- `study dashboard` - serve the dashboard in this terminal.
- `study demo` - the dashboard on invented data.
- `study migrate` - snapshot, then bring the database up to date. Run it after every upgrade.
- `study serve` - start the MCP server on stdio. The host runs this, not you.
- `study downgrade <revision|base>` - undo migrations (development only; it drops tables and columns,
  so it snapshots first).

## Design decisions

- **The server checks the shape of generated items, not their truth.** My earlier project, Grounded
  Forge, struck every claim its source didn't support. Here the problem I had was practice material
  outside the syllabus, so tasks are limited to the course, chapter or topics you choose. Valid items
  are saved and invalid ones come back as errors. A wrong fact can still pass.
- **Input is checked before the database is locked.** Each write is one transaction, opened after
  the checks on the input, so a large submission doesn't hold the lock while it is being checked.
- **A lost task can be fetched again.** If the host closes in the middle of a transcription,
  starting it again returns the same open task instead of a second one.
- **Two measurements, kept apart.** The plan is judged each week by how much study time followed it
  and how much of the exam was covered. Target grades against real grades is a separate comparison,
  because better grades alone wouldn't prove the plan helped.
- **A simple ranking formula.** Topics are ranked by exam weight, weakness and how close the exam
  is, divided by the hours needed. I kept it simple until there is enough real data to tune it.

## Development

Work on the code from a clone:

- `uv sync` - install the dependencies. Every command then runs through uv: `uv run study demo`,
  `uv run study migrate`.
- Without `STUDYSYSTEM_DATA_DIR`, a clone uses the same data folder as the installed one. Set it to
  another folder to leave your own data alone.
- `uv run pytest` - the full suite. Without a Postgres it proves SQLite only; the Postgres
  cases skip themselves.
- `uv run ruff check` - lint.
- To run both engines locally, bring up the Postgres in `compose.yaml`. The commands are in
  that file's header comment. CI runs both engines on every pull request and on every push to
  `main`.
- `uv run python scripts/build_plugin.py` - build the plugin as a file, `dist/studysystem.plugin`, to
  try a change under `plugin/` before it is on `main`. Raise `version` in
  `plugin/.claude-plugin/plugin.json` only at a release.

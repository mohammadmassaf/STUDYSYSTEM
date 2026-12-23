# Changelog

A version that adds a migration (a change to the database's tables) begins with the line
**Run `study migrate`.** Until you run it, every tool and the dashboard refuse and name that
command. The README's "Upgrade" section has the whole upgrade as one line.

## 1.0.1

- The README has a new section, "Get the most out of it": keep your notes in an Obsidian vault, and
  tell `/explain-chapter` how to teach.
- `/explain-chapter` follows the way you ask it to teach over its own defaults. When you ask for
  nothing, it says that you can. In Cowork, choose "Check for updates" on the marketplace to get it.
- `study setup`'s folder question suggests a folder inside an Obsidian vault.
- `/add-chapter` and `/explain-chapter` write a chapter's note the way you ask: what to focus on,
  what to leave out. A part a past exam asked keeps one line. When you ask for nothing, they say
  that you can. "Check for updates" brings this too.
- On Windows, a dashboard that Claude opened no longer stops when Claude ends its study server.
  Before, it stopped with that server, and you had to open the dashboard again.
- In Codex, the tools now tell the AI how to receive a chapter's pictures. Before, Codex dropped
  them, and the note was made from the text alone.
- When another dashboard already runs on this computer, the message now says first what to do if that
  dashboard is yours.
- The README says that Cowork needs a paid Claude plan.

## 1.0.0

**Run `study migrate`** if you used the study system from a clone of the repo before. A new install
needs no migration: the first start builds the database.

The first release on PyPI.

- Install with `uv tool install studysystem`. `study setup` then asks for the output folder, connects
  Claude Desktop, and asks whether the dashboard starts at sign-in.
- The output folder is asked once and saved. A course with no declared folder gets one:
  `<semester>/<code> - <name>`.
- A server whose database is older than itself starts, and every tool except `study_dashboard`
  refuses until `study migrate` runs.
- `study stop` and `study start` stop and start the dashboard around an upgrade.
- The dashboard can start at sign-in on Windows and macOS (not yet tested on a Mac).
- The slash commands install from GitHub as a plugin.

# the work obliterator TWO

TWO is a local task board and project catalog with an optional, click-through Windows desktop panel. Manage tasks in the browser, open a linked Obsidian vault, or update the board from a local agent.

## Install on Windows

1. Install [Python 3](https://www.python.org/downloads/windows/) with **Add Python to PATH** enabled.
2. [Download the project ZIP](https://github.com/GalexY3/work-obliterator-two/archive/refs/heads/main.zip) and extract it to a permanent folder.
3. Double-click `Open TWO.cmd`. TWO starts with an empty board and opens in your browser. To add a desktop shortcut, run `Install TWO.ps1` from PowerShell. Use `-DesktopPanel` to also start the desktop panel at sign-in, or double-click `Open desktop panel.cmd` to start it for the current session.

TWO opens at `http://127.0.0.1:49369/`. The board also runs from `python tablero.py` on macOS and Linux. The Windows desktop panel uses Windows PowerShell 5.1 and WPF.

## Obsidian

Open or create your vault in Obsidian once. Then run:

```powershell
python two.py obsidian "My vault" --note "Home"
```

Reload TWO and select **Obsidian**. To return to TWO, add `[Open TWO](http://127.0.0.1:49369/)` to your home note. Tasks live in TWO and notes live in the vault.

## Use from a terminal or a local agent

```powershell
python two.py list
python two.py add "Review the outline" --kind work --status focus
python two.py edit TASK_ID --status done
python two.py scan "C:\Your projects"
python two.py copy-cover "C:\Your projects\My project\screenshot.png"
```

The commands emit JSON for task reads and edits. The scan lists project folders and local Git branches if Git is available. The cover command returns a local path you can paste in a task's image field or put in a project's `cover` field in `proyectos.json`. TWO can also display an HTTPS image URL in a task. The built-in fallback illustrations are generated in Python.

A local agent can call the CLI or read `GET /tasks` and send `PUT /tasks` with the returned `ETag` as `If-Match`. Set `Origin` to `http://127.0.0.1:49369`. Retry after a 409 by reading current tasks before applying changes again. TWO binds to loopback and assumes agents on the same PC are trusted. Keep it local.

## Your data

`tablero.json`, `proyectos.json`, `settings.json` and `covers/` are stored beside the app and ignored by Git. Back those up to retain your data when upgrading. Existing users can replace the app files in place. The panel reads the board directly about once per second and can be removed from Windows Startup without removing the app.

Visual references include [YouTube's dark-theme design notes](https://blog.youtube/inside-youtube/youtube-ambient-color-mode-visual-language-redesign/) and compact playlist cards. The interface and assets are built for TWO.

## Monsters

The **Monstruos** view shows every open card as one of ten illustrated levels, including projects, tasks, events and follow-ups. Set total active person-hours and the minimum resources required in the card editor. The higher band determines the level. Dates control placement in the level-by-deadline map and timeline separately, with undated work displayed below them. Items missing an estimate stay unranked. Edit the card to update its estimate or deadline.

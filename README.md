# J.A.R.V.I.S — Personal AI Assistant

A local, terminal-based personal assistant for Windows, built incrementally.
**Phase 1** (this release) gives JARVIS safe, rule-based control over basic
desktop automation: opening applications and websites, managing files in
approved folders, taking screenshots, and reporting system information.

No cloud AI is involved yet, and no arbitrary command execution is possible —
every action goes through a fixed registry of approved tools.

## Features (Phase 1)

- Open applications: Notepad, Calculator, Paint, Command Prompt, PowerShell, VS Code
- Open websites by name: Google, YouTube, GitHub, Gmail, ChatGPT, Claude
- Create folders (restricted to Desktop / Downloads / Documents / app data)
- Open folders and list their contents
- Open a specific file (must be inside an approved directory)
- Take timestamped screenshots
- Report system information: CPU, memory, disk, battery
- Graceful handling of unknown commands — never crashes
- Confirmation gate for destructive actions (architecture is in place now;
  no destructive actions are implemented yet in Phase 1)

## Architecture

```
User types a command
        │
core/command_parser.py   — deterministic rules turn text into an Intent
        │
core/router.py            — looks up the ONE approved tool for that Intent,
        │                    and requires explicit confirmation for anything
        │                    flagged dangerous in security/permissions.py
        ▼
   tools/*.py              — the actual action (open app, create folder, ...)
        │
core/assistant.py         — formats the result into a JARVIS response
```

The important design decision: **JARVIS never executes arbitrary text as a
command.** The parser can only produce a fixed set of `Intent` names
(`core/intent.py`), and the router can only call the specific tool function
registered for that intent (`core/router.py`). There is no code path that
runs AI-generated or user-generated text as a shell command.

### Project structure

```
JARVIS/
├── main.py                  Entry point — run this
├── config.py                All settings, paths, feature flags
├── requirements.txt
├── .env.example              Template for secrets/flags (copy to .env)
│
├── core/
│   ├── assistant.py          Main input/output loop
│   ├── command_parser.py     Text → Intent (rule-based)
│   ├── intent.py             Intent data shape + IntentName enum
│   └── router.py             Intent → approved tool, with confirmation gate
│
├── tools/                    One file per capability
│   ├── applications.py       App registry + launcher
│   ├── browser.py            Website opening
│   ├── files.py              Folder/file operations (safe-path enforced)
│   ├── system.py             CPU / memory / disk / battery
│   ├── screenshots.py        Screenshot capture
│   ├── keyboard.py           Allow-listed hotkeys (Phase 3 — not wired in yet)
│   └── mouse.py               Mouse control, disabled by default (Phase 3)
│
├── security/permissions.py   Dangerous-intent list + safe-path checker
├── utils/logger.py           Logging setup (console + rotating file)
│
├── ai/                       Phase 4 placeholders (LLM provider abstraction)
├── voice/                    Phase 5 placeholders (speech I/O)
├── memory/                   Phase 6 placeholder (persistent preferences)
│
├── data/screenshots/         Saved screenshots land here
├── logs/                     jarvis.log (rotating)
└── tests/                    pytest suite
```

## Requirements

- Windows 10/11 (Phase 1's app/file/screenshot actions are Windows-specific;
  the code still imports and runs on other platforms, it just reports that
  an action isn't available rather than crashing)
- Python 3.11+
- Git (optional, for version control)

## Installation

```bash
git clone <your-repo-url>
cd JARVIS

python -m venv venv
venv\Scripts\activate          # Windows
# or: source venv/bin/activate  # macOS/Linux, for development only

pip install -r requirements.txt

copy .env.example .env         # Windows
# or: cp .env.example .env      # macOS/Linux
```

`.env` holds configuration flags (see below). It's git-ignored, so it's safe
to put real values there later — Phase 1 doesn't require any API keys.

## Running

```bash
python main.py
```

Expected output:

```
========================================
J.A.R.V.I.S
Personal AI Assistant
========================================

JARVIS: Systems online.

You:
```

Type a command and press Enter. Type `help` at any time to see the full
command list, and `exit` to quit.

## Supported commands (Phase 1)

```
open notepad / calculator / paint / command prompt / powershell / vscode
open website <google|youtube|github|gmail|chatgpt|claude>
open google / open youtube            (shorthand for known sites)
create folder <name> [on desktop|downloads|documents]
open folder <desktop|downloads|documents>
list files in <desktop|downloads|documents>
open file <path>
take screenshot
system information
battery status
cpu usage
memory usage
disk usage
help
exit
```

### Example session

```
You: open notepad
JARVIS: Opening Notepad.

You: create folder Python Projects
JARVIS: Created folder 'Python Projects' in Desktop.

You: system information
JARVIS: CPU Usage: 21%
Memory Usage: 58%
Disk Usage: 71%

You: take screenshot
JARVIS: Screenshot saved as screenshot_2026_08_20_111500.png

You: fly to the moon
JARVIS: I don't know how to perform that action yet. Type 'help' to see what I can do.

You: exit
JARVIS: Shutting down. Goodbye.
```

## Configuration (`.env`)

| Variable | Default | Purpose |
|---|---|---|
| `ENABLE_MOUSE_AUTOMATION` | `false` | Mouse control stays off until you opt in — highest-risk capability |
| `ENABLE_KEYBOARD_AUTOMATION` | `true` | Gates the allow-listed hotkey tool (Phase 3, not wired into commands yet) |
| `LOG_LEVEL` | `INFO` | Logging verbosity |
| `AI_PROVIDER`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` | empty | Reserved for Phase 4 — unused right now |
| `VOICE_ENABLED` | `false` | Reserved for Phase 5 — unused right now |

## Security design

1. **No arbitrary execution.** The parser only ever produces one of a fixed
   set of `IntentName` values. The router only ever calls the one tool
   function registered for that intent. There is no fallback that runs raw
   text as a command.
2. **Safe-path enforcement.** Every file/folder operation resolves its
   target and checks it against `SAFE_DIRECTORIES` in `config.py`
   (`security/permissions.is_path_safe`). Operations outside Desktop,
   Downloads, Documents, or the app's own `data/` folder are rejected before
   touching disk.
3. **Confirmation for dangerous actions.** `security/permissions.py` defines
   a `DANGEROUS_INTENTS` set (delete file/folder, shutdown, restart, kill
   process, install software, change system/firewall/registry settings).
   The router requires an explicit `yes` before any such action would run.
   None of these are implemented as tools yet in Phase 1 — the gate exists
   so future phases can't accidentally skip it.
4. **Mouse automation opt-in.** Disabled by default since it can interact
   with anything visible on screen.
5. **Keyboard automation is allow-listed.** Only a fixed set of safe
   combinations (`copy`, `paste`, `select all`, `press enter/escape/tab`) —
   never arbitrary key sequences.
6. **Secrets never hardcoded.** All keys/tokens come from `.env` (git-ignored).
   The logger is documented to never receive secret values.

## Testing

```bash
pip install -r requirements.txt   # includes pytest
python -m pytest tests/ -v
```

Expected: all tests pass. Tests cover command parsing, folder creation
(including the safe-path rejection case), application/website lookup,
system information, the dangerous-intent list, and router dispatch —
without opening any real applications or touching the real filesystem
(file tests use `pytest`'s `tmp_path` fixture).

## Troubleshooting

- **"I couldn't find X on this system."** — The app isn't on PATH. Check
  `tools/applications.py`'s `APPLICATION_REGISTRY` and add the correct path
  or command for your installation.
- **Screenshot fails / "Screenshot capability isn't available"** — Usually
  means `pyautogui` isn't installed, or (on Linux) there's no display
  available. Reinstall with `pip install -r requirements.txt` and make sure
  you're running on a machine with an active desktop session.
- **Folder creation says "outside my allowed directories"** — By design.
  Only Desktop, Downloads, Documents, and the app's own `data/` folder are
  writable. Edit `SAFE_DIRECTORIES` in `config.py` to add more.
- **Logs** — Check `logs/jarvis.log` for the full technical detail behind
  any "I couldn't..." message shown in the console.

## Roadmap

- **Phase 2** — Richer command understanding (still rule-based)
- **Phase 3** — Wire up keyboard/mouse tools to real commands
- **Phase 4** — LLM-backed intent parsing (`ai/llm.py`), still routed
  through the same validated tool registry — the LLM never executes
  anything directly
- **Phase 5** — Voice input/output (`voice/`)
- **Phase 6** — Persistent, non-sensitive memory (`memory/`)
- **Phase 7** — Full browser automation
- **Phase 8** — Screenshot/vision understanding
- **Phase 9** — Desktop GUI

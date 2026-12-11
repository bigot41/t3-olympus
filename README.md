# T3 Olympus

Agent profiles, each with its own Greek god, for the [T3 Code](https://t3.codes) desktop app.

Each profile is a T3 project with its own instructions, and opening a chat in it switches T3 to that profile's god: the statue at the top of the sidebar, the collage at its foot, the big figure over a new chat and the whole colour palette. Add a few extras on top: hand a chat off to your phone or the cloud, and hover a profile to see what it works on.

| Dev, under Hephaestus | Strategy, under Athena |
|---|---|
| ![Dev profile with Hephaestus](docs/dev-hephaestus.png) | ![Strategy profile with Athena](docs/strategy-athena.png) |

## What you get

- **30 god themes.** Olympus, Hera, Poseidon, Demeter, Athena, Apollo, Artemis, Ares, Aphrodite, Hephaestus, Hestia, Dionysus, Caduceus (Hermes), Hades, Nyx, Helios, Selene and Medusa, in dithered classical marble, plus twelve gods drawn from Baroque and neoclassical sculpture: Prometheus, Persephone, Psyche, Nike, Kronos, Oceanus, Heracles, Laocoön, the Dioscuri, Boreas, Mnemosyne and Daedalus. Most keep one look whatever T3's appearance is set to. Psyche, Nike, Kronos, Oceanus, Heracles, the Dioscuri, Boreas and Mnemosyne have a light and a dark version, palette and art, and switch with T3's Light, Dark or System setting. The window's minimize, maximize and close buttons follow the look you see.
- **One god per profile.** Open a chat in Dev and T3 turns to Hephaestus; open one in Strategy and it turns to Athena. Pick a different god with **Ctrl+Alt+A** while you're in a profile and it becomes that profile's god from then on.
- **Continue elsewhere.** Keeps the same Claude conversation running in the background with Remote Control, so you can pick it up in Claude desktop, claude.ai or the Claude phone app.
- **Send to cloud.** Claude writes a handoff note from the chat, then starts a Claude Code cloud session with it.
- **Profile cards.** Rest the mouse on a profile in the sidebar for 1.75 seconds and a card shows its local description, folders and latest chats. Hovering never makes model requests; brief mouseovers don't even request a card from the helper.
- **Dictation.** A microphone button that types what you say, using Claude Code's own speech-to-text.
- **Compact button.** A button in the message box compacts the conversation whenever you want; automatic compaction still runs as usual.
- **Split view.** Drag a chat onto the chat area to open it side by side.
- **Temporary chats.** A chat that isn't saved and is deleted when you leave it.
- **Context and connectors.** The Ctrl+Shift+B tray shows how full the chat's context is and which connectors Claude has.
- **Task list and next-step box.** As in Claude desktop: a live list of steps while Claude works, then a recap with answer buttons when the turn ends.
- **New profile button.** A **+** in the sidebar makes a profile, its god and its tools in one go.
- **Desktop pets.** Each profile's god sits on your desktop as a small medallion that shows when that profile is working, done or waiting on you, even with T3 minimised. Click one to jump to its chat.
- **Antigravity usage.** The Usage page names Gemini as Antigravity and shows a placeholder bar when Google reports no quota.
- **Chat sorting.** Chats T3 imports from Claude Code land in one project per folder. T3 Olympus files them into your profiles by rules you set.
- **Survives T3 updates.** Open T3 from the **T3 Olympus** shortcut and it puts everything back if an update removed it.

![The Hand off section in the Ctrl+Shift+B tray](docs/handoff-tray.png)

## Requirements

- Windows 10 or 11
- [T3 Code](https://t3.codes) desktop app 0.1.13, installed for your user (the default). The server patches check T3's code before changing it, so after a T3 update the launcher stops with an "Unsupported T3 version" note in `launch-error.txt` until they're updated.
- Python 3.10 or newer, with `pythonw` (the python.org installer includes it), plus Pillow and ezdxf: `python -m pip install pillow ezdxf`
- For the hand-off buttons and optional AI card summaries: [Claude Code](https://code.claude.com) signed in (`claude` on your PATH); the hand-off buttons also need Windows Terminal (`wt`)

## Install

```bash
git clone https://github.com/bigot41/t3-olympus.git
```

```bash
python t3-olympus/install.py
```

The installer copies the 30 themes into T3, creates `config.json` and `gods.json` from the examples, and adds a **T3 Olympus** shortcut to the Start Menu and Desktop. It also puts the helper in your Startup folder, so the buttons and cards work even when T3 opens some other way, such as after an in-app update. A helper started from older T3 Olympus code is replaced by the current one the next time the shortcut runs. Close T3, then open it from that shortcut. From now on, always open T3 that way.

## Set up your profiles

A profile is a folder inside `profiles_dir` (default `~/Projects/_profiles`) that is also a T3 project.

The quick way: the **+** next to **Add project** at the top of T3's sidebar. Give the profile a name, a god and a line on what it works on, and tick **Let other chats hand work to it** if you want that. It makes the folder with a `CLAUDE.md` built from that line, adds it to T3, sets its god and turns on the task list and next-step box (about 15 seconds, mostly registering the tools with Claude Code). **Start a chat in it** opens it under its god straight away. A new profile only shows in the sidebar once it has a chat, since the sidebar lists chats.

The same from a terminal:

```bash
python new_profile.py gamedev hephaestus --agent
```

`--agent` writes `~/.claude/agents/gamedev.md`, so other chats can hand work to it. Rewrite the `CLAUDE.md` for the role whenever you like.

By hand:

1. Make the folder, for example `~/Projects/_profiles/gamedev`. Copy `profile-template/CLAUDE.md` into it and rewrite it for the role: that file is the agent's instructions.
2. In T3, add the folder as a project (the folder icon next to **Projects** in the sidebar). It shows up as **Gamedev**.
3. Open a chat in it, press **Ctrl+Alt+A** and pick its god.

Name one profile `general` (or change `default_profile` in `config.json`): chats that match no rule go there.

## Configure

### Background model usage

Profile cards read a short work statement from the introduction of each profile's
`CLAUDE.md`, falling back to the profile name if none is recognized. They don't display
the instruction file or its workflow sections. Descriptions, folders, counts and recent
titles update locally on each sustained hover. Missing caches, content changes, failures
and elapsed time never trigger model requests. Existing AI summaries stay cached;
the fresh local description takes precedence on the card.

AI summaries are optional. A sustained hover only rebuilds the local card. Press
**Refresh AI summary** on that card, or run `python cards_build.py <Profile> --refresh`,
to request one Haiku summary for that profile. Plain `python cards_build.py` never does.
Each AI prompt includes at most 20 unique, length-limited titles. Requests use Haiku at low
effort with CLI settings requesting thinking disabled, a minimal system prompt, no tools, and safe mode
to exclude personal instructions, skills, plugins, memory, and hooks. They request a $0.01
CLI budget limit, which is not a subscription-percentage limit or an exact spending guarantee.
Token counts and API-equivalent costs, without prompts, are recorded in
`local/background-usage.jsonl`. A failed refresh keeps the previous summary and is not retried
until you press the button again.

New chat names use Claude's small title command: the message only, no coding instructions,
memory, tools, or skills. If that command fails, the name is the first words of the message.
That change loads the next time T3 is quit and opened again.

### Profile rules

`config.json` (created from `config.example.json`, never committed):

| Key | What it does |
|---|---|
| `projects_dir` | Where your project folders live. |
| `profiles_dir` | Where your profile folders live. |
| `default_profile` | Where chats go when no rule matches. |
| `remove_empty_projects` | `true` to remove T3 projects outside `profiles_dir` once sorting leaves them with no chats. Off by default. |
| `buttons_show_in` | `"all"`, or a list of profile names such as `["Dev", "Marketing"]`, for the hand-off buttons. |
| `folders` | Folder name, or the start of one, under `projects_dir` → profile. The first match wins, so list sub-folders first. |
| `topics` | Exact chat title → profile, for chats started in `projects_dir` itself. |
| `archive` | Parts of a path that mark test runs. Those chats are archived into the default profile. |

`gods.json` maps each profile to its god. Ctrl+Alt+A updates it for you, but you can edit it by hand too. The names are the theme names in lowercase; Ares is `mars`.

Every time the shortcut opens T3, it sorts newly imported chats into your profiles (and, with `remove_empty_projects` on, removes the folder projects left empty). It backs up T3's data to `~/.t3/userdata-backup-<time>` before moving anything. To see what it would do first, close T3 and run:

```bash
python organize.py --dry-run
```

## The hand-off buttons

Open a chat and press **Ctrl+Shift+B**. The tray in the top right has a **Hand off** section:

- **Continue elsewhere** runs `claude --bg --resume <session> --remote-control`. It's the same conversation with the same history, now running in the background, and a pop-up gives you its claude.ai link. Carry on there rather than in the T3 chat, or the two copies drift apart. Pressing it again reuses the same background session. Stop it with `claude stop <id>`.
- **Send to cloud** opens a terminal. Claude writes a handoff note from a copy of the chat (saved in `handoffs/`), then runs `claude --cloud` with it. A cloud session can't see your computer, so anything it needs has to be in the note or on GitHub. The first time, Claude Code may show its one-time setup screen in that terminal: finish it and the cloud session starts.

## Dictation

The microphone button in the message box works like Claude Code's `/voice`: click it and speak, the words appear above the box as you talk, and click again (or press Esc) to put the text in the message box. Nothing is sent until you press send.

It uses Claude Code's own speech-to-text service, signed in with your Claude Code login (`~/.claude/.credentials.json`). The helper makes the connection, so the login never reaches T3's page. That service is undocumented and meant for Claude Code itself, so a Claude Code update can change or close it. If that happens, dictation shows the error and everything else keeps working. If your Claude Code sign-in has expired, send any message in a Claude chat to renew it.

## Split view

Drag a chat from the sidebar onto the chat area and it opens beside the current one, as in Claude desktop. Two chats side by side is the most: with a split open, drag a chat onto either side and it replaces the chat there (the side under the pointer is outlined). **New thread** (or Ctrl+N with the left chat focused) starts a new chat on the left and keeps the right one. Dropping a chat on a message box adds it there as a chip instead; Backspace or Delete removes it. Each side is a full chat with its own message box. Drag the dotted divider to resize it, and × closes it. It comes back if T3 reloads.

The second pane is T3 itself in a frame, so it uses some extra memory while it's open.

## Temporary chats

The dashed-chat button next to **New thread** starts a temporary chat, like ChatGPT's. It works like any chat (models, files, tools), with a **Temporary chat** label and a dashed message box so you always know. It never shows in the sidebar or the project chooser, and it stays active while you check Usage or Settings. Use **Leave temporary chat** to delete it and return to a normal chat.

How it works and what it can't promise:

- It's a normal chat in a hidden **Temporary** project (`~/.t3/olympus-temporary`). That folder turns Claude's automatic memory off, so nothing is read from or written to memory. Your own `~/.claude/CLAUDE.md` and permission settings still apply, as for every chat.
- When you click **Leave temporary chat**, T3's own delete command removes it, and the helper deletes Claude Code's transcript, file snapshots and session files, T3's log for that chat, and files you uploaded.
- T3's delete only marks a chat deleted, so the next time the shortcut opens T3 (with T3 closed) the launcher removes every remaining row for deleted temporary chats from T3's database and compacts it. Chats left open when T3 closed or crashed are deleted the next time T3 opens.
- While the chat is open it is on disk like any chat. T3's general trace logs may hold fragments. Anthropic receives the messages to answer them and keeps them under your account's data settings.

## Codex reasoning controls

For ChatGPT-connected Codex, **GPT-6.1 Sol** keeps its Reasoning selector even when it appears in ChatGPT's model list before the local Codex catalog. A version-checked server overlay supplies its documented **Low, Medium (default), High, Extra High, Max** choices only when native reasoning metadata is missing. Native controls take precedence when discovery catches up; no other models or service tiers are changed. Restart T3 through the Olympus shortcut to load the overlay; reloading the UI is not enough.

## Background delegated agents

While the main agent is waiting on T3-managed delegated agents, a small **↗ Continue in background** button appears above the message box. Click once to release those waits without stopping, restarting or unlinking the children. The main agent receives a request to finish its current reply so you can keep talking; child results still arrive in the same parent thread.

This targets T3's `delegate_task` **wait mode**, not provider-native subagents or an arbitrary `t3_thread_wait` call. It does not interrupt the parent or guarantee that a model immediately obeys the hand-back instruction. No button is needed for a delegation already launched asynchronously. Use **Stop** only if you intend to stop work.

The feature includes a version-checked server overlay. Restart the Olympus helper and T3 after installing it; a UI reload alone does not replace the running server.

## Desktop pets

Each profile can have a pet: its god on a round medallion, above other windows. Pets spawn in the bottom-right of **the monitor T3 is on**, clear of the taskbar, and follow when T3 moves to another monitor. Saved positions on a different or disconnected monitor are ignored. The pets read T3's own records, so they keep up while T3 is minimised or behind other windows.

Open **Choose pets and sizes…** in the Ctrl+Shift+B tray, right-click any pet, or press **Ctrl+Alt+Shift+P**. Tick just the profiles you want, set a default size from **50–150%**, and optionally override individual pets' sizes. Press **Save** to apply; your choices survive restarts. The chooser remains available even with every pet hidden. New profiles stay hidden after you've saved an explicit selection. Size is relative to your monitor's display scaling, so medallions remain crisp on high-DPI screens.

| The pet shows | Meaning |
|---|---|
| Nothing | No chat in the profile is running |
| Floats, with an amber "..." | A chat is working |
| Hops and chimes, with a sun | A reply is ready that you haven't seen yet |
| A pulsing red "!" | Claude is waiting for you, such as for an approval |

Click a pet to bring T3 forward on that chat, or on a new chat in the profile if it has none. Drag one to move it; it remembers where. Point at it for the profile's name, or right-click for **New chat** and **Hide pets**. They close with T3, and reopen whenever T3 is open again. To turn them off for good, choose **Hide pets** or press **Ctrl+Alt+P** in T3: they stay off, even after T3 restarts, until you press **Ctrl+Alt+P** again. They are drawn at your screen's scaling (100%, 125%, 150% and so on) and redraw if it changes.

## Context and connectors

The Ctrl+Shift+B tray also has a **Context** and **Connectors** section, like Claude desktop's side panel. It shows how full the open chat's context window is, and the connectors (MCP servers) Claude has in that chat's folder, with a green or red dot for whether each one is connected. It refreshes every 20 seconds while the tray is open.

## Task list and next-step box

Like Claude desktop, in a profile's chats:

- **While Claude works**, a list of its steps sits just above the message box and ticks them off as it goes (a spinner on the step in progress).
- **When the turn ends** and the next move is yours, the list gives way to a box: one question, a short recap, and one or two answer buttons. A button sends its reply for you; **Ctrl+click** only puts it in the message box; **Ctrl+Enter** in an empty message box presses the first button; × hides the box. When nothing is waiting on you, nothing is drawn.
- Both appear the moment Claude makes the call: T3 Olympus listens to T3's own connection, so nothing is polled. After a reload, the helper reads the chat's history once to bring back the list or box.

It comes from a small tool server, `olympus` (`wrapup_mcp.py`), with two tools, `update_plan` and `wrap_up`, and instructions that tell Claude when to use them. The installer and the New profile button turn it on for each profile. To turn it on for any other folder:

```bash
python wrapup_mcp.py --register "C:/path/to/folder"
```

## Getting around T3

| Keys | What it does |
|---|---|
| Ctrl+K | Command palette: every action by name, including Settings |
| Ctrl+B | Show or hide the sidebar |
| Ctrl+N | New chat in the current profile |
| Ctrl+Shift+[ and ] | Previous and next chat |
| Ctrl+Shift+B | Chat details tray, with the hand-off buttons |
| Ctrl+Alt+B | Right panel: summary, plan, agents, files, diff, terminal, browser |
| Ctrl+Shift+M / Ctrl+Shift+E | Model / effort |
| Ctrl+U | Usage and plan limits |
| Ctrl+Alt+A | Pick a god for the current profile |
| Ctrl+Alt+P | Turn the desktop pets off or on |
| Ctrl+Alt+Shift+P | Choose visible pets and their sizes |

On a picture or a DXF in the files pane, **Mark up** opens it in the browser pane. The pen there is the same one a PDF already uses, and the file is left as it is.

## How it works

T3 serves its interface from `resources/server.asar`. `patch.py` marks the interface's `index.html` as "unpacked" in that archive and writes a copy with one extra line into `server.asar.unpacked`, next to `olympus.css` (the art and layout) and `olympus.js` (the god switcher, buttons and cards). Nothing else in T3 changes, and the original archive is kept as `server.asar.olympus-orig`.

`index.html` also gets a small inline script, `olympus-hook.js`, that runs before T3's own code. It watches T3's connection to its server and passes each chat's events (Claude's tool calls, whether a turn is running) to the task list and next-step box. While T3 is open, `patch.refresh()` (run by the shortcut) rewrites these files, so changes reach T3 with **Ctrl+R**; changing `server.asar` itself waits until T3 is closed.

`helper.py` is a small local server on `127.0.0.1:47833` that only answers T3's own window. It looks up a chat's Claude Code session in T3's database and runs the `claude` CLI on it, saves god picks, makes profiles and builds the profile cards.

| File | Purpose |
|---|---|
| `install.py` | One-time setup: themes, config files, shortcuts, Startup entry; `--uninstall` |
| `launch.pyw` | What the shortcut runs: re-patch if needed, sort chats, start the helper, open T3 |
| `patch.py` | Adds T3 Olympus to T3, or `--restore` takes it out |
| `olympus.js`, `cards.js`, `panel.js`, `temporary.js`, `split.js`, `voice.js`, `compact.js`, `usage.js`, `pets.js`, `background.js` | The code that runs inside T3 |
| `olympus-hook.js`, `turnlogic.js`, `turnbox.js` | Task list and next-step box: T3's events, the rules, the drawing |
| `pets.pyw` | The desktop pets: reads T3's database, draws the medallions, opens chats |
| `voice.py` | Dictation: streams your microphone to Claude Code's speech-to-text service |
| `temporary.py` | Temporary chats: the hidden project, file cleanup and database scrub |
| `tests/` | `python -m unittest discover -s tests -p "test_*.py"` (from `tests/`) and `node --test tests/*.test.js` |
| `helper.py` | Local helper for the buttons, god picks and cards |
| `send_to_cloud.py` | Handoff note, then `claude --cloud` |
| `wrapup_mcp.py` | The `olympus` tool server: `update_plan` and `wrap_up` |
| `cards_build.py` | Writes the profile cards (`python cards_build.py` rebuilds them all) |
| `new_profile.py` | Makes a profile: folder, T3 project, god, tools (also behind the **+** button) |
| `organize.py` | Sorts chats into profiles |
| `themes/`, `art/` | The 30 palettes and their god images; `<god>-<slot>-light.png` is the light-mode art of a god with two looks |

## Uninstall

Close T3, then:

```bash
python install.py --uninstall
```

```bash
python patch.py --restore
```

The first removes the shortcuts, the Startup entry and the themes; the second takes T3 Olympus out of T3.

## Credits

The god art and palettes come from [Pantheon](docs/PANTHEON-LICENSE.txt) by Adolanium, a theme pack for Hermes Desktop, under the MIT license. The twelve newer gods were made for T3 Olympus from public-domain and CC0 photographs and prints; [their sources are listed here](docs/NEW-GODS-CREDITS.md). T3 Olympus isn't affiliated with T3 Code, Anthropic or Nous Research.

## License

MIT. See [LICENSE](LICENSE).

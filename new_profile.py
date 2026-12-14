"""Make a profile with canonical AGENTS.md, a Claude import, its T3 project and optional tools.

    python new_profile.py <name> [god] [--agent]

  god      a theme name such as athena or hephaestus (Ares is mars); pick later with Ctrl+Alt+A if left out
  --agent  also write ~/.claude/agents/<name>.md so other chats can hand work to this profile

The New profile button in T3's sidebar runs the same code through the helper (make_profile).
"""
import json, pathlib, re, sys
import temporary, wrapup_mcp
from organize import PROFILES

HERE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path.home()
GODS = HERE / "gods.json"
register = wrapup_mcp.register
CLAUDE_IMPORT = "@AGENTS.md\n"


def gods_available():
    return sorted(p.stem[len("pantheon-"):] for p in (HERE / "themes").glob("pantheon-*.json"))


def t3_add(title, folder):
    """Add the folder to T3 as a project; True when T3 has it (just added, or already there)."""
    r = temporary.t3("project", "add", "--title", title, folder.as_posix())
    return r.returncode == 0 and "Error" not in r.stdout + r.stderr or "ProjectAlreadyExists" in r.stdout + r.stderr


def write_instructions(folder, text=None):
    """Keep one canonical instruction file without discarding conflicting legacy instructions."""
    agents = folder / "AGENTS.md"
    claude = folder / "CLAUDE.md"
    legacy = claude.read_text(encoding="utf-8") if claude.exists() else None
    current = agents.read_text(encoding="utf-8") if agents.exists() else None
    if current is not None and legacy is not None and legacy.strip() != CLAUDE_IMPORT.strip() and legacy != current:
        raise ValueError(f"{folder} has conflicting AGENTS.md and CLAUDE.md; merge them before continuing.")
    if current is None and legacy is not None and legacy.strip() == CLAUDE_IMPORT.strip():
        raise ValueError(f"{folder}/CLAUDE.md imports a missing AGENTS.md; restore it before continuing.")
    content = text if text is not None else current if current is not None else legacy
    if content is None:
        raise ValueError("Profile instructions are required.")
    folder.mkdir(parents=True, exist_ok=True)
    agents.write_text(content, encoding="utf-8")
    claude.write_text(CLAUDE_IMPORT, encoding="utf-8")


def make_profile(name, god=None, about="", agent=False):
    """Make the profile and return {title, folder, added, messages}. ValueError for a bad name or god."""
    name, god, about = (name or "").strip().lower(), (god or "").strip().lower() or None, (about or "").strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise ValueError("A profile name is letters, numbers and dashes, like gamedev or my-site.")
    if god and god not in gods_available():
        raise ValueError(f"No god theme called {god}. Pick one of: {', '.join(gods_available())}")
    title = name.capitalize()  # how T3 names it in the sidebar, and the key in gods.json
    folder = pathlib.Path(PROFILES) / name
    messages = []

    if not about and ((folder / "AGENTS.md").exists() or (folder / "CLAUDE.md").exists()):
        write_instructions(folder)
        messages.append(f"Kept {folder}/AGENTS.md instructions, with a Claude compatibility import.")
    else:
        write_instructions(folder,
            f"# {title} profile\n\nYou are the {title.lower()} agent."
            + (f" You work on: {about}" + ("" if about.endswith(".") else ".") if about else "")
            + "\n\n## How you work\n\n- Select one project root; read its AGENTS.md, or CLAUDE.md if absent, before working there.\n"
              "- Run tools in the selected project; do not preload unrelated folders.\n"
              "- A shell directory change does not change the T3 thread's workspace.\n"
              "- Ask before deleting files or pushing to GitHub.\n"
              "- Keep answers short; show code, not descriptions of code.\n")
        messages.append(f"Made {folder}/AGENTS.md with a Claude compatibility import.")

    added = t3_add(title, folder)
    messages.append(f"Added {title} to T3." if added else "T3 didn't add the project; add the folder in T3 by hand.")
    try:
        register(folder)
    except OSError:
        messages.append("Optional Claude tools were not registered; the profile instructions work independently.")

    if god:
        gods = json.loads(GODS.read_text(encoding="utf-8")) if GODS.exists() else {}
        gods[title] = god
        GODS.write_text(json.dumps(gods, indent=2) + "\n", encoding="utf-8")
        messages.append(f"{title} is under {god[0].upper() + god[1:]}.")

    if agent:
        path = HOME / ".claude" / "agents" / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\nname: {name}\ndescription: The {title} profile. Hand it work that belongs to "
                        f"{title}.\n---\n\nRead {folder.as_posix()}/AGENTS.md and follow it.\n", encoding="utf-8")
        messages.append("Other chats can hand work to it.")
    return {"title": title, "folder": str(folder), "added": added, "messages": messages}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    try:
        result = make_profile(args[0], args[1] if len(args) > 1 else None, agent="--agent" in sys.argv)
    except ValueError as e:
        sys.exit(str(e))
    print("\n".join(result["messages"]))

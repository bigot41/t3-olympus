"""Read-only context inventory: python context_audit.py [--json].

Reports instruction metadata, skill drift and MCP names, never credentials,
transcript contents, memory contents or configuration values.
"""
import argparse, hashlib, json, pathlib, tomllib
from organize import PROFILES

HOME = pathlib.Path.home()
SKILL_ROOTS = (".agents/skills", ".codex/skills", ".claude/skills")


def read_config(path, errors):
    if not path.is_file():
        return {}
    try:
        text = path.read_text(encoding="utf-8-sig")
        value = tomllib.loads(text) if path.suffix == ".toml" else json.loads(text)
        if not isinstance(value, dict):
            raise ValueError("Expected an object")
        return value
    except (OSError, UnicodeError, ValueError) as error:
        errors.append({"path": str(path), "error": type(error).__name__})
        return {}


def skill_inventory(root, errors):
    found = []
    for relative in SKILL_ROOTS:
        for path in sorted((root / relative).glob("*/SKILL.md")):
            try:
                content = path.read_bytes()
            except OSError as error:
                errors.append({"path": str(path), "error": type(error).__name__})
                continue
            found.append({"name": path.parent.name, "source": relative,
                          "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()})
    return found


def workspace_inventory(title, root, errors):
    instructions = {}
    for name in ("AGENTS.md", "CLAUDE.md"):
        path = root / name
        if path.is_file():
            instructions[name] = path.stat().st_size
    claude = root / "CLAUDE.md"
    bridge = False
    if claude.is_file():
        try:
            bridge = claude.read_text(encoding="utf-8-sig").strip() == "@AGENTS.md"
        except (OSError, UnicodeError) as error:
            errors.append({"path": str(claude), "error": type(error).__name__})
    servers = {}
    for name, key in ((".mcp.json", "mcpServers"), (".codex/config.toml", "mcp_servers")):
        value = read_config(root / name, errors).get(key, {})
        if isinstance(value, dict) and value:
            servers[name] = sorted(value)
    return {"title": title, "root": str(root), "exists": root.is_dir(),
            "instructions_bytes": instructions, "claude_imports_agents": bridge,
            "skills": skill_inventory(root, errors), "mcp_servers": servers,
            "memory_entrypoints": [name for name in ("MEMORY.md", "memory/INDEX.md", ".context/INDEX.md")
                                   if (root / name).is_file()]}


def audit(home=HOME, profiles=None):
    profiles = pathlib.Path(profiles if profiles is not None else PROFILES)
    errors = []
    global_skills = skill_inventory(home, errors)
    duplicates = []
    for name in sorted({skill["name"] for skill in global_skills}):
        copies = [skill for skill in global_skills if skill["name"] == name]
        if len(copies) > 1:
            duplicates.append({"name": name, "sources": [skill["source"] for skill in copies],
                               "content_differs": len({skill["sha256"] for skill in copies}) > 1})
    codex = read_config(home / ".codex/config.toml", errors)
    claude = read_config(home / ".claude.json", errors)
    settings = read_config(home / ".claude/settings.json", errors)
    manifest = profiles / "workspaces.json"
    if not manifest.is_file():
        errors.append({"path": str(manifest), "error": "MissingManifest"})
    groups = read_config(manifest, errors)
    projects = []
    for profile, entries in groups.items():
        if not isinstance(entries, list):
            errors.append({"path": str(manifest), "error": "InvalidWorkspaceGroup"})
            continue
        for entry in entries:
            if not isinstance(entry, dict) or not all(isinstance(entry.get(key), str) and entry[key].strip()
                                                     for key in ("title", "root")):
                errors.append({"path": str(manifest), "error": "InvalidWorkspaceEntry"})
                continue
            root = pathlib.Path(entry["root"])
            if not root.is_absolute():
                errors.append({"path": str(manifest), "error": "RelativeWorkspaceRoot"})
                continue
            item = workspace_inventory(entry["title"], root, errors)
            item["profile"] = profile
            projects.append(item)
    profile_rows = [workspace_inventory(folder.name, folder, errors)
                    for folder in sorted(profiles.iterdir() if profiles.is_dir() else [])
                    if folder.is_dir() and not folder.name.startswith(".")]
    shadow_servers = {}
    for path in sorted((home / ".t3/userdata/providers/codex").glob("*/shadow/config.toml")):
        config = read_config(path, errors)
        shadow_servers[path.parent.parent.name] = sorted(config.get("mcp_servers", {}))
    return {"scope": "Filesystem metadata, not effective runtime permissions or token usage; "
                     "skill counts exclude nested system/plugin catalogs",
            "global_skills": global_skills, "duplicate_global_skills": duplicates,
            "global_mcp_servers": {"codex": sorted(codex.get("mcp_servers", {})),
                                   "claude": sorted(claude.get("mcpServers", {}))},
            "t3_codex_mcp_servers": shadow_servers,
            "enabled_claude_plugins": sorted(name for name, enabled in settings.get("enabledPlugins", {}).items()
                                             if enabled is True),
            "profiles": profile_rows, "projects": projects, "errors": errors}


def summary(report):
    lines = ["Context inventory (read-only)", report["scope"],
             f"Profiles: {len(report['profiles'])}; project entries: {len(report['projects'])}",
             f"Global skill entries: {len(report['global_skills'])}; duplicated names: {len(report['duplicate_global_skills'])}"]
    for provider, names in report["global_mcp_servers"].items():
        lines.append(f"Global {provider} MCP: {', '.join(names) or '(none)'}")
    for instance, names in report["t3_codex_mcp_servers"].items():
        lines.append(f"T3 Codex {instance} MCP: {', '.join(names) or '(none)'}")
    for item in report["duplicate_global_skills"]:
        lines.append(f"Duplicate skill: {item['name']} ({'CONTENT DRIFT' if item['content_differs'] else 'identical'})")
    for item in report["projects"]:
        instructions = item["instructions_bytes"]
        status = "AGENTS.md" if "AGENTS.md" in instructions else "legacy CLAUDE.md" if instructions else "no root instruction file"
        lines.append(f"{item['title']}: {status}; local skills: {len(item['skills'])}; "
                     f"memory indexes: {len(item['memory_entrypoints'])}" + ("; ROOT MISSING" if not item["exists"] else ""))
    for error in report["errors"]:
        lines.append(f"Check: {error['path']} ({error['error']})")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print metadata as JSON; no secrets or config values")
    parser.add_argument("--profiles", type=pathlib.Path, default=pathlib.Path(PROFILES))
    args = parser.parse_args()
    result = audit(profiles=args.profiles)
    print(json.dumps(result, indent=2) if args.json else summary(result))

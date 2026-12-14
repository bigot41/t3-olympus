"""Load explicit department/project entries without scanning their contents or calling a model."""
import json, pathlib
from organize import PROFILES

MANIFEST = pathlib.Path(PROFILES) / "workspaces.json"


def groups(available_only=False):
    if not MANIFEST.exists():
        return {}
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("workspaces.json must map profile titles to project lists.")
    titles, roots = set(), set()
    available = {}
    for profile, entries in data.items():
        if not isinstance(profile, str) or not profile.strip() or not isinstance(entries, list):
            raise ValueError("Each workspace group needs a profile title and a project list.")
        available[profile] = []
        for entry in entries:
            if not isinstance(entry, dict) or any(not isinstance(entry.get(key), str) or not entry[key].strip()
                                                  for key in ("label", "title", "root")):
                raise ValueError("Each project needs label, title and root strings.")
            root = pathlib.Path(entry["root"])
            if not root.is_absolute():
                raise ValueError(f"Workspace root must be absolute: {root}")
            if not root.is_dir():
                if available_only:
                    continue
                raise ValueError(f"Workspace root does not exist: {root}")
            resolved = str(root.resolve()).casefold()
            if entry["title"] in titles or resolved in roots:
                raise ValueError("Workspace titles and roots must be unique.")
            if not entry["title"].startswith(profile + " / "):
                raise ValueError("Project titles must start with their profile and ' / '.")
            titles.add(entry["title"])
            roots.add(resolved)
            available[profile].append(entry)
    return available

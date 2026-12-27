#!/usr/bin/env python3
"""Rebuild obsidian_recipes_index.json from the folders in obsidian_sources.json.

Reads the vault, never writes to it. On a configuration problem it exits with
status 1 and leaves the existing index as it was.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

USER_DATA = Path.home() / ".codex" / "user-data" / "solo-kitchen"

FRONTMATTER = re.compile(r"\A---\s*\n.*?\n---\s*(?:\n|\Z)", re.S)
WIKILINK = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")

# A section label: "## 食材", "**做法**", "材料（2人份）：", "Ingredients:"
LABEL = r"^\s*(?:#{1,6}\s*)?(?:[*_]{1,2})?\s*(?:\d+[.、]\s*)?(?:%s)[^\n]{0,20}$"
INGREDIENT_LABEL = re.compile(
    LABEL % "核心食材|主要食材|食材|材料|用料|配料|原料|ingredients?", re.I | re.M
)
STEP_LABEL = re.compile(
    LABEL % "做法|作法|步骤|步驟|制作|製作|烹饪|烹飪|手順|作り方|"
    "steps?|method|directions|instructions", re.I | re.M
)
QUANTITY = re.compile(
    r"(?:大さじ|小さじ|カップ)\s*\d"
    r"|\d+(?:[./]\d+)?\s*(?:kg|g|ml|l|cc|tbsp|tsp|cups?|oz|lb)(?![a-z])"
    r"|\d+(?:[./]\d+)?\s*(?:克|千克|公斤|斤|两|毫升|升|勺|汤匙|茶匙|个|個|颗|顆|根|片|瓣|枚|本|把|盒|块|塊|碗)",
    re.I,
)
NUMBERED = re.compile(r"^\s*(?:\d+[.、)）]|[①-⑳])\s*\S", re.M)
COOKING_VERBS = (
    "煎", "炒", "煮", "烤", "蒸", "炸", "焯", "炖", "燉", "焖", "燜", "腌", "醃",
    "切", "焼", "炒め", "茹で", "揚げ", "fry", "boil", "simmer", "bake", "roast", "chop",
)
MENU_TITLE = ("献立", "菜单", "菜單", "menu")


class ConfigError(Exception):
    pass


def read_config(path):
    if not path.exists():
        raise ConfigError(f"config not found: {path} (run install.py first)")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        raise ConfigError(
            f"{path} is not valid JSON: {error}. "
            "On Windows, write paths with forward slashes, e.g. D:/Notes"
        ) from error


def resolve_roots(config):
    """Return (vault, existing recipe folders, configured folder names)."""
    if not config.get("vault_path"):
        raise ConfigError("vault_path is empty in obsidian_sources.json")
    vault = Path(config["vault_path"]).expanduser().resolve()
    if not vault.is_dir():
        raise ConfigError(f"vault not found: {vault}")

    names = [config.get("primary_recipe_dir"), *config.get("recipe_dirs", [])]
    names = list(dict.fromkeys(name for name in names if name))
    if not names:
        raise ConfigError("set primary_recipe_dir or recipe_dirs in obsidian_sources.json")

    roots = []
    for name in names:
        root = (vault / name).resolve()
        if not root.is_relative_to(vault):
            print(f"warning: skipped, outside the vault: {name}", file=sys.stderr)
        elif not root.is_dir():
            print(f"warning: skipped, folder not found: {name}", file=sys.stderr)
        else:
            roots.append(root)
    if not roots:
        raise ConfigError("none of the configured recipe folders exist; index left unchanged")
    return vault, roots, names


def note_signals(title, body, links):
    lower = body.lower()
    has_ingredients = bool(INGREDIENT_LABEL.search(body)) or len(QUANTITY.findall(body)) >= 3
    has_steps = bool(STEP_LABEL.search(body)) or (
        len(NUMBERED.findall(body)) >= 2
        and sum(verb in lower for verb in COOKING_VERBS) >= 2
    )
    complete = has_ingredients and has_steps
    looks_like_menu = any(word in title.lower() for word in MENU_TITLE) or (
        len(links) >= 3 and not complete
    )
    return {
        "has_ingredients": has_ingredients,
        "has_steps": has_steps,
        "looks_like_menu": looks_like_menu,
        "looks_like_recipe": complete and not looks_like_menu,
    }


def preview(body, limit=360):
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    return "\n".join(lines[:8])[:limit]


def index_note(path, vault):
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    body = FRONTMATTER.sub("", text, count=1)
    links = sorted(set(WIKILINK.findall(text)))
    stat = path.stat()
    return {
        "title": path.stem,
        "path": str(path),
        "relative_path": path.relative_to(vault).as_posix(),
        "mtime": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
        "size_bytes": stat.st_size,
        "wikilinks": links,
        "signals": note_signals(path.stem, body, links),
        "preview": preview(body),
    }


def build_index(config):
    vault, roots, names = resolve_roots(config)
    notes, seen = [], set()
    for root in roots:
        for path in sorted(root.rglob("*.md")):
            relative = path.relative_to(vault)
            # .trash, .obsidian and other hidden folders are not recipes.
            if path in seen or any(part.startswith(".") for part in relative.parts):
                continue
            seen.add(path)
            try:
                notes.append(index_note(path, vault))
            except OSError as error:
                print(f"warning: skipped {relative}: {error}", file=sys.stderr)
    return {
        "version": 1,
        "vault_path": str(vault),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "recipe_dirs": names,
        "notes": notes,
    }


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def main(user_data=USER_DATA):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    try:
        config = read_config(user_data / "obsidian_sources.json")
        index = build_index(config)
    except ConfigError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    index_path = Path(
        config.get("index_path") or user_data / "obsidian_recipes_index.json"
    ).expanduser()
    write_json(index_path, index)
    recipes = sum(note["signals"]["looks_like_recipe"] for note in index["notes"])
    print(f"indexed {len(index['notes'])} notes ({recipes} complete recipes) -> {index_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

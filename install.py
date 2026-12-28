#!/usr/bin/env python3
"""Install or update the solo-kitchen skill. Existing user data is never overwritten."""
import argparse
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
SKILL_NAME = "solo-kitchen"
SKILL_DIRS = {"codex": ".agents/skills", "claude": ".claude/skills"}
RETIRED = ["references/manual_output.md"]  # shipped by earlier versions


def install(agents, home):
    for agent in agents:
        target = home / SKILL_DIRS[agent] / SKILL_NAME
        shutil.copytree(
            REPO / "skill", target, dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        for name in RETIRED:
            (target / name).unlink(missing_ok=True)
        print(f"skill  -> {target}")

    data = home / ".codex" / "user-data" / SKILL_NAME
    data.mkdir(parents=True, exist_ok=True)
    for template in sorted((REPO / "user-data-template").iterdir()):
        target = data / template.name
        if target.exists():
            print(f"keep   {target}")
        else:
            shutil.copyfile(template, target)
            print(f"create {target}")

    old = home / ".codex" / "skills" / SKILL_NAME
    if "codex" in agents and old.exists():
        print(f"note: an older copy is at {old}. Remove it so Codex does not list the skill twice.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=["codex", "claude", "both"], default="codex")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    install(list(SKILL_DIRS) if args.agent == "both" else [args.agent], Path.home())


if __name__ == "__main__":
    main()

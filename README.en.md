# CookGPT

[中文](README.md)

A cooking skill for Codex and Claude Code.

After a day of writing code, the last thing I want to think about is dinner. Tell it what you have and how many people are eating. It picks a dish from recipes you trust and sends you the plan. Once you say yes, it draws the plan as one long picture to save on your phone and cook from.

[![Bak kut teh handbook](docs/example.png)](docs/example-full.jpg)

Parts of a bak kut teh for two. [Open the full picture](docs/example-full.jpg). Labels can be in Chinese or English.

## How it works

```text
$solo-kitchen I have eggs, tomatoes, spinach and frozen shrimp. Dinner for one, under 30 minutes.
```

1. No idea what to eat? It offers three or four dishes. If you have a dish or a video link in mind, send that.
2. It scales the recipe and sends a text plan: menu, amounts, shopping list, what happens at which minute, where the recipe comes from, and which numbers are estimates.
3. Change anything you like until the plan is right.
4. It draws the picture. The default is one long JPG. Ask for a PDF if you prefer phone-sized pages.
5. Tell it when you have cooked, and it takes the ingredients off your inventory.

The picture has a timeline, a prep list with checkboxes, and for each step the heat, the time and the sign that it is done. It ends with fixes for common mistakes and the recipe source.

## Install

You need Python 3.9 or later, and Chrome, Edge, Brave or Chromium to draw the picture. On Windows, use `python` instead of `python3`.

```bash
git clone https://github.com/juneins/CookGPT.git
cd CookGPT
python3 install.py                  # Codex
python3 install.py --agent claude   # Claude Code
python3 install.py --agent both     # both
```

To update, run `git pull` and the installer again. Your profile, inventory and source list stay as they are.

Call it with `$solo-kitchen` in Codex or `/solo-kitchen` in Claude Code. Recent Codex versions leave skill descriptions out of the context by default, so "what's for dinner?" may not wake it up.

The first run asks three things: allergies and restrictions, your equipment, and what food you have.

## Where recipes come from

It searches in this order and stops at the first recipe with both amounts and steps:

1. a link or recipe you send
2. recipes it has checked before
3. your Obsidian recipe notes, read-only
4. YouTube channels you trust, using subtitles and descriptions only
5. recipe sites on your list

If nothing fits, it stops and asks you. It does not make up a recipe, and it skips videos whose steps cannot be recovered from the subtitles.

The preset channels are ones I watch, and xiachufang.com is excluded by default. Change both in `trusted_sources.json`.

Allergies and restrictions come before everything else. It does not give medical or dietary advice.

## Your data

Everything is in `~/.codex/user-data/solo-kitchen/`, shared by Codex and Claude Code. Fill it in yourself, or let the skill fill it in as you go.

| File | What is in it |
|---|---|
| `profile.json` | restrictions, equipment, taste, budget, where you shop |
| `inventory.json` | what is at home |
| `trusted_sources.json` | recipe sources you trust, and sites you do not want |
| `obsidian_sources.json` | where your Obsidian vault and recipe folders are |
| `recipe_knowledge.jsonl` | summaries of recipes already checked |
| `obsidian_recipes_index.json` | note index, generated |

Obsidian setup, with forward slashes in Windows paths:

```json
{
  "vault_path": "D:/Notes",
  "primary_recipe_dir": "Recipes",
  "recipe_dirs": ["Recipes"]
}
```

Every field is described in [`data_schema.md`](skill/references/data_schema.md).

## Just the drawing script

It works without the skill:

```bash
python3 skill/scripts/make_handbook.py examples/bak-kut-teh.json --format both
```

Copy [`examples/bak-kut-teh.json`](examples/bak-kut-teh.json) and put in your own dish. The format is in [`handbook.md`](skill/references/handbook.md).

## Working on the code

```bash
python3 -m unittest discover -s tests
```

## License

[MIT](LICENSE)

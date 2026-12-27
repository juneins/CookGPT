import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO), str(REPO / "skill" / "scripts")]

import install  # noqa: E402
import sync_obsidian_recipes as sync  # noqa: E402

RECIPE = """---
tags: [快手]
---
## 食材
- [[番茄]] 2个
- [[鸡蛋]] 3个
- [[葱]]
## 步骤
1. 炒蛋盛出
2. 番茄炒出汁，回锅
"""


class TempCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()


class SyncTest(TempCase):
    def setUp(self):
        super().setUp()
        self.vault, self.data = self.root / "vault", self.root / "data"
        self.data.mkdir()
        self.note("菜谱/番茄炒蛋.md", RECIPE)

    def note(self, name, text):
        path = self.vault / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_sync(self, **config):
        config = {"vault_path": str(self.vault), "recipe_dirs": ["菜谱"], **config}
        (self.data / "obsidian_sources.json").write_text(json.dumps(config), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return sync.main(self.data)

    def notes(self):
        index = json.loads((self.data / "obsidian_recipes_index.json").read_text(encoding="utf-8"))
        return {note["relative_path"]: note for note in index["notes"]}

    def test_recipe_with_many_links_is_a_recipe(self):
        self.assertEqual(self.run_sync(), 0)
        note = self.notes()["菜谱/番茄炒蛋.md"]
        self.assertTrue(note["signals"]["looks_like_recipe"])
        self.assertFalse(note["signals"]["looks_like_menu"])
        self.assertTrue(note["preview"].startswith("## 食材"))

    def test_other_notes_are_not_recipes(self):
        self.note("菜谱/随笔.md", "今天先去公司，然后加入了一个新群，料理店排队太久没吃。")
        self.note("菜谱/本周菜单.md", "周一 [[番茄炒蛋]]")
        self.note("菜谱/想吃.md", "[[a]] [[b]] [[c]]")
        self.run_sync()
        notes = self.notes()
        for name in ("随笔", "本周菜单", "想吃"):
            self.assertFalse(notes[f"菜谱/{name}.md"]["signals"]["looks_like_recipe"], name)
        self.assertTrue(notes["菜谱/想吃.md"]["signals"]["looks_like_menu"])

    def test_recipe_without_headings_and_in_other_languages(self):
        self.note("菜谱/plain.md", "200g鸡腿，30ml酱油，姜 3片\n1. 鸡腿切块\n2. 小火煮 15 分钟")
        self.note("菜谱/ja.md", "**材料（2人分）**\n卵 2個\n\n**作り方**\n焼く")
        self.note("菜谱/en.md", "Ingredients:\n- 2 eggs\n\nDirections:\nFry.")
        self.run_sync()
        for name in ("plain", "ja", "en"):
            self.assertTrue(self.notes()[f"菜谱/{name}.md"]["signals"]["looks_like_recipe"], name)

    def test_hidden_folders_and_overlaps(self):
        self.note("菜谱/.trash/删掉的.md", RECIPE)
        self.run_sync(primary_recipe_dir="菜谱", recipe_dirs=["菜谱", "."])
        index = json.loads((self.data / "obsidian_recipes_index.json").read_text(encoding="utf-8"))
        self.assertEqual([n["relative_path"] for n in index["notes"]], ["菜谱/番茄炒蛋.md"])

    def test_primary_dir_alone_is_enough(self):
        self.assertEqual(self.run_sync(primary_recipe_dir="菜谱", recipe_dirs=[]), 0)
        self.assertEqual(len(self.notes()), 1)

    def test_bad_config_keeps_the_old_index(self):
        self.run_sync()
        for bad in (
            {"recipe_dirs": ["typo"]}, {"recipe_dirs": []}, {"recipe_dirs": [".."]},
            {"vault_path": ""}, {"vault_path": str(self.root / "missing")},
        ):
            self.assertEqual(self.run_sync(**bad), 1, bad)
            self.assertEqual(len(self.notes()), 1, bad)


class InstallTest(TempCase):
    def test_update_keeps_user_data(self):
        with contextlib.redirect_stdout(io.StringIO()):
            install.install(["codex", "claude"], self.root)
            inventory = self.root / ".codex/user-data/solo-kitchen/inventory.json"
            inventory.write_text("mine", encoding="utf-8")
            install.install(["codex"], self.root)
        self.assertEqual(inventory.read_text(encoding="utf-8"), "mine")
        for folder in (".agents", ".claude"):
            self.assertTrue((self.root / folder / "skills/solo-kitchen/SKILL.md").exists())


class TemplateTest(unittest.TestCase):
    def test_templates_parse(self):
        for path in (REPO / "user-data-template").glob("*.json"):
            json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

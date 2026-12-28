# CookGPT

[English](README.en.md)

一个做饭用的 skill，装在 Codex 或 Claude Code 里。

写完一天代码，最懒得想的就是晚上吃什么。把家里有的东西和吃饭人数告诉它，它从你信得过的菜谱里挑菜，先发一份流程给你看。你说可以，它再画成一张操作长图，存到手机里，进厨房照着做。

[![肉骨茶操作图](docs/example.png)](docs/example-full.jpg)

上面是两人份肉骨茶的其中几段，[点开看完整长图](docs/example-full.jpg)。

## 怎么用

```text
$solo-kitchen 冰箱里有鸡蛋、番茄、菠菜和冻虾仁，今晚一个人吃，30 分钟以内。
```

1. 没想好吃什么，它给三四个选择。想好了，或者手里有视频链接，直接发给它。
2. 它按人数换算用量，先发文字版：菜单、用量、买菜清单、第几分钟做什么、菜谱出处，还有哪些数字是估的。
3. 要改就在这一步改，改到你说可以。
4. 出图。默认是一张 JPG 长图，也可以要手机竖屏的 PDF。
5. 做完跟它说一声，它把用掉的食材从库存里减掉。

图上有时间轴、能打勾的备料清单，每一步写清楚火力、时间和看到什么算好。最后是出错了怎么救，以及菜谱来源。

微信会压缩长图，发的时候记得勾「原图」。

## 安装

需要 Python 3.9 以上，电脑上有 Chrome、Edge、Brave 或 Chromium 任意一个（出图用）。Windows 上把 `python3` 换成 `python`。

```bash
git clone https://github.com/juneins/CookGPT.git
cd CookGPT
python3 install.py                  # Codex
python3 install.py --agent claude   # Claude Code
python3 install.py --agent both     # 两个都装
```

更新：`git pull`，再跑一次安装。你的档案、库存和信源不会被覆盖。

Codex 里用 `$solo-kitchen` 叫它，Claude Code 里用 `/solo-kitchen`。新版 Codex 默认不会把 skill 的说明放进上下文，只说「今晚吃什么」可能叫不醒它。

第一次用会问三件事：忌口和过敏、有哪些厨具、家里现在有什么。

## 菜谱从哪来

按这个顺序找，找到用量和步骤都齐全的就停：

1. 你发的链接或菜谱
2. 以前核对过的菜谱缓存
3. 你的 Obsidian 菜谱笔记，只读
4. 信得过的 YouTube 频道，只取字幕和视频说明
5. 你加进名单的菜谱网站

都找不到，它会停下来问你，不会自己编一个。字幕太乱、步骤对不上的视频也不用。

预设的频道是我自己常看的，下厨房默认排除，在 `trusted_sources.json` 里改。

过敏和忌口排在所有条件前面。它不提供医疗或营养方面的建议。

## 你的数据

都在 `~/.codex/user-data/solo-kitchen/`，Codex 和 Claude Code 共用一份。可以自己填，也可以边用边让它填。

| 文件 | 内容 |
|---|---|
| `profile.json` | 忌口、厨具、口味、预算、平时在哪买菜 |
| `inventory.json` | 家里现在有什么 |
| `trusted_sources.json` | 信得过的菜谱来源，和不想用的网站 |
| `obsidian_sources.json` | Obsidian 库的位置和菜谱文件夹 |
| `recipe_knowledge.jsonl` | 核对过的菜谱摘要 |
| `obsidian_recipes_index.json` | 笔记索引，自动生成 |

Obsidian 这样配，Windows 路径用正斜杠：

```json
{
  "vault_path": "D:/Notes",
  "primary_recipe_dir": "菜谱",
  "recipe_dirs": ["菜谱"]
}
```

每个字段的说明在 [`data_schema.md`](skill/references/data_schema.md)。

## 只用出图脚本

不装 skill 也能单独出图：

```bash
python3 skill/scripts/make_handbook.py examples/bak-kut-teh.json --format both
```

照着 [`examples/bak-kut-teh.json`](examples/bak-kut-teh.json) 改成你的菜就行，格式说明在 [`handbook.md`](skill/references/handbook.md)。

## 改代码

```bash
python3 -m unittest discover -s tests
```

## License

[MIT](LICENSE)

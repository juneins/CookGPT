# Drawing The Handbook

Only after the user has agreed to the text plan.

1. Write the agreed plan as JSON (format below) to a temporary folder.
2. Run the script from the skill folder. On Windows use `python`.

   ```bash
   python3 scripts/make_handbook.py plan.json --out "<folder>"              # one long JPG
   python3 scripts/make_handbook.py plan.json --out "<folder>" --format pdf # phone-portrait PDF
   ```

   Save to the folder the user named, otherwise to the current folder. The script prints the path of each file. If it lists problems, fix the JSON and run it again; it draws nothing until the plan is complete.
3. Open the picture and check it: every amount matches the text plan, no text is cut off, the steps are in the right order.
4. Show the picture in chat if the client can, and give the full path. Remind the user once that WeChat shrinks long pictures unless they are sent as 原图.

The script draws with a Chrome, Edge, Brave or Chromium that is already installed. A sandbox may stop it from starting a browser: ask for permission to run the command outside the sandbox. If no browser is found, say so and give the steps as text; do not install one without asking.

## Plan Format

```json
{
  "title": "肉骨茶",
  "subtitle": "配蚝油西生菜",
  "covers": ["ribs", "greens"],
  "servings": 2,
  "total_minutes": 70,
  "hands_on_minutes": 30,
  "timeline": [
    {"lane": "你要动手", "blocks": [[0, 10, "备料"], [44, 53, "蘸料"], [55, 65, "生菜"]]},
    {"lane": "高压锅自己干", "blocks": [[10, 20, "上汽"], [20, 40, "压 20 分"], [40, 55, "泄压 15"]]}
  ],
  "ingredients": [
    {"group": "主料", "items": [["猪肋排，切成单根", "6 根，约 600g"]]}
  ],
  "steps": [
    {
      "dish": "",
      "title": "高压锅炖",
      "icon": "pressure",
      "do": "放排骨、香料包、大蒜，加水 1500ml、鱼露 2 小勺，盖好。",
      "fire": "上汽后转小火",
      "time": "压 20 分钟",
      "look": "上汽后开始计时",
      "warn": "水不能超过锅里的最高水位线"
    }
  ],
  "fixes": [["排骨还硬", "盖好再压 5–8 分钟"]],
  "changes": ["用量按两人份换算"],
  "sources": [{"name": "詹姆士「肉骨茶」", "url": "https://..."}]
}
```

- `lang`: `"en"` for English labels. Leave it out for Chinese.
- `covers`: the main dish first, then up to two side dishes. Pick the closest type: `ribs` 带骨肉的汤, `soup` 汤和炖菜, `stirfry` 炒菜, `noodles` 汤面拌面, `pasta` 意面, `rice` 盖饭炒饭, `fish` 鱼, `roast` 煎烤的肉, `greens` 蔬菜沙拉.
- `timeline`: the first lane is the user's own work and adds up to `hands_on_minutes`. Other lanes are for pots and ovens that run by themselves. Minutes count from the start.
- `dish`: for a meal with several dishes, name the dish and the minute it starts, for example `鲜虾意面 · 第 30 分钟`. Leave it out for a single dish.
- `icon`: `wash` 洗、泡、解冻, `cut` 切, `mix` 拌、腌, `sauce` 调酱汁, `spice` 香料, `boil` 煮, `stew` 炖、焖, `blanch` 焯青菜, `stirfry` 炒, `pan` 煎, `deepfry` 炸, `steam` 蒸, `oven` 烤箱、空气炸锅, `pressure` 高压锅, `release` 泄压, `wait` 等、醒、静置, `rice` 煮饭, `noodles` 煮面, `season` 调味, `greens` 处理青菜, `chill` 冷藏, `serve` 装盘.
- `fire`, `time`, `look`, `warn` are optional, but a step with heat needs `time` and `look`.

## Writing The Steps

The reader has wet hands and one second to look.

- One action block per step, at most two or three sentences. Parallel work goes into the step where the user has time for it.
- Repeat the amount in the step, so nobody scrolls back to the list. It must match the list.
- `look` is what the cook sees, hears or smells: `颜色变亮马上捞`, not `炒至断生即可`.
- `warn` is for things that hurt someone or ruin the dish: pressure, hot oil, raw meat, undercooked poultry or shellfish. Never drop one to save space.
- Order steps by the clock across dishes. Seafood, noodles and fried food come last.
- Everything used in a step is in the ingredients, including rice, oil and water for a sauce.
- `fixes`: three to five things that really go wrong with this dish, each with one move.
- `changes`: what differs from the source, and which numbers are estimates.

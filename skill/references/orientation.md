# Orientation

The user is usually hungry when this runs. Ask only what a safe first recommendation needs; collect the rest as it comes up.

## Starting Questions

Ask these in one message, and wait for the answers:

```text
第一次用，先问三件事，答完就能开始：

1. 有没有过敏、忌口，或者宗教 / 医疗上的饮食限制？没有就说"没有"。
2. 有哪些厨具？（比如：一口炒锅、电饭锅、微波炉，没有烤箱）
3. 家里现在有什么食材和调料？懒得列就说"从空库存开始"。
```

Skip a question the user has already answered. Do not guess an answer about allergies or restrictions: if it is missing, ask again.

Then write `profile.json` and `inventory.json`, and set `orientation_completed` to `true`.

## Defaults Until The User Says Otherwise

Use these without asking, mention them in one line with the first recommendation, and leave the profile fields empty until the user confirms or changes them:

| Topic | Default |
|---|---|
| Serving | 1 person, 1 meal |
| Time | up to 30 minutes |
| Complexity | low to medium |
| Cleanup | low: one pan if possible |
| Spice | mild, chili on the side |

## Ask When It First Matters

| Field | Ask when |
|---|---|
| `location`, `shopping_channels` | the first shopping list or price check |
| `budget` | the user mentions cost, or purchases are more than a few items |
| `taste_preferences` | two candidates differ mainly by flavor, or the user rejects one |
| `optional.*` (body profile, nutrition goals, meal times and so on) | the user brings it up |

Save an answer to the profile the first time it is given, so it is never asked twice. If the user wants to fill in everything at once, go through the fields of `profile.json` in one message.

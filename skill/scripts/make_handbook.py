#!/usr/bin/env python3
"""Turn a confirmed cooking plan (JSON) into a phone-sized picture handbook.

    python make_handbook.py plan.json                 # one long JPG
    python make_handbook.py plan.json --format pdf    # phone-portrait pages
    python make_handbook.py plan.json --format both --out D:/recipes

The plan format is in references/handbook.md. Rendering uses a Chrome, Edge,
Brave or Chromium that is already installed; nothing is downloaded. Set
COOKGPT_BROWSER to the program's path if it is somewhere unusual.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

from handbook_art import COVERS, GREEN, ICONS, INK, RED, cover, icon

CSS = Path(__file__).resolve().parent.parent / "assets" / "handbook.css"
WIDTH = 400          # CSS pixels, the width the layout is drawn for
MAX_SCALE = 2.7      # 1080 px wide
MAX_PIXELS = 16000   # browsers cannot capture a picture taller than about 16384 px

TEXT = {
    "zh": dict(prep="先备齐", servings="人份", total="分钟做完", active="分钟动手", fire="火", time="时间",
               look="看", warn="小心", fixes="不对劲时", sources="做法参考：", changes="和原方不同：",
               end="{} 开吃", sep="；", file="操作图"),
    "en": dict(prep="Get ready", servings="servings", total="min total", active="min hands-on", fire="Heat", time="Time",
               look="Look for", warn="Careful", fixes="If it goes wrong", sources="Based on: ", changes="Changed from the source: ",
               end="{} eat", sep="; ", file="handbook"),
}


class PlanError(Exception):
    pass


# ---------- checking the plan ----------


def units(text):
    """Text width in full-width characters; Latin letters count as a bit over half."""
    return sum(1 if ord(c) > 0x2E7F or c in "“”‘’…—" else .56 for c in str(text))


def fit_label(label, width):
    """Return (font size, lines) that fit a timeline block, or None."""
    label = str(label)
    half = math.ceil(len(label) / 2)
    halves = label.split(" ", 1) if " " in label else [label[:half], label[half:]]
    options = [(15, [label]), (13, [label])]
    if len(label) > 1 and (" " in label or label.isalpha() and not label.isascii()):
        options.append((13, halves))
    return next((o for o in options if max(map(units, o[1])) * o[0] + 4 <= width), None)


def check(plan):
    """Return a list of problems; empty means the plan can be drawn."""
    bad = []
    if not isinstance(plan, dict):
        return ["the plan must be a JSON object"]

    def text(where, value, limit, required=True):
        if not isinstance(value, str) or not value.strip():
            if required or value not in (None, ""):
                bad.append(f"{where}: text is missing")
        elif units(value) > limit:
            bad.append(f"{where}: too long to read at a glance ({units(value):.0f}, limit {limit}): {value}")

    def pairs(where, value, limits):
        if not isinstance(value, list):
            return bad.append(f"{where}: must be a list of [left, right] pairs")
        for i, pair in enumerate(value, 1):
            if not isinstance(pair, list) or len(pair) != 2:
                bad.append(f"{where} {i}: must be a [left, right] pair")
            else:
                for side, part, limit in zip(("left", "right"), pair, limits):
                    text(f"{where} {i} {side}", part, limit)

    def number(where, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            bad.append(f"{where}: must be a number above 0")
            return False
        return True

    if plan.get("lang", "zh") not in TEXT:
        bad.append(f"lang: use one of {', '.join(TEXT)}")
    text("title", plan.get("title"), 16)
    text("subtitle", plan.get("subtitle"), 24, required=False)
    covers = plan.get("covers")
    if not isinstance(covers, list) or not 1 <= len(covers) <= 3 or any(c not in COVERS for c in covers):
        bad.append(f"covers: 1 to 3 of {', '.join(COVERS)}")

    number("servings", plan.get("servings"))
    timed = number("total_minutes", plan.get("total_minutes")) & number("hands_on_minutes", plan.get("hands_on_minutes"))
    total = plan.get("total_minutes")
    lanes = plan.get("timeline")
    if not isinstance(lanes, list) or not 1 <= len(lanes) <= 3:
        bad.append("timeline: 1 to 3 lanes, the first one is the cook's own work")
    elif timed:
        for lane in lanes:
            if not isinstance(lane, dict) or not isinstance(lane.get("blocks"), list) or not lane["blocks"]:
                bad.append("timeline: every lane needs a name and blocks")
                continue
            name, last = lane.get("lane"), 0
            text("timeline lane", name, 16)
            for block in lane["blocks"]:
                if not (isinstance(block, list) and len(block) == 3 and all(isinstance(n, (int, float)) for n in block[:2])):
                    bad.append(f"timeline {name}: a block is [start, end, label]")
                    continue
                start, end, label = block
                if not last <= start < end <= total:
                    bad.append(f"timeline {name}: {label} ({start}-{end}) overlaps the block before it or runs past {total} minutes")
                last = end
                if not label or not fit_label(label, (end - start) * 352 / total - 2):
                    bad.append(f"timeline {name}: {label} does not fit in {end - start} minutes; "
                               "use a shorter label or join it with the block next to it")
        if not bad:
            busy = sum(end - start for start, end, _ in lanes[0]["blocks"])
            if abs(busy - plan["hands_on_minutes"]) > 5:
                bad.append(f"hands_on_minutes is {plan['hands_on_minutes']}, but the first timeline lane adds up to {busy}")

    groups = plan.get("ingredients")
    if not isinstance(groups, list) or not groups:
        bad.append("ingredients: at least one group")
    for group in groups if isinstance(groups, list) else []:
        if not isinstance(group, dict):
            bad.append("ingredients: a group is {group, items}")
            continue
        text("ingredients group", group.get("group"), 16)
        pairs(f"ingredients {group.get('group')}", group.get("items"), (18, 14))
        if isinstance(group.get("items"), list) and not 1 <= len(group["items"]) <= 14:
            bad.append(f"ingredients {group.get('group')}: 1 to 14 items, split longer groups")

    steps = plan.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 16:
        bad.append("steps: 1 to 16 steps")
    for i, step in enumerate(steps if isinstance(steps, list) else [], 1):
        if not isinstance(step, dict):
            bad.append(f"step {i}: must be an object")
            continue
        text(f"step {i} title", step.get("title"), 14)
        text(f"step {i} do", step.get("do"), 80)
        if step.get("icon") not in ICONS:
            bad.append(f"step {i} icon: use one of {', '.join(ICONS)}")
        for key, limit in (("dish", 16), ("fire", 12), ("time", 12), ("look", 34), ("warn", 40)):
            text(f"step {i} {key}", step.get(key), limit, required=False)
        if step.get("fire") and not (step.get("time") and step.get("look")):
            bad.append(f"step {i}: a step with heat also needs time and look (the sign that it is done)")

    pairs("fixes", plan.get("fixes", []), (14, 40))
    sources = plan.get("sources")
    if not isinstance(sources, list) or not sources:
        bad.append("sources: a handbook needs at least one real source")
    for source in sources if isinstance(sources, list) else []:
        if not isinstance(source, dict) or not source.get("name") or not source.get("url"):
            bad.append("sources: every source needs a name and a url (or note path)")
    if not isinstance(plan.get("changes", []), list):
        bad.append("changes: must be a list of short sentences")
    return bad


# ---------- drawing ----------

AMOUNT = re.compile(
    r"((?:[\u4e00-\u9fff]{1,3} )?(?:约 ?)?(?:[½¼¾⅓⅔]|\d+(?:\.\d+)?[½¼¾]?(?:[–~-]\d+(?:\.\d+)?)?)\s?"
    r"(?:大勺|小勺|分钟|小时|毫升|厘米|秒|克|度|个|根|颗|粒|棵|片|瓣|块|碗|杯|勺|ml|kg|cm|g|L|°C|℃|min|tbsp|tsp))"
)


def rich(text):
    """Escape text and keep an ingredient, its amount and the unit on one line."""
    return AMOUNT.sub(r'<span class="nb">\1</span>', escape(str(text)))


def number_text(value):
    return f"{value:g}"


def timeline(plan, words):
    total = plan["total_minutes"]
    px = 352 / total
    parts, y = [], 16
    for row, lane in enumerate(plan["timeline"]):
        longest = max(end - start for start, end, _ in lane["blocks"])
        parts.append(f'<text x="0" y="{y}" font-size="15" font-weight="700" fill="#55635C">{escape(lane["lane"])}</text>')
        for start, end, label in lane["blocks"]:
            fill, ink = (GREEN, "#fff") if row == 0 else (RED, "#fff") if end - start == longest else ("#F2C9BF", INK)
            width = (end - start) * px - 2
            size, lines = fit_label(label, width)
            parts.append(f'<rect x="{start * px:.1f}" y="{y + 8}" width="{width:.1f}" height="38" rx="5" fill="{fill}"/>')
            for line, base in zip(lines, (24, 39) if len(lines) == 2 else (33,)):
                parts.append(f'<text x="{start * px + width / 2:.1f}" y="{y + base}" text-anchor="middle" font-size="{size}" '
                             f'font-weight="700" fill="{ink}">{escape(line)}</text>')
        y += 68
    gap = next(g for g in (5, 10, 15, 20, 30, 60, 120, 240, 480, 10 ** 6) if total / g <= 6)
    for tick in range(0, int(total * .76) + 1, gap):
        parts.append(f'<text x="{tick * px:.1f}" y="{y}" font-size="14" fill="#55635C" text-anchor="{"middle" if tick else "start"}">{tick}</text>')
    parts.append(f'<text x="352" y="{y}" font-size="14" fill="#55635C" text-anchor="end">{words["end"].format(number_text(total))}</text>')
    return f'<svg viewBox="0 0 352 {y + 5}" class="tl">{"".join(parts)}</svg>'


def step_card(n, step, words):
    dish = f'<span class="dish">{escape(step["dish"])}</span>' if step.get("dish") else ""
    keys = "".join(
        f'<div class="{css}"><span>{words[key]}</span><strong>{rich(step[key])}</strong></div>'
        for key, css in (("fire", "f"), ("time", "t")) if step.get(key)
    )
    rows = f'<div class="keys">{keys}</div>' if keys else ""
    for key, css in (("look", "look"), ("warn", "look warn")):
        if step.get(key):
            rows += f'<div class="{css}"><span>{words[key]}</span><strong>{rich(step[key])}</strong></div>'
    return (f'<section class="step"><div class="top"><b class="n">{n}</b><div>{dish}<h4>{escape(step["title"])}</h4></div>'
            f'<i>{icon(step["icon"])}</i></div><p>{rich(step["do"])}</p>{rows}</section>')


# Splits the blocks over fixed-height pages; a block is never cut in two.
PAGINATE = """
const flow = document.querySelector('.flow'), blocks = [...flow.children];
let page;
const fresh = () => { page = document.createElement('div'); page.className = 'page'; document.body.append(page); };
const over = () => { const last = page.lastElementChild.getBoundingClientRect().bottom;
  return last > page.getBoundingClientRect().bottom - 18; };
fresh();
blocks.forEach((block, i) => {
  if (i === 1) fresh();  // the cover has a page to itself
  page.append(block);
  if (page.children.length > 1 && over()) {
    const mate = block.matches('footer') && page.children.length > 2 ? blocks[i - 1] : null;
    fresh();
    if (mate) page.append(mate);  // never leave the footer alone on a page
    page.append(block);
  }
});
flow.remove();
"""
MEASURE = """
const root = document.documentElement, box = document.body.getBoundingClientRect();
root.dataset.height = Math.ceil(box.height);
root.dataset.wide = [...document.querySelectorAll('.step, li, .cover, dl, footer')]
  .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.trim().slice(0, 20)).join(' | ');
"""


def build_html(plan, paged=False):
    words = TEXT[plan.get("lang", "zh")]
    title, subtitle = plan["title"], plan.get("subtitle")
    size = max(34, min(60, int(350 / units(title))))
    facts = "".join(f"<div><strong>{number_text(plan[key])}</strong><span>{words[word]}</span></div>" for key, word in
                    (("servings", "servings"), ("total_minutes", "total"), ("hands_on_minutes", "active")))
    blocks = [
        f'<header class="cover"><div><h1 style="font-size:{size}px">{escape(title)}</h1>'
        + (f'<div class="sub">{escape(subtitle)}</div>' if subtitle else "")
        + f'</div>{cover(plan["covers"])}<div class="facts">{facts}</div>{timeline(plan, words)}</header>'
    ]
    for i, group in enumerate(plan["ingredients"]):
        rows = "".join(f"<li><em></em><span>{rich(name)}</span><b>{rich(amount)}</b></li>" for name, amount in group["items"])
        head = f'<h2>{words["prep"]}</h2>' if i == 0 else ""
        blocks.append(f'<section>{head}<h3>{escape(group["group"])}</h3><ul>{rows}</ul></section>')
    for n, step in enumerate(plan["steps"], 1):
        blocks.append(step_card(n, step, words))
    if plan.get("fixes"):
        rows = "".join(f"<dt>{rich(sign)}</dt><dd>{rich(cure)}</dd>" for sign, cure in plan["fixes"])
        blocks.append(f'<section><h3>{words["fixes"]}</h3><dl>{rows}</dl></section>')
    foot = [words["sources"] + words["sep"].join(escape(s["name"]) for s in plan["sources"])]
    if plan.get("changes"):
        foot.append(words["changes"] + words["sep"].join(rich(c) for c in plan["changes"]))
    blocks.append(f'<footer>{"<br>".join(foot)}</footer>')
    lang = "zh-CN" if plan.get("lang", "zh") == "zh" else "en"
    return (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{escape(title)}</title>'
            f'<style>{CSS.read_text(encoding="utf-8")}</style></head><body><div class="flow">{"".join(blocks)}</div>'
            f'<script>{PAGINATE if paged else ""}{MEASURE}</script></body></html>')


# ---------- rendering ----------


def find_browser():
    chosen = os.environ.get("COOKGPT_BROWSER")
    if chosen:
        return chosen if Path(chosen).is_file() else shutil.which(chosen)
    if sys.platform == "win32":
        roots = [os.environ.get(k) for k in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA")]
        tails = ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe",
                 "BraveSoftware/Brave-Browser/Application/brave.exe", "Chromium/Application/chrome.exe")
        paths = [Path(root) / tail for tail in tails for root in roots if root]
    elif sys.platform == "darwin":
        paths = [Path(root) / f"Applications/{name}.app/Contents/MacOS/{name}" for root in ("/", Path.home())
                 for name in ("Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium")]
    else:
        names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser")
        return next(filter(None, map(shutil.which, names)), None)
    return next((str(path) for path in paths if path.is_file()), None)


def run_browser(browser, work, page, *options):
    command = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               "--no-default-browser-check", "--disable-extensions", f"--user-data-dir={work / 'profile'}"]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        command.append("--no-sandbox")
    result = subprocess.run([*command, *options, page.as_uri()], capture_output=True, timeout=90)
    return result.stdout.decode("utf-8", "replace"), result.stderr.decode("utf-8", "replace")


def render(plan, formats, out_dir):
    browser = find_browser()
    if not browser:
        raise PlanError("no Chrome, Edge, Brave or Chromium found; install one or set COOKGPT_BROWSER to its path")
    words = TEXT[plan.get("lang", "zh")]
    stem = re.sub(r'[\\/:*?"<>|\s]+', "_", plan["title"]).strip("._") or "cookgpt"
    out_dir.mkdir(parents=True, exist_ok=True)
    work, made = Path(tempfile.mkdtemp(prefix="cookgpt-")), []
    try:
        for kind in formats:
            page = work / f"{kind}.html"
            page.write_text(build_html(plan, paged=kind == "pdf"), encoding="utf-8")
            dom, log = run_browser(browser, work, page, f"--window-size={WIDTH},800", "--dump-dom")
            height = re.search(r'data-height="(\d+)"', dom)
            if not height:
                raise PlanError(f"{browser} could not open the page: {log.strip()[-400:]}")
            height = int(height[1])
            wide = re.search(r'data-wide="([^"]+)"', dom)
            if wide:
                print(f"warning: text runs out of its box, shorten it: {wide[1]}", file=sys.stderr)
            raw = work / f"handbook.{kind}"
            if kind == "pdf":
                _, log = run_browser(browser, work, page, "--no-pdf-header-footer", f"--print-to-pdf={raw}")
            else:
                scale = min(MAX_SCALE, math.floor(MAX_PIXELS / height * 100) / 100)
                _, log = run_browser(browser, work, page, f"--window-size={WIDTH},{height}",
                                     f"--force-device-scale-factor={scale}", f"--screenshot={raw}")
            if not raw.is_file() or not raw.stat().st_size:
                raise PlanError(f"{browser} did not write the {kind}: {log.strip()[-400:]}")
            with raw.open("rb") as file:  # older browsers write PNG whatever the name says
                suffix = "png" if file.read(4) == b"\x89PNG" else kind
            target = out_dir / f"{stem}_{words['file']}.{suffix}"
            shutil.copyfile(raw, target)
            made.append(target)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return made


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--format", choices=["jpg", "pdf", "both"], default="jpg")
    parser.add_argument("--out", type=Path, default=Path.cwd(), help="folder for the result (default: current folder)")
    parser.add_argument("--check", action="store_true", help="only check the plan, draw nothing")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        problems = check(plan)
        if problems:
            raise PlanError("fix the plan first:\n- " + "\n- ".join(problems))
        if args.check:
            print("plan is fine")
            return 0
        for path in render(plan, ["jpg", "pdf"] if args.format == "both" else [args.format], args.out.expanduser().resolve()):
            print(path)
    except (OSError, ValueError, PlanError, subprocess.TimeoutExpired) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Fixed drawings for make_handbook.py: step icons and cover dishes, as SVG."""

GREEN, RED, INK, LEAF = "#0E5B45", "#D3321D", "#14201B", "#8CC56A"
BONE, MEAT, CRUST, STEEL = "#F3E3CF", "#C9735A", "#9C4C36", "#DDE5E0"
LINE = f'stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'


def _path(d, fill="none", extra=LINE):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def _stroke(d, color, width):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def _dots(points, r, fill, extra=""):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>' for x, y in points)


# ---------- step icons, 80 x 80 ----------

_STEAM = _path("M30 18q-5-5 0-10M42 18q-5-5 0-10M54 18q-5-5 0-10")
_POT = _path("M14 36h52v22q0 10-10 10H24q-10 0-10-10z", "#fff") + _path("M14 44H7M66 44h7")
_PRESSURE = _path("M12 40h56v20q0 9-9 9H21q-9 0-9-9z", "#fff") + _path("M12 40q2-14 28-14t28 14z", GREEN)

ICONS = {
    "wash": _path("M10 40h60q-2 28-30 28T10 40z", "#fff")
    + _stroke("M18 49q6-5 12 0t12 0 12 0 8-1", "#5FA8C4", 4)
    + _path("M24 12h20q10 0 10 10v4H44v-4H24z", STEEL) + _path("M49 32v4", INK),
    "cut": '<rect x="8" y="46" width="64" height="18" rx="5" fill="#D9A56B" ' + LINE + "/>"
    + _dots([(22, 42), (32, 42)], 5, RED, LINE)
    + _path("M40 40 68 16q6 8-2 17L52 45z", STEEL) + _path("M40 40 28 28", INK, f'stroke="{INK}" stroke-width="7" stroke-linecap="round"'),
    "mix": _path("M10 38h60q-2 30-30 30T10 38z", "#fff") + _path("M20 38q20 9 40 0", MEAT)
    + _stroke("M40 36 58 10", GREEN, 6) + _stroke("M22 47q8 5 18 5", INK, 3),
    "sauce": f'<ellipse cx="40" cy="48" rx="31" ry="18" fill="#fff" {LINE}/>'
    '<ellipse cx="40" cy="46" rx="21" ry="11" fill="#4A2417"/>'
    + _dots([(33, 44), (44, 49), (48, 41)], 3.6, "none", f'stroke="{RED}" stroke-width="3.4"')
    + _stroke("M15 22q18-14 30-2", RED, 8) + _stroke("M45 20l7-6", GREEN, 5),
    "spice": _path("M22 32q-12 16-8 28 4 11 26 11t26-11q4-12-8-28z", "#fff")
    + _path("M22 32q18 7 36 0l5-13q-7 4-11-1-6 5-12 0-6 5-12 0-4 5-11 1z", "#fff")
    + _stroke("M22 32q18 7 36 0", RED, 5) + _dots([(28, 50), (40, 46), (52, 51), (34, 60), (47, 61)], 3.4, INK),
    "boil": _STEAM + _path("M20 36q20-12 40 0", MEAT) + _POT + _dots([(28, 50), (40, 56), (52, 49)], 3.4, "none", f'stroke="{GREEN}" stroke-width="3"'),
    "stew": _STEAM + _path("M12 34h56", INK) + _path("M16 34q2-11 24-11t24 11z", GREEN)
    + _path("M14 38h52v20q0 10-10 10H24q-10 0-10-10z", "#fff") + _path("M14 46H7M66 46h7")
    + _stroke("M30 74q-3-3 0-6M40 76q-3-4 0-7M50 74q-3-3 0-6", RED, 3),
    "blanch": _path("M14 40h52v18q0 10-10 10H24q-10 0-10-10z", "#fff") + _path("M14 47H7M66 47h7")
    + _path("M22 39q-2-17 13-19 4-9 12-3 13 2 10 22z", LEAF) + _stroke("M39 38V25M39 34l-8-7M39 32l8-7", "#fff", 3)
    + _stroke("M24 56q5-4 10 0t10 0 10 0", "#5FA8C4", 3),
    "stirfry": _path("M6 42h56q-3 25-28 25T6 42z", INK) + _path("M61 46 76 36", INK, f'stroke="{INK}" stroke-width="6" stroke-linecap="round"')
    + _stroke("M18 35l10-7", RED, 7) + _stroke("M33 34l4-13", LEAF, 7) + _stroke("M46 35l10-9", MEAT, 7) + _stroke("M22 18l7 2", LEAF, 6) + _stroke("M48 13l-7 1", RED, 6),
    "pan": _path("M6 46h50q0 16-9 16H15q-9 0-9-16z", INK) + _path("M56 50h20", INK, f'stroke="{INK}" stroke-width="6" stroke-linecap="round"')
    + _path("M13 45q0-14 17-14t19 14z", MEAT) + _stroke("M22 40l5-5M31 41l6-6", CRUST, 3)
    + _path("M20 24q-4-4 0-9M31 22q-4-4 0-9M42 24q-4-4 0-9"),
    "deepfry": _path("M14 40h52v18q0 10-10 10H24q-10 0-10-10z", "#F1BE4E") + _path("M14 47H7M66 47h7")
    + _path("M22 38q0-13 9-13t9 13z", MEAT) + _path("M41 38q0-17 9-17t9 17z", MEAT) + _dots([(26, 52), (38, 58), (50, 51), (55, 59)], 2.6, "#fff"),
    "steam": _STEAM + '<rect x="12" y="26" width="56" height="16" rx="4" fill="#E3B57A" ' + LINE + "/>"
    '<rect x="12" y="42" width="56" height="16" rx="4" fill="#E3B57A" ' + LINE + "/>" + _path("M12 34h56M12 50h56") + _path("M18 58h44v5q0 6-6 6H24q-6 0-6-6z", "#fff"),
    "oven": '<rect x="10" y="12" width="60" height="56" rx="6" fill="#fff" ' + LINE + "/>"
    '<rect x="18" y="32" width="44" height="27" rx="3" fill="#F2C9BF" ' + LINE + "/>" + _path("M10 25h60")
    + _dots([(22, 18.5), (32, 18.5)], 2.4, INK) + _path("M26 53q0-11 14-11t14 11z", MEAT) + _stroke("M52 18.500h9", RED, 4),
    "pressure": _PRESSURE + _path("M34 26v-7h12v7", RED) + _path("M12 47H4M68 47h8") + _path("M40 13V6M29 14l-4-6M51 14l4-6"),
    "release": _path("M12 46h56v16q0 8-8 8H20q-8 0-8-8z", "#fff") + _path("M12 46q2-13 28-13t28 13z", GREEN) + _stroke("M40 6v17m-8-7 8 8 8-8", RED, 5),
    "wait": f'<circle cx="40" cy="42" r="28" fill="#fff" {LINE}/>' + _path("M34 8h12M40 8v6") + _stroke("M40 26v16l12 7", RED, 5)
    + _dots([(40, 19), (63, 42), (40, 65), (17, 42)], 2.2, INK),
    "rice": _path("M12 38h56v18q0 13-13 13H25q-13 0-13-13z", "#fff") + _path("M12 38q0-17 28-17t28 17z", STEEL) + _path("M34 21v-5h12v5")
    + '<rect x="28" y="47" width="24" height="13" rx="4" fill="' + GREEN + '" ' + LINE + "/>" + _dots([(40, 53.5)], 2.6, "#fff"),
    "noodles": _path("M8 40h64q-2 29-32 29T8 40z", "#fff") + _stroke("M24 40V20M32 40V17M40 40V15M48 40V17", "#EDC35F", 5)
    + _path("M10 24 72 10M10 30 72 19"),
    "season": _path("M60 10 42 42") + _path("M16 42h34q0 20-17 20T16 42z", "#fff") + _stroke("M20 47h26", "#C98A4B", 5)
    + _dots([(60, 44), (66, 52), (59, 58), (67, 64), (57, 69)], 2.6, INK),
    "greens": _path("M40 70Q12 68 11 46q-6-10 5-16 1-13 14-12 9-10 20-1 13-2 15 11 11 6 5 17-1 23-30 25z", LEAF)
    + _stroke("M40 68V34M40 54 26 40M40 50l14-14", "#fff", 4),
    "chill": '<rect x="18" y="8" width="44" height="62" rx="6" fill="#fff" ' + LINE + "/>" + _path("M18 30h44M26 16v7M26 38v11")
    + _stroke("M45 42v18M37 46l16 10M53 46 37 56", "#5FA8C4", 3.4),
    "serve": _STEAM + _path("M18 36q4-10 13-7 9-9 18 0 10-2 13 7z", MEAT) + _path("M8 36h64q-2 32-32 32T8 36z", GREEN) + _path("M8 36h64"),
}

# ---------- cover dishes, drawn around 0,0 inside a circle of radius 86 ----------


def _at(x, y, turn, body, size=1):
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({size})">{body}</g>'


def _scallions(points):
    return _dots(points, 5, "none", 'stroke="#5E9E3E" stroke-width="3.4"')


def _chili(points):
    return "".join(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="3.6" transform="rotate({r} {x} {y})" fill="{RED}"/>' for x, y, r in points)


_RIB = (f'<path d="M-46-15Q-10-27 32-15 42 0 32 15-10 25-46 15-54 0-46-15z" fill="{CRUST}"/>'
        '<path d="M-38-8Q-8-17 24-8" stroke="#C07458" stroke-width="5" fill="none" stroke-linecap="round"/>'
        f'<path d="M32-9h17a7.500 7.500 0 1 1 6 9 7.500 7.500 0 1 1-6 9H32z" fill="{BONE}"/>')
_GARLIC = ('<path d="M0-24q6 10 18 14 12 6 8 20-4 14-26 14T-26 10q-4-14 8-20Q-6-14 0-24z" fill="#F7F1E6" stroke="#D9CBB2" stroke-width="2"/>'
           '<path d="M0-20v42M-10-10q-6 16-2 32M10-10q6 16 2 32" stroke="#D9CBB2" stroke-width="2" fill="none"/>')
_CHUNK = (f'<path d="M-22-10Q-12-22 8-18 26-14 24 4 20 20-2 20-26 18-26 4-26-4-22-10z" fill="{CRUST}"/>'
          '<path d="M-14-8Q-2-15 12-9" stroke="#C07458" stroke-width="5" fill="none" stroke-linecap="round"/>')
_CARROT = '<circle r="14" fill="#E5803A"/><circle r="6" fill="#F0A25F"/>'
_RADISH = '<path d="M-22 6A22 22 0 0 1 22 6z" fill="#FBF6E9" stroke="#E2D6B8" stroke-width="2"/>'
_EGG = '<ellipse rx="24" ry="20" fill="#FFFDF6" stroke="#E6DCC2" stroke-width="2"/><circle r="11" fill="#F0A52B"/>'
_SLICE = (f'<path d="M-32-9Q0-22 32-9 36 4 28 12 0 2-28 12-36 4-32-9z" fill="{CRUST}"/>'
          '<path d="M-24-5Q0-14 24-5" stroke="#D79A80" stroke-width="4" fill="none" stroke-linecap="round"/>')
_LEAFY = (f'<path d="M-28 4q-6-20 12-24 8-14 22-4 20-2 20 16 10 14-6 24-10 14-24 8-20 2-24-20z" fill="{LEAF}"/>'
          '<path d="M-14 12Q0 2 14-10M-6-10Q0 0-2 14M4 14q4-8 14-8" stroke="#E9F6DD" stroke-width="4" fill="none" stroke-linecap="round"/>')
_LEMON = '<circle r="17" fill="#F5CF4B"/><circle r="13" fill="#FBEFAE"/><path d="M0-12V12M-10-6 10 6M10-6-10 6" stroke="#F5CF4B" stroke-width="2.4"/>'


_SHRIMP = (_path("M-16-10Q8-26 20-6 26 14 4 22", "none", 'stroke="#E9785A" stroke-width="15" stroke-linecap="round"')
           + _path("M-6-19-2-10M9-18 6-8M20-8 11-3M20 8 12 5", "none", 'stroke="#FBD3C2" stroke-width="3" stroke-linecap="round"')
           + _path("M4 22-8 16M4 22-6 28", "none", 'stroke="#C9502F" stroke-width="6" stroke-linecap="round"'))


def _strips(rows, color, width=11):
    return "".join(_stroke(f"M{x} {y}q{dx / 2} {dy / 2 - 9} {dx} {dy}", color, width) for x, y, dx, dy in rows)


COVERS = {
    "ribs": ("#B9793C", '<circle cx="-28" cy="-30" r="58" fill="#C88B4C" opacity=".6"/>'
             + _at(-16, -40, -14, _RIB) + _at(-22, 4, 8, _RIB) + _at(0, 44, -10, _RIB)
             + _dots([(-58, -54), (72, 14), (-54, 36), (46, 62), (26, -64), (-32, 70)], 3.2, "#2B1A10")
             + _chili([(64, -10, 30), (-70, 10, -40), (8, -72, 10)]) + _at(56, -50, 0, _GARLIC, .9)),
    "soup": ("#E7BE7C", '<circle cx="-20" cy="-26" r="60" fill="#F0D09A" opacity=".7"/>'
             + _at(-34, -30, -10, _CHUNK, 1.1) + _at(30, -38, 24, _RADISH, 1.15) + _at(40, 14, 10, _CHUNK, 1.05)
             + _at(-46, 22, -30, _RADISH, 1.1) + _at(-6, 44, 0, _CHUNK, 1.1) + _at(-2, -2, 0, _CARROT) + _at(44, 52, 0, _CARROT, .9) + _at(-8, -64, 0, _CARROT, .85)
             + _scallions([(-62, -12), (12, -26), (18, 24), (-30, 62), (66, -22), (-20, 14)])),
    "stirfry": ("#FBFAF5", '<circle r="70" fill="#E9C39A" opacity=".55"/>'
                + _strips([(-56, -8, 40, -16), (-20, -44, 44, 6), (8, 10, 46, -10), (-46, 34, 46, 8), (4, 46, 40, -12), (-30, 8, 38, 10)], CRUST, 15)
                + _strips([(-50, -30, 34, -8), (18, -22, 38, 8), (-24, 28, 36, -4), (24, 30, 30, 10), (-60, 14, 26, 8)], "#5E9E3E")
                + _strips([(-16, -22, 34, 8), (30, -4, 28, 14), (-40, 50, 30, 4), (-4, -58, 26, 6), (-6, 14, 26, 14)], RED)),
    "noodles": ("#C98A4B", "".join(_stroke(f"M{-78 + i * 3} {-46 + i * 13}q26 {-22 + i * 2} 54 0t54 0 44 {-4 + i}", "#F4D27C" if i % 2 else "#EBC062", 9) for i in range(9))
                + _at(40, -38, 14, _EGG, 1.15) + _at(-38, 34, -16, _SLICE, 1.05) + _at(-20, 50, -10, _SLICE, 1.05)
                + _at(-44, -40, 0, _LEAFY, .85) + _scallions([(8, 10), (24, 24), (40, 12), (28, 44), (50, 34), (4, -14)])),
    "pasta": ("#FBFAF5", '<circle r="72" fill="#E8956B" opacity=".45"/>'
              + "".join(f'<ellipse rx="{r}" ry="{r * .86:.0f}" transform="rotate({r * 5} 0 0)" fill="none" stroke="{c}" stroke-width="8"/>' for r, c in [(64, "#EBC062"), (55, "#F4D27C"), (46, "#EBC062"), (37, "#F4D27C"), (28, "#EBC062"), (19, "#F4D27C"), (9, "#EBC062")])
              + _at(-34, -28, -20, _SHRIMP, 1.1) + _at(36, -18, 60, _SHRIMP, 1.1) + _at(-4, 40, 150, _SHRIMP, 1.1)
              + "".join(_at(x, y, r, '<path d="M-14 0Q0-13 14 0 0 13-14 0z" fill="#3F8F4A"/><path d="M-10 0H10" stroke="#A9D9A0" stroke-width="2"/>') for x, y, r in [(2, -6, 30), (14, 8, -50), (-38, 22, 10)])
              + _dots([(-8, -54), (52, 30), (-56, 0), (24, -50)], 6, RED)),
    "rice": ("#FBFAF5", '<circle r="70" fill="#fff" stroke="#E9E2D0" stroke-width="3"/>'
             + "".join(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="3" transform="rotate({(x * 7 + y * 3) % 180} {x} {y})" fill="#EFE7D3"/>' for x in range(-54, 60, 18) for y in range(-52, 58, 15) if x * x + y * y < 3700)
             + _at(-26, -34, -18, _SLICE, 1.1) + _at(-32, -10, -14, _SLICE, 1.1) + _at(-28, 15, -10, _SLICE, 1.1)
             + _at(34, -26, 0, _EGG, 1.1) + _at(34, 28, 20, _LEAFY, .95) + _scallions([(-10, 44), (-26, 42), (4, 52), (2, 2)])),
    "fish": ("#FBFAF5", '<ellipse cy="6" rx="82" ry="44" fill="#EAD0A2" opacity=".6"/>'
             '<path d="M-74 0Q-46-36 0-32 36-30 56-6L80-26Q74 0 82 24L56 8Q34 34-4 34-48 32-74 0z" fill="#B9C6C4" stroke="#7F918E" stroke-width="2.500"/>'
             '<path d="M-52-6Q-14-22 40-6" stroke="#E4ECEA" stroke-width="6" fill="none" stroke-linecap="round"/>'
             '<path d="M-44-16q9 16 0 34M-20-24q8 24-2 50M6-26q8 26-2 52M30-20q6 20-2 40" stroke="#7F918E" stroke-width="3" fill="none"/>'
             f'<circle cx="-58" cy="-4" r="4.500" fill="{INK}"/>'
             + _strips([(-26, -6, 30, 4), (2, 4, 30, -8), (-12, 14, 28, 2)], "#5E9E3E", 6) + _strips([(-10, -12, 24, 8), (14, 12, 22, -6)], RED, 5)
             + _at(-30, 58, 0, _LEMON) + _at(8, 62, 0, _LEMON, .9) + _scallions([(40, 52), (-52, -44), (30, -52), (-8, -56)])),
    "roast": ("#FBFAF5", "".join(_at(x, y, r, f'<path d="M-40-14Q-18-30 16-24 44-18 42 4 36 24 4 24-38 24-44 6-46-6-40-14z" fill="{CRUST}"/>'
                                          '<path d="M-28-12-14 14M-8-18 8 16M14-18 28 8" stroke="#6B2F20" stroke-width="5" stroke-linecap="round"/>', 1.05) for x, y, r in [(-22, -36, -12), (20, 4, 8), (-26, 40, -8)])
              + _at(50, -44, 0, _LEMON, 1.1) + _at(52, 50, 0, _LEAFY, .75) + _dots([(-64, 4), (-58, 14), (22, 56), (10, 66), (62, 4)], 6, "#E5803A")),
    "greens": ("#FBFAF5", _at(-30, -30, -20, _LEAFY, 1.35) + _at(34, -26, 40, _LEAFY, 1.3) + _at(-34, 32, 100, _LEAFY, 1.3) + _at(30, 36, 190, _LEAFY, 1.35) + _at(0, 2, 60, _LEAFY, 1.2)
               + _stroke("M-46 48q40 26 92-6", "#5A2E17", 9) + _dots([(-20, -8), (14, 12), (-6, 30), (24, -34), (-44, 2), (6, -46)], 4, "#F7F1E6")),
}


def icon(name, size=76):
    return f'<svg viewBox="0 0 80 80" width="{size}" height="{size}">{ICONS[name]}</svg>'


def cover(names):
    """One large dish, with up to two side dishes on small plates."""
    main, *sides = names
    x = 150 if sides else 176

    def plate(name, cx, cy, scale):
        base, body = COVERS[name]
        clip = f"clip-{cx}-{cy}"
        return (f'<g transform="translate({cx} {cy}) scale({scale})"><clipPath id="{clip}"><circle r="86"/></clipPath>'
                f'<circle r="108" fill="#fff"/><circle r="99" fill="none" stroke="{GREEN}" stroke-width="{5 if scale == 1 else 8}"/>'
                f'<circle r="86" fill="{base}"/><g clip-path="url(#{clip})">{body}</g></g>')

    spots = [(300, 156)] if len(sides) == 1 else [(296, 62), (300, 172)]
    return ('<svg viewBox="0 0 352 236" class="hero">' + plate(main, x, 122, 1)
            + "".join(plate(name, cx, cy, .46) for name, (cx, cy) in zip(sides, spots)) + "</svg>")

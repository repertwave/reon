"""HTML features for REON (Repertwave Epoch Observation Network).

Copied unchanged from the Repertwave analyzer, so the model sees the same numbers as in training.
Only the HTML of a single page is used: no screenshot, no network access.
Comments are partly German, as in the original code.
"""

from __future__ import annotations

import datetime
import math
import re

from selectolax.lexbor import LexborHTMLParser as HTMLParser

MAX_HTML = 600_000  # same limit as in training
VERY_OLD = 45  # ab hier "sehr alt"
OLD = 20  # ab hier "eher alt"
_FIXED_ABS = re.compile(
    r"position\s{0,3}:\s{0,3}absolute[^\"';}]{0,80}?(?:left|top)\s{0,3}:\s{0,3}\d+px", re.I
)
_FLEX = re.compile(r"display\s{0,3}:\s{0,3}(?:inline-)?(?:flex|grid)", re.I)
_WEBFONT = re.compile(r"@font-face|fonts\.(?:googleapis|bunny)\.|use\.typekit|\.woff2", re.I)
_GIF = re.compile(r"<img\b[^>]{0,300}?\.gif\b", re.I)
MIN_LAYOUT_TABLES = 3
MIN_STYLE_ATTRS = 3
MIN_ABS = 10
MIN_GIF_SHARE = 0.3
MIN_SEMANTIC = 3


_DOCTYPE = re.compile(r"<!doctype\s+([^>]*)>", re.IGNORECASE)


def doctype_kind(html: str) -> str | None:
    """Liefert ``html5``, ``xhtml``, ``html4`` oder None, wenn kein Doctype vorhanden ist."""
    position = len(html) - len(html.lstrip())
    while html.startswith("<!--", position):  # Bewusst ohne Regex: Sie hing an Kommentarketten.
        end = html.find("-->", position)
        if end < 0:
            return None
        position = end + 3
        while position < len(html) and html[position].isspace():
            position += 1
    match = _DOCTYPE.match(html, position)
    if match is None:
        return None
    value = match.group(1).lower()
    if "xhtml" in value:
        return "xhtml"
    return "html4" if "html 4" in value or "html 3" in value else "html5"


def design_age(html: str) -> tuple[int, list[str]]:
    """Punkte von 0 (modern) bis 100 (sehr alt) und die Gründe in Worten."""
    html = html[:MAX_HTML]
    tree = HTMLParser(html)
    low = html.lower()
    reasons: list[str] = []
    points = 0

    def old(value: int, reason: str) -> None:
        nonlocal points
        points += value
        reasons.append(reason)

    if tree.css_first('meta[name="viewport"]') is None:
        old(35, "keine Ansicht fürs Handy")
    if doctype_kind(html) != "html5":
        old(15, "veraltetes HTML")
    if tree.css_first("frameset, frame"):
        old(15, "Frames")
    if tree.css_first("table table") or len(tree.css("table")) >= MIN_LAYOUT_TABLES:
        old(15, "Tabellen als Seitenraster")
    attrs = len(tree.css("font, center, [bgcolor], [background], [align]"))
    if attrs >= MIN_STYLE_ATTRS:
        old(10, "Farben und Schriften direkt im HTML")
    if "mm_swapimage" in low or "mm_preloadimages" in low or "instancebegin" in low:
        old(10, "Dreamweaver-Vorlage mit Bildmenü")
    if len(_FIXED_ABS.findall(html)) >= MIN_ABS:
        old(10, "pixelgenau platzierte Elemente")
    images = len(tree.css("img"))
    if images >= MIN_LAYOUT_TABLES and len(_GIF.findall(html)) / images >= MIN_GIF_SHARE:
        old(5, "viele GIF-Grafiken")
    if "comic sans" in low:
        old(5, "Comic Sans")

    modern = (
        (10, len(tree.css("header, nav, main, section, footer, article")) >= MIN_SEMANTIC),
        (10, tree.css_first("img[srcset], picture, source[srcset]") is not None),
        (5, bool(_FLEX.search(html))),
        (5, "@media" in low),
        (5, tree.css_first("svg") is not None),
        (5, "var(--" in low),
        (5, tree.css_first('img[loading="lazy"]') is not None),
        (5, bool(_WEBFONT.search(html))),
    )
    points -= sum(value for value, present in modern if present)
    return max(0, min(100, points)), reasons if points >= OLD else []


# Zählt, wie oft etwas im Quelltext vorkommt (je 10 KB, logarithmisch).
_PATTERNS = {
    "table": r"<table\b", "td": r"<td\b", "font": r"<font\b", "center": r"<center\b",
    "style_attr": r"\sstyle=", "br": r"<br\b", "nbsp": r"&nbsp;", "gif": r"\.gif\b",
    "marquee": r"<marquee", "iframe": r"<iframe\b", "div": r"<div\b",
    "section": r"<section\b", "header": r"<header\b", "nav": r"<nav\b", "footer": r"<footer\b",
    "main": r"<main\b", "article": r"<article\b", "svg": r"<svg\b", "srcset": r"srcset=",
    "picture": r"<picture\b", "lazy": r"loading=[\"']?lazy", "button": r"<button\b",
    "flex": r"display\s*:\s*(?:inline-)?flex", "grid": r"display\s*:\s*grid",
    "cssvar": r"var\(--", "media": r"@media", "webp": r"\.(?:webp|avif)\b",
    "woff2": r"\.woff2\b", "woff": r"\.woff\b", "fontface": r"@font-face",
    "gfonts": r"fonts\.(?:googleapis|gstatic|bunny)", "elementor": r"elementor",
    "wpblock": r"wp-block-", "divi": r"et_pb_", "wpbakery": r"vc_row|wpb_",
    "tw": r"\b(?:md|lg|sm|xl):[a-z]", "twspace": r"\b(?:px|py|mx|my|gap|space-y)-\d",
    "twcolor": r"\b(?:bg|text)-(?:slate|gray|zinc|neutral|indigo|violet|purple|primary)-\d",
    "jquery": r"jquery", "bootstrap": r"bootstrap", "hex": r"#[0-9a-f]{6}\b",
    "textcenter": r"text-align\s*:\s*center", "bold": r"<b>|<strong\b",
    "inter": r"['\"]Inter['\" ,]|family=Inter\b", "gradient": r"linear-gradient",
    "radialgrad": r"radial-gradient", "emoji": r"[\U0001F300-\U0001FAFF✅✨]",
    "lucide": r"lucide", "radix": r"data-radix|radix-", "shadcn": r"shadcn",
    "lovable": r"lovable|gptengineer", "framer": r"framer", "webflow": r"webflow",
    "hostinger": r"hostinger|zyro", "durable": r"durable\.co", "wix": r"wix(?:static)?\.com",
    "jimdo": r"jimdo", "squarespace": r"squarespace", "duda": r"dudaone|multiscreensite",
    "animate": r"data-aos|aos-|animate__|\bwow\b|data-animation", "slider":
    r"slick|swiper|revslider|rev_slider|owl-carousel|flexslider|nivo", "abs":
    r"position\s*:\s*absolute", "spacer": r"spacer\.gif|clear\.gif|blank\.gif",
    "flash": r"\.swf\b", "mmswap": r"mm_swapimage|mm_preloadimages", "comic": r"comic sans",
    "oldfont": r"verdana|tahoma|times new roman|arial black|ms sans", "arial": r"\barial\b",
    "clamp": r"clamp\(", "rem": r"\d(?:\.\d+)?rem\b", "backdrop": r"backdrop-filter",
    "radius": r"border-radius", "shadow": r"box-shadow", "transition": r"transition\s*:",
    "aspect": r"aspect-ratio", "objfit": r"object-fit", "uppercase": r"text-transform\s*:\s*up",
    "letterspacing": r"letter-spacing", "lineheight": r"line-height", "video": r"<video\b",
    "module": r"type=[\"']module", "root": r"id=[\"'](?:root|app|__next|__nuxt)[\"']",
    "nextdata": r"__next|_next/static", "astro": r"astro-", "nuxt": r"__nuxt|_nuxt/",
    "react": r"data-reactroot|react", "vue": r"data-v-[0-9a-f]",
    "counter": r"counter|zähler|besucher",
    "guestbook": r"gästebuch|gaestebuch|guestbook", "lorem": r"lorem ipsum|dolor sit amet",
    "hover": r":hover", "onmouseover": r"onmouseover",
    "bgimage": r"background(?:-image)?\s*:\s*url",
    "bgcolor": r"bgcolor=", "align": r"\salign=", "valign": r"valign=",
    "width_attr": r"\swidth=\"\d",
    "border_attr": r"\sborder=\"?[1-9]", "cellpadding": r"cellpadding|cellspacing",
    "imgmap": r"<map\b|usemap=", "hr": r"<hr\b", "underline": r"<u>", "javascript_void":
    r"javascript:", "ul": r"<ul\b", "h1": r"<h1\b", "h2": r"<h2\b", "h3": r"<h3\b",
    "pdf": r"\.pdf\b", "phpfile": r"\.(?:php|asp|aspx|cfm)\b", "htmfile": r"\.html?\"",
    "cdnimg": r"cdn|cloudinary|imgix", "webcomp": r"<[a-z]+-[a-z]+[\s>]",
    "fontawesome": r"font-?awesome|fa-[a-z]", "iconfont": r"icon-|icons?\.(?:woff|svg)",
    "glass": r"blur\(", "rounded": r"rounded-(?:xl|2xl|3xl|full)", "sticky": r"sticky",
    "cta": (
        r"jetzt (?:anfragen|starten|kontakt|termin|loslegen)"
        r"|kostenlos(?:e|es)? (?:erst|beratung)"
    ),
    "vite": r"/assets/index-[\w-]+\.(?:js|css)", "empty_root": r"<div id=[\"']root[\"']>\s*</div>",
    "twgrad": r"bg-gradient-to-|\bfrom-[a-z]+-\d00\b", "blur_tw": r"backdrop-blur",
    "shadow_tw": r"\bshadow-(?:lg|xl|2xl)\b", "sparkle": r"✨|sparkles",
    "ki_hero": r"(?:wir|ihr) (?:partner|experte|spezialist) für|maßgeschneiderte lösungen|"
    r"bringen ihr|auf das nächste level|nächste(?:n)? level|innovative lösungen|ihr erfolg",
    # Runde 3 (30.12.2026): moderne Bausteine, Baukasten-Kennungen, typische Werbesätze.
    "wplayout": r"is-layout-(?:flex|constrained|grid)", "wpcover": r"wp-block-cover",
    "wpgroup": r"wp-block-group", "econ": r"\be-con\b|\be-flex\b|\be-parent\b",
    "hero_vh": r"100vh|100svh|100dvh|\bh-screen\b|min-h-screen", "bigfont":
    r"font-size\s*:\s*(?:[4-9]\d|1\d\d)px|\btext-[5-9]xl\b|font-size\s*:\s*clamp",
    "darkmode": r"prefers-color-scheme", "imgmodern": r"fetchpriority=|decoding=[\"']async",
    "preload": r"rel=[\"']preload", "preconnect": r"rel=[\"']preconnect",
    "framer2": r"data-framer|framerusercontent", "webflow2": r"\bw-nav\b|w-layout|webflow\.js",
    "lovable2": r"lovable-tagger|gptengineer\.js|lovable-uploads|lovable\.app",
    "horizons": r"horizons", "aibuild": r"readdy|base44|bolt\.new|v0\.dev|vercel\.app|durable",
    "cliptext": r"bg-clip-text|text-transparent|background-clip\s*:\s*text", "anim_tw":
    r"\banimate-(?:pulse|bounce|fade|spin|in)\b", "blob": r"\bblur-(?:2xl|3xl)\b|blur\(\d{2,}px",
    "tracking": r"tracking-(?:tight|tighter|wider)", "maxw": r"max-w-(?:[4-7]xl|screen)",
    "pill": r"rounded-full", "ki_copy2": r"nahtlos|ganzheitlich|ihre vision|erleben sie|"
    r"mit leidenschaft|qualität,? die überzeugt|state-of-the-art|transformier|revolutionär",
    "emoji_h": r"<h[1-3][^>]*>[^<]{0,80}[\U0001F300-\U0001FAFF☀-➿]",
    "revslider": r"revslider|rev_slider|rs-module", "swiper": r"swiper",
    "ogimage": r"og:image", "svgfav": r"rel=[\"'](?:icon|shortcut icon)[\"'][^>]*\.svg",
    "marquee_tw": r"animate-marquee|marquee", "stats": r"\d+\+\s*(?:kunden|projekte|jahre)",
    "testimonial": r"testimonial|kundenstimmen|das sagen", "faq": r"\bfaq\b|häufige fragen",
}  # fmt: skip
_COMPILED = {key: re.compile(rx, re.I) for key, rx in _PATTERNS.items()}
_YEAR = re.compile(r"(?:©|&copy;|copyright)\D{0,20}((?:19|20)\d\d)", re.I)
_TAG_SKIP = re.compile(r"\d")  # Versionsnummern und Jahreszahlen nie als Merkmal


def html_features(html: str, year: int | None = None) -> dict[str, float]:
    """Merkmale aus dem Quelltext der Startseite (ohne Bild)."""
    year = year or datetime.date.today().year
    html = (html or "")[:MAX_HTML]
    kb = max(len(html) / 1000, 1.0)
    f: dict[str, float] = {}
    for key, rx in _COMPILED.items():
        n = len(rx.findall(html))
        f["n_" + key] = math.log1p(n * 10 / kb)
        f["has_" + key] = float(n > 0)
    f["size"] = math.log1p(kb)
    tree = HTMLParser(html)
    for node in tree.css("script, style, noscript, svg"):
        node.decompose()
    body = tree.body
    text = body.text(separator=" ") if body is not None else ""
    words = text.split()
    f["words"] = math.log1p(len(words))
    f["few_words"] = float(len(words) < 80)
    f["text_share"] = min(len(" ".join(words)) / (kb * 1000), 1.0) * 5
    f["long_words"] = float(len(words) > 1500)
    f["imgs"] = math.log1p(len(tree.css("img")))
    f["links"] = math.log1p(len(tree.css("a[href]")))
    f["classes"] = math.log1p(len(html.split('class="')) * 10 / kb)
    caps = sum(1 for w in words if len(w) > 3 and w.isupper())
    f["caps_share"] = min(caps / max(len(words), 1) * 10, 1.0)
    excl = text.count("!")
    f["exclaim"] = math.log1p(excl * 100 / max(len(words), 1))
    f["html5"] = float(doctype_kind(html) == "html5")
    f["no_doctype"] = float(doctype_kind(html) is None)
    low = html.lower()
    f["viewport"] = float('name="viewport"' in low or "name='viewport'" in low)
    f["nested_table"] = float(tree.css_first("table table") is not None)
    f["frames"] = float(tree.css_first("frameset, frame") is not None)
    years = [int(y) for y in _YEAR.findall(html) if 1995 <= int(y) <= year + 1]
    age = year - max(years) if years else 0
    f["copy_age"] = min(age, 20) / 10
    f["copy_old"] = float(age >= 3)
    f["copy_very_old"] = float(age >= 8)
    f["copy_none"] = float(not years)
    points, _ = design_age(html)
    f["design_pts"] = points / 50
    f["design_old"] = float(points >= 20)
    f.update(_named(html))
    return f


_THEME = re.compile(r"wp-content/themes/([a-z0-9_-]{3,40})/", re.I)
_GFONT = re.compile(r"family=([A-Za-z][A-Za-z+ ]{1,30})", re.I)
_FFAM = re.compile(r"font-family\s*:\s*['\"]?([A-Za-z][A-Za-z ]{1,30})", re.I)
_GEN = re.compile(
    r"<meta[^>]+name=[\"']generator[\"'][^>]+content=[\"']([A-Za-z][A-Za-z .-]{1,30})", re.I
)


def _named(html: str) -> dict[str, float]:
    """Namen von Theme, Schriften und Generator als Ja/Nein-Merkmale (ohne Ziffern)."""
    out: dict[str, float] = {}

    def put(prefix: str, name: str) -> None:
        name = re.sub(r"[^a-z]+", "-", name.lower()).strip("-")
        if name and not _TAG_SKIP.search(name):
            out[prefix + name[:30]] = 1.0

    for match in set(_THEME.findall(html)[:5]):
        put("th_", match)
    for match in set(_GFONT.findall(html)[:8]) | set(_FFAM.findall(html)[:12]):
        put("ff_", match.replace("+", " ").strip())
    for match in _GEN.findall(html)[:2]:
        put("gen_", match.split()[0])
    return out

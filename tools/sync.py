#!/usr/bin/env python3
"""Keeps the parts every page shares in step: run it after any change here.

    python3 tools/sync.py

Each page (ru at the root, en in en/) keeps only its own <main> and
scripts. This script rewrites, in every page:

- <head>: title, description, canonical and language links, preview tags,
  the app's description for search engines (home and download pages);
- the header between <!-- site:header --> and <!-- /site:header -->;
- the footer between <!-- site:footer --> and <!-- /site:footer -->;
- every <span data-version>…</span>, to VERSION;
- the visit counter (LIVEINTERNET), when it is on.

The header and footer are plain HTML in the page, so search engines that
run no scripts still see them and their links.

On a release: change VERSION, add a line to news.html and en/news.html,
run this script, commit.
"""

import json
import re
from pathlib import Path

VERSION = "0.2.15"
SITE = "https://egorplays1.github.io/betone-site/"
ROOT = Path(__file__).resolve().parent.parent
RELEASES = f"https://github.com/EgorPlays1/betone-site/releases/download/v{VERSION}/"
# Visits, counted by LiveInternet's invisible counter (GoatCounter is
# blocked in Russia). Stats: liveinternet.ru/stat/egorplays1.github.io/.
# False = no counter.
LIVEINTERNET = True

PAGES = ["index", "features", "download", "news", "privacy"]

LANGS = {
    "ru": {
        "dir": "",
        "locale": "ru_RU",
        "tabs": {"index": "Главная", "features": "Возможности", "download": "Скачать", "news": "Что нового"},
        "other": ("en", "EN", "English"),
        "privacy": "Конфиденциальность",
        "copyright": "© 2026 Егор Ткаченко",
        "pages": {
            "index": (
                "Betone — музыкальный плеер для Android, Windows и macOS без рекламы",
                "Betone — бесплатный музыкальный плеер для файлов из ваших папок: FLAC, MP3, APE, DSD и другие форматы, вывод бит-в-бит, эквалайзер с импортом AutoEQ. Android, Windows и macOS, без рекламы и регистрации.",
            ),
            "features": (
                "Возможности Betone: FLAC, бит-в-бит, эквалайзер с AutoEQ",
                "Что умеет музыкальный плеер Betone: папки вместо медиатеки, сетевые диски и CUE, вывод бит-в-бит на Android, Windows и macOS, параметрический эквалайзер с кривыми AutoEQ, почти все аудиоформаты.",
            ),
            "download": (
                "Скачать Betone — бесплатный музыкальный плеер для Android, Windows и macOS",
                "Скачать Betone бесплатно: APK для Android, приложение для Windows 10 и 11 и для Mac на Apple Silicon. Без рекламы и регистрации.",
            ),
            "news": ("Что нового в Betone — список изменений", "Список изменений музыкального плеера Betone по версиям."),
            "privacy": ("Конфиденциальность — Betone", "Политика конфиденциальности Betone: плеер ничего не собирает и ничего о вас не отправляет."),
        },
    },
    "en": {
        "dir": "en/",
        "locale": "en_US",
        "tabs": {"index": "Home", "features": "Features", "download": "Download", "news": "What's new"},
        "other": ("ru", "RU", "Русский"),
        "privacy": "Privacy",
        "copyright": "© 2026 Egor Tkachenko",
        "pages": {
            "index": (
                "Betone — ad-free music player for Android, Windows and macOS",
                "Betone is a free music player for the files in your own folders: FLAC, MP3, APE, DSD and more, bit-perfect output, an equaliser that imports AutoEQ curves. Android, Windows and macOS, no ads, no account.",
            ),
            "features": (
                "Betone features: FLAC, bit-perfect output, AutoEQ equaliser",
                "What the Betone music player does: folders instead of a library, network drives and CUE sheets, bit-perfect output on Android, Windows and macOS, a parametric equaliser with AutoEQ curves, almost every audio format.",
            ),
            "download": (
                "Download Betone — free music player for Android, Windows and macOS",
                "Download Betone for free: an APK for Android, an app for Windows 10 and 11 and for Apple Silicon Macs. No ads, no sign-up.",
            ),
            "news": ("What's new in Betone — changelog", "Changes to the Betone music player, version by version."),
            "privacy": ("Privacy — Betone", "Betone's privacy policy: the player collects nothing and sends nothing about you."),
        },
    },
}


def url(lang, page):
    return SITE + LANGS[lang]["dir"] + ("" if page == "index" else page + ".html")


def app_data(lang):
    """What search engines may show about the app itself."""
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Betone",
        "description": LANGS[lang]["pages"]["index"][1],
        "applicationCategory": "MultimediaApplication",
        "applicationSubCategory": "Music player",
        "operatingSystem": "Android 8.0+, Windows 10, Windows 11, macOS 11+",
        "softwareVersion": VERSION,
        "url": url(lang, "index"),
        "downloadUrl": url(lang, "download"),
        "screenshot": [SITE + "img/" + ("en/" if lang == "en" else "") + name for name in ("desktop.png", "phone-playing.png")],
        "image": SITE + "img/logo.png",
        "inLanguage": ["ru", "en"],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "RUB"},
        "author": {"@type": "Person", "name": "Egor Tkachenko"},
    }


def head(lang, page):
    title, description = LANGS[lang]["pages"][page]
    up = "../" if LANGS[lang]["dir"] else ""
    image = SITE + "img/" + ("en/" if lang == "en" else "") + "desktop.png"
    lines = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{title}</title>",
    ]
    if lang == "ru" and page == "index":
        lines.append('<meta name="google-site-verification" content="V1dtTBR21lkIe-2lEaIhWQbrCSoqhCtMHqXoDgukC3o">')
    lines += [
        f'<meta name="description" content="{description}">',
        f'<link rel="canonical" href="{url(lang, page)}">',
        f'<link rel="alternate" hreflang="ru" href="{url("ru", page)}">',
        f'<link rel="alternate" hreflang="en" href="{url("en", page)}">',
        f'<link rel="alternate" hreflang="x-default" href="{url("en", page)}">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{description}">',
        f'<meta property="og:url" content="{url(lang, page)}">',
        f'<meta property="og:image" content="{image}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:locale" content="{LANGS[lang]["locale"]}">',
        f'<link rel="icon" href="{up}img/logo.png">',
        f'<link rel="stylesheet" href="{up}style.css">',
    ]
    if page in ("index", "download"):
        lines.append('<script type="application/ld+json">' + json.dumps(app_data(lang), ensure_ascii=False) + "</script>")
    if LIVEINTERNET:
        # LiveInternet's own invisible counter: one image request per page.
        # A press on a Download button counts too, as a visit to
        # download/mac, download/windows or download/android: the files
        # themselves live on GitHub, out of the counter's sight.
        lines.append(
            "<script>(function(d){"
            'function hit(u,h){new Image().src="https://counter.yadro.ru/hit?r"+escape(d.referrer)'
            '+((typeof(screen)=="undefined")?"":";s"+screen.width+"*"+screen.height+"*"+(screen.colorDepth?screen.colorDepth:screen.pixelDepth))'
            '+";u"+escape(u)+";h"+escape(h.substring(0,150))+";"+Math.random()}'
            "hit(d.URL,d.title);"
            'd.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a)return;'
            'var m=a.href.match(/releases\\/(?:latest\\/download|download\\/v[0-9.]+)\\/Betone(?:-(mac|windows))?\\.(?:zip|apk)$/);if(!m)return;'
            'var p=m[1]||"android";hit("'+SITE+'download/"+p,"Download "+p)},true)'
            "})(document)</script>"
        )
    return "<head>\n" + "\n".join(lines) + "\n</head>"


def header(lang, page):
    l = LANGS[lang]
    up = "../" if l["dir"] else ""
    here = ' class="here"'
    tabs = "\n    ".join(
        f'<a{here if name == page else ""} href="{name}.html">{text}</a>' for name, text in l["tabs"].items()
    )
    other, label, full = l["other"]
    other_href = ("../" if l["dir"] else "en/") + f"{page}.html"
    return f"""<!-- site:header -->
<header><div class="page">
  <a class="mark" href="index.html"><img src="{up}img/logo.png" alt="Betone">Betone</a>
  <nav>
    {tabs}
  </nav>
  <a class="lang" href="{other_href}" hreflang="{other}" lang="{other}" title="{full}">{label}</a>
</div></header>
<div class="raster"></div>
<!-- /site:header -->"""


def footer(lang):
    l = LANGS[lang]
    return f"""<!-- site:footer -->
<footer><div class="page">
  <a href="privacy.html">{l["privacy"]}</a>
  <span>{l["copyright"]}</span>
</div></footer>
<!-- /site:footer -->"""


def sync(lang, page):
    path = ROOT / LANGS[lang]["dir"] / f"{page}.html"
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<head>.*?</head>", lambda _: head(lang, page), text, count=1, flags=re.S)
    text = re.sub(r"<!-- site:header -->.*?<!-- /site:header -->", lambda _: header(lang, page), text, count=1, flags=re.S)
    text = re.sub(r"<!-- site:footer -->.*?<!-- /site:footer -->", lambda _: footer(lang), text, count=1, flags=re.S)
    text = re.sub(r"<span data-version>[^<]*</span>", f"<span data-version>{VERSION}</span>", text)
    text = packages(text)
    path.write_text(text, encoding="utf-8")


# The packages carry the version in their names (Betone-0.2.15.apk,
# Betone-0.2.15-mac.zip): every link to one, and its file name in the page
# (button text, the home page's script), points at this version's release.
PACKAGE = r"Betone(?:-\d+(?:\.\d+)+)?(\.apk|-mac\.zip|-windows\.zip)"


def packages(text):
    text = re.sub(r"https://github\.com/EgorPlays1/betone-site/releases/(?:latest/download|download/v[\d.]+)/",
                  f"https://github.com/EgorPlays1/betone-site/releases/download/v{VERSION}/", text)
    return re.sub(PACKAGE, lambda m: f"Betone-{VERSION}{m.group(1)}", text)


def sitemap():
    rows = []
    for lang in LANGS:
        for page in PAGES:
            alts = "".join(
                f'\n    <xhtml:link rel="alternate" hreflang="{other}" href="{url(other, page)}"/>' for other in LANGS
            )
            rows.append(f"  <url>\n    <loc>{url(lang, page)}</loc>{alts}\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows)
        + "\n</urlset>\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    for lang in LANGS:
        for page in PAGES:
            sync(lang, page)
    sitemap()
    print(f"synced {len(LANGS) * len(PAGES)} pages, version {VERSION}")

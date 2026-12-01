# betone-site

The site of Betone: https://egorplays1.github.io/betone-site/ (GitHub Pages,
branch `main`, root). Russian pages are at the root, English ones in `en/`.

Each page keeps only its own `<main>` and scripts. The `<head>`, the header,
the footer, the version number and `sitemap.xml` come from
`tools/sync.py`: change them there and run

    python3 tools/sync.py

## A new version

1. Set `VERSION` in `tools/sync.py`.
2. Add a line to `news.html` and `en/news.html`.
3. Run `python3 tools/sync.py`, commit, push.

The download buttons point at `releases/latest/download/…`, so they need no
change.

## Not to delete

- `google3f6df7652a0b3e11.html` and the `google-site-verification` tag in
  `tools/sync.py`: Google Search Console checks them now and then.
- `privacy.html`: its address is in the RuStore listing.

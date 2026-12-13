# Brand and colours

Equipment Locker looks like a field supply store: olive drab, canvas and stencilled labels. The tagline is
**Store it. Find it.**

![Palette: field olive, warm cream, khaki sand, muted sky, signal red, deep charcoal](../assets/palette.svg)

## Palette
The page's colours are CSS variables at the top of `src/equipment_locker/web/app.css`.

| Name | Hex | Variable | Used for |
|---|---|---|---|
| Field olive | `#3B4F2F` | `--olive` | brand mark and wordmark, primary buttons, active view underline, hover borders |
| Warm cream | `#FAF6E8` | `--cream` | page background |
| Khaki sand | `#D8C29A` | `--sand` | borders and dividers |
| Muted sky | `#6BA7C6` | `--sky` | focus outline (tag pills use a lighter `#E1EEF5`) |
| Signal red | `#B4422C` | `--red` | text on pills for places that are gone or missing |
| Deep charcoal | `#1E221B` | `--ink` | text, toasts, backing for dark tool icons |

Supporting shades: `--muted` `#5C6152` (secondary text), `--olive-tint` `#E4E8D6`, `--sand-tint` `#F1E7D2` and
`--red-tint` `#F3DDD6` (pill backgrounds), `--white` `#FFFFFF` (cards and tables).

## Type
- **Barlow Condensed** (bold) for headings and the wordmark.
- **Exo 2** for body text.

Both are bundled in `src/equipment_locker/web/fonts/` under the SIL Open Font License, so the page needs no internet
connection.

## Tool pictures
A person's own picture comes first, then the tool's bundled icon. Tools with neither get one of ten square palette
gradients with their initials on top. The gradient is picked by a stable hash of the tool's code, so a tool keeps the
same one between scans.

<p>
<img src="../../src/equipment_locker/web/gradients/g01.svg" width="56" alt="gradient 1">
<img src="../../src/equipment_locker/web/gradients/g02.svg" width="56" alt="gradient 2">
<img src="../../src/equipment_locker/web/gradients/g03.svg" width="56" alt="gradient 3">
<img src="../../src/equipment_locker/web/gradients/g04.svg" width="56" alt="gradient 4">
<img src="../../src/equipment_locker/web/gradients/g05.svg" width="56" alt="gradient 5">
<img src="../../src/equipment_locker/web/gradients/g06.svg" width="56" alt="gradient 6">
<img src="../../src/equipment_locker/web/gradients/g07.svg" width="56" alt="gradient 7">
<img src="../../src/equipment_locker/web/gradients/g08.svg" width="56" alt="gradient 8">
<img src="../../src/equipment_locker/web/gradients/g09.svg" width="56" alt="gradient 9">
<img src="../../src/equipment_locker/web/gradients/g10.svg" width="56" alt="gradient 10">
</p>

Product names and logos are trademarks of their owners. They are shown only to identify the tools, and no endorsement
is implied. Sources are listed in `src/equipment_locker/web/icons/tools/SOURCES.md`.

## Kind tiles
Each item gets a small square with its kind's icon: a wrench for skills, a robot for agents, a plug for MCP servers,
and so on (`src/equipment_locker/web/icons/kinds/`). The square's colour is picked from the item's name, so neighbours
differ but never reshuffle. The colours are olive `#3B4F2F`, steel blue `#4E86A6`, signal red `#B4422C`, charcoal
`#2B3026`, moss `#6E7F4F`, deep sky `#2F6680` and rust `#9A5A3C`, plus brown `#8C7448`, which is always used for
folders.

## Topic icons
On full-size tiles the big glyph is a topic icon and the kind moves to a small ink badge in the corner. The icon is
picked from keywords in the item's name (worth 3) and description (worth 1): `sql-explainer` gets a database,
`github-pr` the GitHub mark, `docker-helper` the Docker whale. With no keyword match, a fixed pool of generic shapes
is used, chosen by a hash of the name, so an item keeps its icon between runs. The keywords live in
`src/equipment_locker/topics.json`; the 120 white outline icons come from [Tabler Icons](https://tabler.io/icons)
3.55.0 (MIT, `src/equipment_locker/web/icons/topics/`). Small tiles in tabs, headings and the table show the kind only.
An MCP server, plugin or extension named after a product (github, notion, gopls-lsp) shows that product's logo on a
plain tile instead, keeping the kind badge. The logos and the names they match are in
`src/equipment_locker/web/icons/brands/` and `src/equipment_locker/brands.json`.

## Art
| Piece | File | Where it appears |
|---|---|---|
| Supply shelves | `docs/assets/hero.webp` | README banner |
| Foot locker header | `docs/assets/wiki-header.svg` | top of the wiki Home page |
| Social preview | `docs/assets/social-preview.jpg` | link previews of the GitHub repo |
| Empty locker | drawn in the page | shelves before the first scan |

![Supply shelves: crates labelled skills, agents, MCP, plugins and more](../assets/hero.webp)

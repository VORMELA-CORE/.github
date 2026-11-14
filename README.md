# `.github` — Vormela Core organisation profile

This repository powers the public profile at **github.com/&lt;org&gt;**. GitHub renders
[`profile/README.md`](profile/README.md) on the organisation's overview page.

> **Make More Possible.** — every visual is generated from the official brand masters, in a dark and a light variant, and switches with the viewer's GitHub theme.

## Structure

```text
.
├── profile/
│   ├── README.md          ← the org profile GitHub displays
│   └── assets/            ← generated, animated SVGs (dark + light) and themed icons
├── scripts/
│   └── build_assets.py    ← single source for every visual. Edit this, never the SVGs
├── source/
│   ├── logo/              ← official logo masters, copied verbatim from the brand kit
│   ├── fonts/             ← Manrope WOFF2 (SIL OFL 1.1, licence included)
│   └── icons/             ← official 24×24 corporate icon set
└── preview.html           ← local preview of the profile in both themes
```

## Design concept

The profile reads like an architectural index. It combines a few ideas from Awwwards-recognised studio sites and runs them through the Vormela Core system:

| Idea | Where it came from | How Vormela Core uses it |
|---|---|---|
| Loader-as-typography row | Emotion Agency | The hero's baseline counts `000% → 100%` while "Possibility is expanding… please hold" resolves to "takes shape" |
| Index meta rows and ledgers | Signal-A, Obys *GRIDS* | Small-caps rows of `(01) · Label · (01 / 05)` and the numbered principles ledger |
| Parenthetical numbering, wide-set headlines | Creative Reference Library | `/Position`, `/Principles` and the other section headers |
| Format as content, giant cropped type | Obys *FORMAT* | The **MORE** band: tagline type cut by an Architectural Crop, with a jade lens moving across it |
| Ruled lists, bordered structure | Mecha | Tables, the services band and the ecosystem frame |

The brand's own motion signature, **Expansion**, connects them. Nested Frames draw outward from the mark in the hero and converge on the logo in the footer.

## Brand compliance

- **Logo:** master geometry is embedded unchanged. In the hero, the mark's three original blades slide in and settle into the exact approved artwork. Nothing is redrawn, recoloured or effected.
- **Palette:** Malachite, the website palette since 14 Nov 2026 (night #07110D, bone #F5F5EF, deep green #0E3B2E, jade #1E9E6A, jade bright #34C489, lime #C6F04E). Bright jade is the accent on dark; in light mode accent text uses jade text #0F6B45 for AA contrast. Logo masters in `source/logo/` are the Malachite masters from the website repo (`public/brand/logo/`).
- **Type:** Manrope only, embedded in each SVG as base64 WOFF2 so it renders on GitHub.
- **Motion:** each animation plays once and holds. The finished frame is the base CSS state, so `prefers-reduced-motion` shows the final composition straight away.
- **Claims:** no invented products, clients, metrics or contact details. Product slots read *Reserved* until a real product launches. Add a public email only after the mailbox exists.
- **Accessibility:** every image has a `<title>`, `<desc>` and full `alt` text. All principle and palette content is in the alt text.

## Rebuild

```bash
python3 scripts/build_assets.py          # writes profile/assets/*.svg
python3 -m http.server 8765              # then open:
#   http://127.0.0.1:8765/preview.html             (dark)
#   http://127.0.0.1:8765/preview.html?theme=light (light)
```

No dependencies beyond Python 3.9+.

## Publishing

1. Create a **public** repository named `.github` in the organisation.
2. Push this folder to its default branch.
3. Visit the organisation page. The profile appears automatically.

Optional: upload `Vormela-Core-Social-Media-Kit/07-github/repo-social-preview_brand_1280x640.png` under *Settings → Social preview*, and `org-avatar_500.png` as the organisation avatar.

## Pending founder approval

- Copy that is new in this profile: "What we are building, and what we will not become.", the principles-as-code block, and "Slots are reserved on purpose."
- The organisation handle. The README uses relative paths, so no handle is hard-coded.

# CPN-Themes

Design themes for **CPN Panel** (Settings > Design > Theme Store).

CPN Panel fetches the `main` branch tarball and lists folders under `themes/` that contain `theme.json`.

## Package layout

Each theme lives in `themes/<id>/`:

- `theme.json` (required): id, name, description, tokens, optional `background`
- `theme.css` (optional): extra panel CSS (same-origin asset urls only; no remote `url(http...)`)
- `animation` metadata (optional): declares an entitlement-gated motion layer delivered by the protected API
- `assets/` (recommended): self-hosted background images (`bg.webp`, `preview.webp`)

### Tokens

Accent colors, radius, density, and font scale applied as Custom Design.

### Background

Optional object applied panel-wide on Install/Apply:

| Field | Purpose |
| --- | --- |
| `color_mode` | Preferred `light` or `dark` when applying |
| `body` | CSS scrim / wash for `body` / `.panel-layout` (color or gradient overlay) |
| `sidebar` | CSS background for `.sidebar` |
| `image` | Relative path to a package image (e.g. `assets/bg.webp`) layered under the scrim |
| `preview_image` | Relative path for Theme Store card thumbnails |
| `surface` / `canvas` / `surface_soft` | Hex surface tokens |
| `ink` / `muted` / `hairline` | Hex text and border tokens |
| `preview` | Fallback CSS swatch when no `preview_image` is available |

Background colors/gradients must be hex colors or CSS gradients. External image hotlinks are rejected. Package images must live under `assets/` and use `.webp`, `.jpg`, `.jpeg`, `.png`, or `.svg`.

`theme.css` may reference package files with relative urls such as `url(assets/bg.webp)`. The panel rewrites those to authenticated same-origin asset routes when Apply runs.

### Paid animation layer

Seasonal packages remain complete static themes without a purchase. An optional `animation` object can declare:

- `css`: package CSS filename (`animation.css`)
- `grant_plugin`: existing Shop Grant product entitlement
- `label`: operator-facing animation name
- `purchase_url`: HTTPS product page used by the upgrade action
- `delivery`: `protected-api` for paid encrypted delivery

Paid `animation.css` files are intentionally not published in this open catalog. The API stores encrypted animation archives and returns only a short-lived, panel-instance-bound encrypted envelope after Shop Grants verification. The panel decrypts the archive in memory and installs the stylesheet with root-only permissions. A denied, expired, revoked, or unavailable verification keeps the static theme active. Protected animation CSS must use compositor-friendly transforms and opacity, include `prefers-reduced-motion`, and avoid remote assets.

## Catalog

See `catalog.json` for the indexed theme list (19 packages).

Author for packages in this repo: **master3395**. Panel UI must use CPN branding only.

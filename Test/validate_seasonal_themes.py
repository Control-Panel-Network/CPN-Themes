"""Validate seasonal theme packages, artwork, registration, and contrast."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
THEMES = (
    "summer-coast",
    "winter-christmas",
    "halloween-night",
    "thanksgiving-harvest",
    "spring-bloom",
    "autumn-leaves",
    "new-year",
    "easter",
    "midsummer",
)
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def luminance(color: str) -> float:
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    converted = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
    return 0.2126 * converted[0] + 0.7152 * converted[1] + 0.0722 * converted[2]


def contrast(a: str, b: str) -> float:
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def main() -> int:
    errors: list[str] = []
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8-sig"))
    registered = {row["id"]: row["path"] for row in catalog["themes"]}
    hashes: dict[str, str] = {}

    for theme_id in THEMES:
        folder = ROOT / "themes" / theme_id
        manifest_path = folder / "theme.json"
        css_path = folder / "theme.css"
        require(manifest_path.is_file(), f"{theme_id}: theme.json missing", errors)
        require(css_path.is_file(), f"{theme_id}: theme.css missing", errors)
        require(registered.get(theme_id) == f"themes/{theme_id}", f"{theme_id}: catalog entry missing or invalid", errors)
        if not manifest_path.is_file():
            continue

        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        require(data.get("id") == theme_id, f"{theme_id}: manifest id mismatch", errors)
        require(data.get("author") == "master3395", f"{theme_id}: author must be master3395", errors)
        animation = data.get("animation", {})
        require(animation.get("css") == "animation.css", f"{theme_id}: animation.css metadata missing", errors)
        require(
            animation.get("grant_plugin") == "cpn-themes-premium-pack",
            f"{theme_id}: animation grant must use the premium pack",
            errors,
        )
        require(
            animation.get("purchase_url") == "https://shop.newstargeted.com/shop/product/cpn-themes-premium-pack",
            f"{theme_id}: animation purchase URL is invalid",
            errors,
        )
        require(
            animation.get("delivery") == "protected-api",
            f"{theme_id}: paid animation must use protected API delivery",
            errors,
        )
        tokens = data.get("tokens", {})
        background = data.get("background", {})
        for field in ("accent", "accent_focus"):
            require(bool(HEX.fullmatch(tokens.get(field, ""))), f"{theme_id}: invalid {field}", errors)
        for field in ("surface", "canvas", "surface_soft", "ink", "muted", "hairline"):
            require(bool(HEX.fullmatch(background.get(field, ""))), f"{theme_id}: invalid background {field}", errors)

        if all(HEX.fullmatch(background.get(field, "")) for field in ("ink", "canvas", "surface", "surface_soft")):
            for surface in ("canvas", "surface", "surface_soft"):
                ratio = contrast(background["ink"], background[surface])
                require(ratio >= 4.5, f"{theme_id}: ink/{surface} contrast {ratio:.2f} is below 4.5", errors)
        if HEX.fullmatch(tokens.get("accent", "")):
            ratio = contrast(tokens["accent"], "#ffffff")
            require(ratio >= 4.5, f"{theme_id}: accent/white contrast {ratio:.2f} is below 4.5", errors)

        for filename, expected_size in (("bg.webp", (1280, 720)), ("preview.webp", (720, 220))):
            image_path = folder / "assets" / filename
            require(image_path.is_file(), f"{theme_id}: {filename} missing", errors)
            if image_path.is_file():
                with Image.open(image_path) as image:
                    require(image.format == "WEBP", f"{theme_id}: {filename} is not WebP", errors)
                    require(image.size == expected_size, f"{theme_id}: {filename} has size {image.size}", errors)
                    image.verify()
                if filename == "bg.webp":
                    digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
                    require(digest not in hashes, f"{theme_id}: duplicates artwork from {hashes.get(digest)}", errors)
                    hashes[digest] = theme_id

        css = css_path.read_text(encoding="utf-8").lower() if css_path.is_file() else ""
        animation_path = folder / "animation.css"
        require(
            not animation_path.exists(),
            f"{theme_id}: paid animation CSS must not be published in the free catalog",
            errors,
        )
        for forbidden in ("@import", "javascript:", "url(http://", "url(https://", "url(data:"):
            require(forbidden not in css, f"{theme_id}: unsafe CSS contains {forbidden}", errors)

    if errors:
        print("Seasonal theme validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Validated {len(THEMES)} seasonal themes with distinct artwork and accessible contrast.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

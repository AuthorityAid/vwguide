"""
VisaWorkGuide — Auto Image Downloader
Fetches images from Pexels and Pixabay, saves them into the correct
folder structure for the visaworkguide site.

Usage:
    python download_visaworkguide_images.py
    python download_visaworkguide_images.py --site-dir "C:/path/to/visaworkguide"

Requirements:
    pip install requests Pillow
"""

import os
import sys
import time
import argparse
import requests
from pathlib import Path
from PIL import Image
from io import BytesIO

# ─────────────────────────────────────────────
# API KEYS
# ─────────────────────────────────────────────
PEXELS_API_KEY  = "JoR3drLmmxXi2hDkoaIPKf4lmE7lL35mHcZOFIgte58IkdArsU8Y55M2"
PIXABAY_API_KEY = "56375644-fbf2a04b164086d041c1e8fa3"

# ─────────────────────────────────────────────
# IMAGE SIZE TARGETS
# ─────────────────────────────────────────────
ARTICLE_HERO_SIZE = (900, 500)    # article hero images
CATEGORY_HERO_SIZE = (900, 400)   # category page heroes (not used separately here)
AUTHOR_SIZE       = (400, 400)    # full author photo
AUTHOR_SM_SIZE    = (120, 120)    # small author avatar

# ─────────────────────────────────────────────
# IMAGE MAP: relative_path → search keywords
# ─────────────────────────────────────────────
IMAGE_MAP = {

    # ── Author ────────────────────────────────
    "images/author/priya-nair.jpg":
        "professional woman lawyer office portrait",
    "images/author/priya-nair-sm.jpg":
        "professional woman lawyer office portrait",

    # ── Hero ──────────────────────────────────
    "images/hero/homepage.jpg":
        "international students university campus diverse",

    # ── Student Visas ─────────────────────────
    "images/articles/student-visas/f1-student-freelance-rules.jpg":
        "international student laptop freelance work",
    "images/articles/student-visas/cpt-vs-opt-side-income.jpg":
        "student working internship office professional",
    "images/articles/student-visas/stem-opt-side-income-restrictions.jpg":
        "engineering student technology coding",
    "images/articles/student-visas/f1-student-llc-formation.jpg":
        "student entrepreneur business startup",
    "images/articles/student-visas/f1-unauthorized-employment-risks.jpg":
        "visa documents immigration paperwork",

    # ── Work Visas ────────────────────────────
    "images/articles/work-visas/h1b-moonlighting-second-job.jpg":
        "professional working two jobs laptop office night",
    "images/articles/work-visas/h1b-side-business-ownership.jpg":
        "immigrant entrepreneur business owner professional",
    "images/articles/work-visas/l1-visa-freelance-restrictions.jpg":
        "corporate visa work permit office professional",
    "images/articles/work-visas/h1b-sponsor-side-business.jpg":
        "employment contract business agreement professional",
    "images/articles/work-visas/h1b-self-employment-options.jpg":
        "self employed professional consultant laptop",

    # ── Dependent Visas ───────────────────────
    "images/articles/dependent-visas/h4-ead-work-authorization.jpg":
        "work permit employment authorization document",
    "images/articles/dependent-visas/h4-ead-freelance-gig-work.jpg":
        "woman freelancer working laptop home office",
    "images/articles/dependent-visas/l2-visa-work-authorization.jpg":
        "couple professional visa immigration office",
    "images/articles/dependent-visas/j2-visa-ead-work-rules.jpg":
        "professional woman working visa documents",
    "images/articles/dependent-visas/h4-ead-application-renewal.jpg":
        "immigration application form documents paperwork",

    # ── Tax & Compliance ──────────────────────
    "images/articles/tax-compliance/w8ben-vs-w8eci-vs-w9-visa-holders.jpg":
        "tax forms IRS paperwork finance documents",
    "images/articles/tax-compliance/itin-vs-ssn-visa-freelancers.jpg":
        "social security card tax identification number",
    "images/articles/tax-compliance/effectively-connected-income-nonresident.jpg":
        "tax return income filing accountant professional",
    "images/articles/tax-compliance/reporting-side-income-dso-sevis.jpg":
        "reporting income compliance documents university",
    "images/articles/tax-compliance/passive-income-visa-holders.jpg":
        "passive income investment stocks finance chart",
}

# ─────────────────────────────────────────────
# PEXELS DOWNLOADER
# ─────────────────────────────────────────────
def fetch_pexels(query: str) -> bytes | None:
    """Return image bytes from Pexels, or None on failure."""
    try:
        headers = {"Authorization": PEXELS_API_KEY}
        params  = {"query": query, "per_page": 5, "orientation": "landscape"}
        r = requests.get("https://api.pexels.com/v1/search",
                         headers=headers, params=params, timeout=15)
        r.raise_for_status()
        photos = r.json().get("photos", [])
        if not photos:
            return None
        url = photos[0]["src"]["large"]   # 940px wide
        img_r = requests.get(url, timeout=30)
        img_r.raise_for_status()
        return img_r.content
    except Exception as e:
        print(f"    [Pexels error] {e}")
        return None

# ─────────────────────────────────────────────
# PIXABAY DOWNLOADER
# ─────────────────────────────────────────────
def fetch_pixabay(query: str) -> bytes | None:
    """Return image bytes from Pixabay, or None on failure."""
    try:
        params = {
            "key":          PIXABAY_API_KEY,
            "q":            query,
            "image_type":   "photo",
            "orientation":  "horizontal",
            "per_page":     5,
            "safesearch":   "true",
        }
        r = requests.get("https://pixabay.com/api/", params=params, timeout=15)
        r.raise_for_status()
        hits = r.json().get("hits", [])
        if not hits:
            return None
        url = hits[0]["webformatURL"]
        img_r = requests.get(url, timeout=30)
        img_r.raise_for_status()
        return img_r.content
    except Exception as e:
        print(f"    [Pixabay error] {e}")
        return None

# ─────────────────────────────────────────────
# PROCESS & SAVE
# ─────────────────────────────────────────────
def save_image(raw: bytes, dest: Path, size: tuple[int, int]) -> None:
    """Resize and save image as JPEG."""
    img = Image.open(BytesIO(raw)).convert("RGB")
    img = img.resize(size, Image.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(dest), "JPEG", quality=85, optimize=True)

def target_size(rel_path: str) -> tuple[int, int]:
    """Return the appropriate (width, height) for a given path."""
    if "author" in rel_path and "-sm" in rel_path:
        return AUTHOR_SM_SIZE
    if "author" in rel_path:
        return AUTHOR_SIZE
    return ARTICLE_HERO_SIZE

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Download images for VisaWorkGuide")
    parser.add_argument(
        "--site-dir",
        default=str(Path(__file__).parent / "visaworkguide"),
        help="Path to extracted visaworkguide folder (default: ./visaworkguide/)",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        default=True,
        help="Skip images that already exist (default: True)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if image already exists",
    )
    args = parser.parse_args()

    site_dir = Path(args.site_dir)
    if not site_dir.exists():
        print(f"❌  Site directory not found: {site_dir}")
        print("    Extract visaworkguide.zip first, then run this script.")
        sys.exit(1)

    skip = args.skip_existing and not args.force
    total = len(IMAGE_MAP)
    ok, skipped, failed = 0, 0, 0

    print(f"\n📂  Site directory : {site_dir}")
    print(f"🖼️   Images to fetch : {total}")
    print(f"⏭️   Skip existing   : {skip}\n")
    print("─" * 60)

    for rel_path, query in IMAGE_MAP.items():
        dest = site_dir / rel_path
        size = target_size(rel_path)

        # For small author photo, re-use downloaded full version
        if "-sm" in rel_path:
            full_path = site_dir / rel_path.replace("-sm.jpg", ".jpg")
            if full_path.exists():
                print(f"  ↩  {rel_path}  (resized from full)")
                save_image(full_path.read_bytes(), dest, size)
                ok += 1
                continue

        # Skip if exists and not forcing
        if skip and dest.exists():
            print(f"  ✓  {rel_path}  (already exists)")
            skipped += 1
            continue

        print(f"  ↓  {rel_path}")
        print(f"     query: \"{query}\"")

        raw = fetch_pexels(query)
        source = "Pexels"

        if raw is None:
            time.sleep(0.5)
            raw = fetch_pixabay(query)
            source = "Pixabay"

        if raw is None:
            print(f"     ✗ Could not fetch from either API — skipping")
            failed += 1
        else:
            save_image(raw, dest, size)
            print(f"     ✔ Saved ({source}, {size[0]}×{size[1]}px)")
            ok += 1

        time.sleep(0.3)   # be polite to APIs

    print("─" * 60)
    print(f"\n✅  Done — {ok} saved, {skipped} skipped, {failed} failed\n")

if __name__ == "__main__":
    main()

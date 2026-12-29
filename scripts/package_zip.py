"""Package the global index.html (project root) and every chapter's images/ folder into one zip
for uploading to a server. Markdown files are not included.

Usage (run from the project root):
    python scripts/package_zip.py [--root .] [--out dist] [--name NAME]
        [--no-build] [--no-optimize] [--max-width 1600] [--quality 80] [--smart [--ssim 0.97]] [--lossless [--cache DIR]]

- By default scripts/build_index.py is run first so index.html matches the latest .md files.
- A "chapter" is a subfolder that contains 00_index.md.
- By default images are converted to WebP (downscaled if wider than --max-width) INSIDE THE ZIP ONLY;
  the original images in the project are untouched. Image paths in the zipped HTML are rewritten
  accordingly (.png/.jpg -> .webp). Requires Pillow (pip install pillow). Use --no-optimize to keep originals.
- --smart: pick a quality per image (the lowest one with SSIM >= --ssim, or lossless if smaller) instead of
  a single --quality. About 40% smaller while keeping --max-width. Also requires numpy + scikit-image.
- --lossless: lossless WebP at the original size, so images look exactly like the originals
  (used by the GitHub Pages deploy).
- --cache DIR (with --lossless): reuse images converted by earlier runs. Entries are keyed by image content,
  encoder settings and Pillow/libwebp version; entries no longer used are deleted from DIR.
- The zip keeps the folder structure with index.html at its root (unzip and upload as is).
- After packaging, every image referenced by the HTML must exist in the zip; otherwise exit code 1.
"""
import argparse
import datetime as dt
import hashlib
import io
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

IMG_EXT = {".png", ".jpg", ".jpeg"}
# image paths in the HTML / embedded Markdown: ".../images/<name>.png"
IMG_REF = re.compile(r"((?:[\w\-]+/)?images/[\w\-.]+?)\.(png|jpe?g)\b", re.I)


def _load(path: Path, max_width: int):
    from PIL import Image

    im = Image.open(path)
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        has_alpha = im.mode in ("LA", "P", "PA") and ("transparency" in im.info or im.mode != "P")
        im = im.convert("RGBA" if has_alpha else "RGB")
    if im.width > max_width:
        im = im.resize((max_width, round(im.height * max_width / im.width)), Image.LANCZOS)
    return im


def _enc(im, **kw) -> bytes:
    buf = io.BytesIO()
    im.save(buf, "WEBP", method=6, **kw)
    return buf.getvalue()


def to_webp(path: Path, max_width: int, quality: int) -> bytes:
    return _enc(_load(path, max_width), quality=quality)


def to_webp_lossless(path: Path) -> bytes:
    """Lossless WebP at the original size: every pixel is identical to the source image.
    With lossless=True, quality is only the compression effort: 75 is ~10x faster than 100 and ~2% larger."""
    return _enc(_load(path, 10**9), lossless=True, quality=75)


def _lossless_job(a) -> tuple[bytes, str, bool]:
    """Convert one image, going through the cache folder if given. Returns (bytes, cache file name, cache hit)."""
    path, cache = a
    if cache is None:
        return to_webp_lossless(path), "", False
    import PIL
    from PIL import features

    # Change this text whenever _load, _enc or to_webp_lossless changes its output
    settings = f"lossless q75 m6 v1|{PIL.__version__}|{features.version('webp')}|"
    name = hashlib.sha256(settings.encode() + path.read_bytes()).hexdigest() + ".webp"
    entry = cache / name
    if entry.exists():
        return entry.read_bytes(), name, True
    data = to_webp_lossless(path)
    tmp = cache / f"{name}.{os.getpid()}.tmp"
    tmp.write_bytes(data)
    os.replace(tmp, entry)  # an interrupted run never leaves a partial entry
    return data, name, False


def to_webp_smart(path: Path, max_width: int, target: float) -> tuple[bytes, str]:
    """Pick the lowest quality (30-90) whose SSIM (grayscale, vs. the resized image) >= target,
    then keep whichever is smaller: that or WebP lossless. Returns (bytes, description of the choice)."""
    import numpy as np
    from PIL import Image
    from skimage.metrics import structural_similarity as ssim

    im = _load(path, max_width)
    ref = np.asarray(im.convert("L"))

    def score(b: bytes) -> float:
        return ssim(ref, np.asarray(Image.open(io.BytesIO(b)).convert("L")), data_range=255)

    lo, hi, best, best_q = 30, 90, None, None
    while lo <= hi:
        q = (lo + hi) // 2
        b = _enc(im, quality=q)
        if score(b) >= target:
            best, best_q, hi = b, q, q - 1
        else:
            lo = q + 1
    if best is None:
        best, best_q = _enc(im, quality=95), 95
    ll = _enc(im, lossless=True, quality=100)
    return (ll, "lossless") if len(ll) <= len(best) else (best, f"q{best_q}")


def _smart_job(a):
    return to_webp_smart(*a)


def main() -> int:
    # The log is in Vietnamese; avoid UnicodeEncodeError on consoles such as Windows cp932.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="Project root (contains the chapter folders and scripts/)")
    ap.add_argument("--out", default="dist", help="Output folder for the zip (relative to root)")
    ap.add_argument("--name", default=None, help="Zip file name (default study_notes_YYYYMMDD.zip)")
    ap.add_argument("--no-build", action="store_true", help="Do not re-run scripts/build_index.py")
    ap.add_argument("--no-optimize", action="store_true", help="Keep original images, do not convert to WebP")
    ap.add_argument("--max-width", type=int, default=1600, help="Maximum image width (px) when converting")
    ap.add_argument("--quality", type=int, default=80, help="WebP quality (0-100)")
    ap.add_argument("--smart", action="store_true", help="Pick a quality per image based on an SSIM threshold")
    ap.add_argument("--ssim", type=float, default=0.97, help="SSIM threshold for --smart (0-1, default 0.97)")
    ap.add_argument("--lossless", action="store_true",
                    help="Lossless WebP at the original size (same pixels as the source; ignores --max-width/--quality/--smart)")
    ap.add_argument("--cache", default=None, metavar="DIR",
                    help="With --lossless: folder that keeps converted images between runs (relative to root)")
    args = ap.parse_args()
    if args.cache and not args.lossless:
        ap.error("--cache requires --lossless")
    if args.lossless:
        args.smart = False

    root = Path(args.root).resolve()
    build = root / "scripts" / "build_index.py"
    if not args.no_build:
        if not build.exists():
            print(f"ERROR: không thấy {build}. Dùng --no-build nếu index.html đã có sẵn.", file=sys.stderr)
            return 2
        r = subprocess.run([sys.executable, str(build)], cwd=root)
        if r.returncode != 0:
            print("ERROR: build_index.py lỗi", file=sys.stderr)
            return 2

    index = root / "index.html"
    if not index.exists():
        print(f"ERROR: không thấy {index}", file=sys.stderr)
        return 2

    optimize = not args.no_optimize
    if optimize:
        try:
            import PIL  # noqa: F401
        except ImportError:
            print("ERROR: cần Pillow để nén ảnh (pip install pillow), hoặc chạy với --no-optimize", file=sys.stderr)
            return 2
        if args.smart:
            try:
                import numpy  # noqa: F401
                import skimage  # noqa: F401
            except ImportError:
                print("ERROR: --smart cần numpy + scikit-image (pip install scikit-image)", file=sys.stderr)
                return 2

    chapters = sorted(p for p in root.iterdir() if p.is_dir() and (p / "00_index.md").exists())
    htmls = [index] + [f for f in [root / "exam.html"] if f.exists()]
    images = []
    for ch in chapters:
        img = ch / "images"
        if img.is_dir():
            images += sorted(f for f in img.rglob("*") if f.is_file())

    out_dir = (root / args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or f"study_notes_{dt.date.today():%Y%m%d}.zip"
    if not name.endswith(".zip"):
        name += ".zip"
    zpath = out_dir / name

    orig_bytes = sum(f.stat().st_size for f in images)
    html_texts = {}
    smart_out = {}
    lossless_out = {}
    cache_hits = 0
    picks = {}
    if optimize and args.lossless:
        from concurrent.futures import ProcessPoolExecutor

        todo = [f for f in images if f.suffix.lower() in IMG_EXT]
        cache = (root / args.cache).resolve() if args.cache else None
        if cache:
            cache.mkdir(parents=True, exist_ok=True)
        used = set()
        with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
            for f, (data, entry, hit) in zip(todo, ex.map(_lossless_job, [(f, cache) for f in todo])):
                lossless_out[f] = data
                used.add(entry)
                cache_hits += hit
        if cache:
            for old in cache.iterdir():
                # only delete files this script created
                if re.fullmatch(r"[0-9a-f]{64}\.webp(\.\d+\.tmp)?", old.name) and old.name not in used:
                    old.unlink()
    if optimize and args.smart:
        from concurrent.futures import ProcessPoolExecutor

        todo = [f for f in images if f.suffix.lower() in IMG_EXT]
        with ProcessPoolExecutor() as ex:
            for f, (data, how) in zip(todo, ex.map(_smart_job, [(f, args.max_width, args.ssim) for f in todo])):
                smart_out[f] = data
                k = "lossless" if how == "lossless" else "lossy"
                picks[k] = picks.get(k, 0) + 1
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in images:
            rel = f.relative_to(root).as_posix()
            if optimize and f.suffix.lower() in IMG_EXT:
                if args.lossless:
                    data = lossless_out[f]
                elif args.smart:
                    data = smart_out[f]
                else:
                    data = to_webp(f, args.max_width, args.quality)
                z.writestr(rel[: -len(f.suffix)] + ".webp", data)
            else:
                z.write(f, rel)
        for f in htmls:
            text = f.read_text(encoding="utf-8")
            if optimize:
                text = IMG_REF.sub(lambda m: m.group(1) + ".webp", text)
            rel = f.relative_to(root).as_posix()
            html_texts[rel] = text
            z.writestr(rel, text)

    # Check: every image referenced by the HTML must be in the zip
    with zipfile.ZipFile(zpath) as z:
        infos = z.infolist()
    names = {i.filename for i in infos}
    missing = []
    nrefs = 0
    for rel, text in html_texts.items():
        base = rel.rsplit("/", 1)[0] + "/" if "/" in rel else ""
        for ref in set(re.findall(r"(?:\]\(|src=\")((?:[\w\-]+/)?images/[^)\s\"\\]+)", text)):
            nrefs += 1
            if base + ref not in names:
                missing.append(f"{rel} -> {ref}")

    size_mb = zpath.stat().st_size / 1024 / 1024
    img_after = sum(i.file_size for i in infos if "/images/" in i.filename)
    print(f"ZIP: {zpath}")
    print(f"  chương: {len(chapters)} | file: {len(names)} | dung lượng zip: {size_mb:.1f} MB")
    if optimize:
        if args.lossless:
            mode = "lossless, giữ nguyên kích thước"
        elif args.smart:
            mode = (f"smart SSIM>={args.ssim}, lossy {picks.get('lossy', 0)} / lossless {picks.get('lossless', 0)}"
                    f", rộng tối đa {args.max_width}px")
        else:
            mode = f"quality {args.quality}, rộng tối đa {args.max_width}px"
        print(f"  ảnh: {orig_bytes / 1024 / 1024:.1f} MB -> {img_after / 1024 / 1024:.1f} MB (WebP, {mode})")
        if args.cache:
            print(f"  cache: dùng lại {cache_hits}/{len(lossless_out)} ảnh")
    for ch in chapters:
        n = sum(1 for x in names if x.startswith(ch.name + "/"))
        h = sum(1 for x in names if x.startswith(ch.name + "/") and x.endswith(".html"))
        print(f"  - {ch.name}: {h} html, {n - h} ảnh")
    print(f"  tham chiếu ảnh đã kiểm tra: {nrefs} | thiếu: {len(missing)}")
    for m in missing:
        print(f"    MISSING {m}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())

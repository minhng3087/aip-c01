"""Đóng gói index.html tổng (ở gốc project) và thư mục images/ của mọi chương
thành 1 file zip để upload lên server. Không đưa file .md vào zip.

Cách dùng (chạy từ thư mục gốc project, nơi có build_index.py):
    python .claude/skills/study-notes-zip/scripts/package_zip.py [--root .] [--out dist] [--name NAME]
        [--no-build] [--no-optimize] [--max-width 1600] [--quality 80] [--smart [--ssim 0.97]]

- Mặc định chạy lại build_index.py trước để index.html khớp với các file .md mới nhất.
- "Chương" = thư mục con có 00_index.md.
- Mặc định ảnh được nén sang WebP (thu nhỏ nếu rộng hơn --max-width) CHỈ TRONG ZIP; ảnh gốc trong project
  giữ nguyên. Đường dẫn ảnh trong các file HTML đưa vào zip được đổi đuôi tương ứng (.png/.jpg -> .webp).
  Cần Pillow (pip install pillow). Dùng --no-optimize để giữ ảnh gốc.
- --smart: chọn quality riêng cho từng ảnh (thấp nhất mà SSIM >= --ssim, hoặc lossless nếu nhỏ hơn) thay vì
  dùng chung --quality. Nhẹ hơn khoảng 40% mà vẫn giữ --max-width. Cần thêm numpy + scikit-image.
- Zip giữ nguyên cấu trúc thư mục, index.html nằm ở gốc zip (giải nén ra là upload được ngay).
- Sau khi đóng gói, kiểm tra mọi ảnh mà các file HTML tham chiếu đều có trong zip; thiếu thì exit code 1.
"""
import argparse
import datetime as dt
import io
import re
import subprocess
import sys
import zipfile
from pathlib import Path

IMG_EXT = {".png", ".jpg", ".jpeg"}
# đường dẫn ảnh trong HTML / Markdown nhúng: ".../images/<tên>.png"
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


def to_webp_smart(path: Path, max_width: int, target: float) -> tuple[bytes, str]:
    """Chọn quality thấp nhất (30-90) mà SSIM (thang xám, so với ảnh đã resize) >= target;
    so với WebP lossless, lấy bản nhỏ hơn. Trả về (bytes, mô tả lựa chọn)."""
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="Thư mục gốc project (chứa index.html, build_index.py)")
    ap.add_argument("--out", default="dist", help="Thư mục đặt file zip (tương đối với root)")
    ap.add_argument("--name", default=None, help="Tên file zip (mặc định study_notes_YYYYMMDD.zip)")
    ap.add_argument("--no-build", action="store_true", help="Không chạy lại build_index.py")
    ap.add_argument("--no-optimize", action="store_true", help="Giữ ảnh gốc, không nén sang WebP")
    ap.add_argument("--max-width", type=int, default=1600, help="Chiều rộng tối đa của ảnh (px) khi nén")
    ap.add_argument("--quality", type=int, default=80, help="Chất lượng WebP (0-100)")
    ap.add_argument("--smart", action="store_true", help="Chọn quality riêng cho từng ảnh theo ngưỡng SSIM")
    ap.add_argument("--ssim", type=float, default=0.97, help="Ngưỡng SSIM cho --smart (0-1, mặc định 0.97)")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    build = root / "build_index.py"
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
    htmls = [index]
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
    picks = {}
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
                data = smart_out[f] if args.smart else to_webp(f, args.max_width, args.quality)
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

    # Kiểm tra: ảnh được các file HTML tham chiếu phải có trong zip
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
        mode = (f"smart SSIM>={args.ssim}, lossy {picks.get('lossy', 0)} / lossless {picks.get('lossless', 0)}"
                if args.smart else f"quality {args.quality}")
        print(f"  ảnh: {orig_bytes / 1024 / 1024:.1f} MB -> {img_after / 1024 / 1024:.1f} MB "
              f"(WebP, {mode}, rộng tối đa {args.max_width}px)")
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

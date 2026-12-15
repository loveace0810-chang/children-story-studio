"""Build a static site from trimmed book proofs. Export only selected media."""
import json
import math
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import pypdfium2 as pdfium
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parent


def options(base, data):
    count = len(data["pages"]) + 2
    web = data.get("web", {})
    sound = web.get("audio")
    if sound is not None:
        if not isinstance(sound, str) or not sound.lower().endswith(".mp3"):
            raise ValueError("web.audio must name a project MP3")
        path = (base / sound).resolve()
        if not path.is_relative_to(base) or not path.is_file():
            raise ValueError("Missing MP3 or path outside project")
        times = web.get("starts", [])
        if (not isinstance(times, list) or len(times) != count
                or not all(type(t) in (int, float) and math.isfinite(t) for t in times)
                or times[0] != 0 or any(a >= b for a, b in zip(times, times[1:]))):
            raise ValueError(f"web.starts needs {count} increasing seconds starting at zero")
    elif "starts" in web:
        raise ValueError("web.starts requires web.audio")
    targets = web.get("find", [])
    if not isinstance(targets, list):
        raise ValueError("web.find must be an array")
    clean = []
    for t in targets:
        if (not isinstance(t, dict) or type(t.get("page")) is not int or not 0 <= t["page"] < count
                or not isinstance(t.get("name"), str) or not t["name"].strip()
                or not all(type(t.get(k)) in (int, float) and 0 <= t[k] <= 100 for k in ("x", "y"))):
            raise ValueError("Each find target needs name, page and x/y percentages in 0..100")
        item = {k: t[k] for k in ("page", "name", "x", "y")}
        if "voice" in t:
            if not isinstance(t["voice"], str):
                raise ValueError("Expected an MP3 path for find.voice")
            clip = (base / t["voice"]).resolve()
            if not clip.is_relative_to(base) or not clip.is_file() or clip.suffix.lower() != ".mp3":
                raise ValueError("Missing or invalid project MP3 for find.voice")
            item["voice"] = f"find-{len(clean)}.mp3"
        clean.append(item)
    return clean, path if sound else None


def render_pages(pdf_dir, dest, data):
    trim_w, trim_h = data.get("trim_mm", [150, 200])
    bleed = float(data.get("bleed_mm", 3))
    scale = 1000 / (float(trim_w) * 72 / 25.4)
    margin = round(bleed * 72 / 25.4 * scale)
    height = round(1000 * float(trim_h) / float(trim_w))
    n = 0
    for part in ("front_cover", "interior", "back_cover"):
        pdf = pdfium.PdfDocument(str(pdf_dir / (part + ".pdf")))
        try:
            for page in pdf:
                bitmap = page.render(scale=scale)
                image = bitmap.to_pil().crop((margin, margin, margin + 1000, margin + height))
                bitmap.close()
                page.close()
                image.save(dest / f"{n}.webp", quality=88)
                if n == 0:
                    image.thumbnail((400, 560), Image.Resampling.LANCZOS)
                    image.save(dest / "cover.webp", quality=83)
                n += 1
        finally:
            pdf.close()
    return height / 1000


def web_font(site, text):
    fonts = ROOT / "assets" / "fonts"
    font = TTFont(fonts / "BpmfHuninn-Regular.ttf")
    chars = {ord(c) for c in text if '\u3400' <= c <= '\u9fff'}
    cutter = subset.Subsetter()
    cutter.populate(unicodes=chars)
    cutter.subset(font)
    for record in font["name"].names:
        if record.nameID in (1, 3, 4, 6, 16):
            record.string = "StudioReading".encode(record.getEncoding())
    font.flavor = "woff"
    font.save(site / "reading.woff")
    for name in ("LICENSE-2.0.txt", "LICENSE-Huninn.txt", "NOTICE.txt"):
        shutil.copyfile(fonts / name, site / name)
    with (site / "NOTICE.txt").open("a", encoding="utf8") as out:
        out.write("\nStudioReading is a renamed subset of BpmfHuninn.\n")


def export_site(projects, out, title, build_pdf):
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("Choose a new or empty --out to avoid mixing public and private files")
    with TemporaryDirectory() as work:
        site = Path(work) / "site"
        site.mkdir()
        books = []
        for index, (base, data) in enumerate(projects):
            targets, audio = options(base, data)
            proofs = Path(work) / str(index)
            build_pdf(base, data, proofs)
            dest = site / str(index)
            dest.mkdir()
            book = dict(title=data["title"], author=data["author"], last=len(data["pages"]) + 1,
                        ratio=render_pages(proofs, dest, data), find=targets)
            for target, original in zip(targets, data.get("web", {}).get("find", [])):
                if "voice" in target:
                    shutil.copyfile(base / original["voice"], dest / target["voice"])
            if audio:
                shutil.copyfile(audio, dest / "story.mp3")
                book["starts"] = data["web"]["starts"]
            books.append(book)
        catalog = json.dumps(dict(title=title, books=books), ensure_ascii=False, allow_nan=False)
        (site / "catalog.js").write_text("const catalog = " + catalog + ";\n", encoding="utf8")
        for name in ("index.html", "reader.css", "reader.js"):
            shutil.copyfile(ROOT / "web" / name, site / name)
        web_font(site, catalog + (site / "reader.js").read_text(encoding="utf8"))
        shutil.copytree(site, out, dirs_exist_ok=True)
    print(out / "index.html")

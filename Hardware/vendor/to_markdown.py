"""Turns one of EYOU's PDF manuals into a Markdown file beside it, so that it can be searched and read without a PDF viewer.

    python Hardware/vendor/to_markdown.py manuals/user-manual-v1.27.pdf "EYOU PHU and RHU joints: user manual v1.27"
    python Hardware/vendor/to_markdown.py --sheet manuals/spec-sheet-v1.15.pdf "EYOU PHU joints: specification sheet v1.15"

Text and tables go into the .md, page by page with the PDF's own page numbers; pictures into a folder beside it. --sheet is for a
sheet that is one wide table: it keeps the columns as printed. At the end it counts the words of the PDF that are not in the
Markdown. A page that lost some gets its text a second time, laid out as printed.

Needs: pip install pymupdf4llm pyyaml pillow, and pdftotext (it comes with Git for Windows). A long manual takes under a minute.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from hashlib import md5
from pathlib import Path

SMALL = 45              # px: a picture smaller than this is a rule or a bullet
REPEATED = 3            # a picture that comes back more often than this is the page's logo
LOST = 4                # words: from here on a page gets its text a second time
PAGE_EDGE = re.compile(r"[\s>*#]*(www\.eyoubot\.com|第 ?\d+ ?页|[IVX]+)[\s*]*")


def as_printed(pdf, page):
    done = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-f", str(page), "-l", str(page), str(pdf), "-"], capture_output=True, check=True)
    lines = [x.rstrip() for x in done.stdout.decode("utf-8").replace("\f", "").splitlines() if x.strip() and not PAGE_EDGE.fullmatch(x)]
    return "```text\n" + "\n".join(lines) + "\n```" if lines else ""


def bare(text):
    return re.sub(r"[\s*_|`<>\\]", "", re.sub(r"<br>|</?mark>", "", text))


def lost(plain, text):
    inside = bare(text)
    words = re.findall(r"[A-Za-z0-9.]{3,}|[\u4e00-\u9fff]{2,}", plain.replace("www.eyoubot.com", ""))
    return len(words), sum(bare(w) not in inside for w in words)


def with_pictures(pdf, folder):
    """Each page's Markdown; its pictures are put into the folder."""
    import pymupdf4llm
    from PIL import Image

    with tempfile.TemporaryDirectory() as raw:
        raw = Path(raw)
        pages = pymupdf4llm.to_markdown(str(pdf), page_chunks=True, write_images=True, image_path=str(raw), image_format="png",
                                        dpi=110, force_text=True, show_progress=False)
        marks = {f.name: md5(f.read_bytes()).digest() for f in raw.iterdir()}
        often = Counter(marks.values())
        for number, page in enumerate(pages, 1):
            count = 0

            def picture(found):
                nonlocal count
                name = Path(found[1]).name
                if name not in marks or often[marks[name]] > REPEATED:
                    return ""
                with Image.open(raw / name) as im:
                    if min(im.size) < SMALL:
                        return ""
                    count += 1
                    folder.mkdir(exist_ok=True)
                    kept = folder / f"p{number:03d}-{count}.png"
                    im.convert("RGB").quantize(64).save(kept, optimize=True)
                return f"![figure, page {number}]({folder.name}/{kept.name})"

            def words(found):
                lines = [x.strip() for x in found[1].replace("<br>", "\n").splitlines()]
                lines = [x for x in lines if x and not PAGE_EDGE.fullmatch(x)]
                return "\n```text\n" + "\n".join(lines) + "\n```\n" if lines else ""

            text = re.sub(r"!\[[^\]]*\]\(([^)]+)\)", picture, page["text"])
            text = re.sub(r"<!-- Start of picture text -->\n?(.*?)<!-- End of picture text -->(?:<br>)?", words, text, flags=re.S)
            text = "\n".join(x.rstrip() for x in text.splitlines() if not PAGE_EDGE.fullmatch(x))
            yield re.sub(r"\n{3,}", "\n\n", text).strip()


def main():
    import pymupdf

    sheet = "--sheet" in sys.argv
    pdf, title = [a for a in sys.argv[1:] if a != "--sheet"]
    pdf = Path(pdf) if Path(pdf).is_absolute() else Path(__file__).parent / pdf
    folder = pdf.with_name(pdf.stem + "-figures")
    if folder.exists():
        shutil.rmtree(folder)
    with pymupdf.open(pdf) as doc:
        plain = [p.get_text() for p in doc]
    texts = [as_printed(pdf, i) for i in range(1, len(plain) + 1)] if sheet else list(with_pictures(pdf, folder))

    out = [f"# {title}\n\nMade from [`{pdf.name}`]({pdf.name}) by `to_markdown.py`. Where a table or figure is unclear here, the PDF decides. "
           "Page numbers are the PDF's own, not the printed ones.\n"]
    total = gone = 0
    for number, (was, text) in enumerate(zip(plain, texts), 1):
        if lost(was, text)[1] >= LOST and not sheet:
            text += "\n\nThe same page, laid out as printed:\n\n" + as_printed(pdf, number)
        words, missing = lost(was, text)
        total, gone = total + words, gone + missing
        out.append(f"\n---\n\n**PDF page {number}**\n\n{text}\n")
    pdf.with_suffix(".md").write_text("".join(out), encoding="utf-8", newline="\n")
    print(f"{pdf.stem}: {len(plain)} pages, {len(list(folder.glob('*'))) if folder.exists() else 0} figures, {gone} of {total} words not found again")


if __name__ == "__main__":
    main()

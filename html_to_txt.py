#!/usr/bin/env python3
"""Batch-convert AO3-style HTML downloads into clean, readable TXT files.

One HTML file -> one TXT file. The output filename is based on the work title,
with a leading bracketed fandom marker such as 【示例】 removed.

Usage:
    python html_to_txt.py <input.html|input_dir> [-o output_dir] [-r]
    python html_to_txt.py <input> --strip-tag 示例标签

Examples:
    python html_to_txt.py "D:\\HTML"
    python html_to_txt.py "D:\\HTML" -o "D:\\TXT" -r
    python html_to_txt.py "D:\\HTML\\story.html"
    python html_to_txt.py "D:\\HTML" --strip-tag 示例标签
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

try:
    import lxml.html
except ImportError:
    sys.exit("缺少依赖 lxml，请先运行：pip install -r requirements.txt")

__version__ = "1.0.0"

WS_RE = re.compile(r"[ \t\r\n\f\v]+")
URL_RE = re.compile(r"https?://[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%]+")
INVALID_FILENAME_RE = re.compile(r'[\\/:*?"<>|]')
FANDOM_PREFIX_RE = re.compile(r"^\s*[【［\[]\s*[^】］\]]*[】］\]]\s*")
MULTI_SPACE_RE = re.compile(r" {2,}")

# Decorative UI blocks from Twitter-style / music-card / postcard markup.
SKIP_CLASSES = {
    "twt-icon-container",
    "twt-icon-replycontainer",
    "twt-stat1",
    "twt-stat2",
    "twt-social",
    "twt-sep",
    "twt-sep-reply",
    "ao3-cover-cell",
    "ao3-player-label",
    "pc-tip",
}

# Avatars and tiny reaction icons are visual noise in a reading copy.
DECORATIVE_IMG_CLASSES = {"twt-icon", "twt-socialimg", "headerimg"}

BLOCK_TAGS = {
    "address",
    "article",
    "aside",
    "blockquote",
    "dd",
    "details",
    "dialog",
    "div",
    "dl",
    "dt",
    "fieldset",
    "figcaption",
    "figure",
    "footer",
    "form",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "header",
    "hgroup",
    "li",
    "main",
    "nav",
    "ol",
    "p",
    "pre",
    "section",
    "summary",
    "table",
    "tbody",
    "td",
    "tfoot",
    "th",
    "thead",
    "tr",
    "ul",
}


def clean_inline(text: str) -> str:
    """Collapse HTML whitespace, drop bare URLs, keep CJK full-width spaces."""
    text = text.replace("\xa0", " ")
    text = URL_RE.sub("", text)
    return WS_RE.sub(" ", text).strip()


def image_label(img) -> str:
    """Return a text placeholder for a content image, or '' for decoration."""
    classes = set((img.get("class") or "").split())
    if classes & DECORATIVE_IMG_CLASSES:
        return ""
    try:
        width = int(img.get("width") or 0)
        height = int(img.get("height") or 0)
    except ValueError:
        width = height = 0
    if width and height and width <= 64 and height <= 64:
        return ""
    alt = clean_inline(img.get("alt") or "")
    return f"[图片：{alt}]" if alt else "[图片]"


def should_skip(el) -> bool:
    classes = set((el.get("class") or "").split())
    return bool(classes & SKIP_CLASSES)


def element_text(el) -> str:
    """Return element text, turning <br> into newlines and media into placeholders."""
    parts: list[str] = []

    def walk(node) -> None:
        if node.text:
            parts.append(node.text)
        for child in node:
            if not isinstance(child.tag, str):
                continue
            if should_skip(child):
                if child.tail:
                    parts.append(child.tail)
                continue
            if child.tag == "br":
                parts.append("\n")
            elif child.tag == "img":
                label = image_label(child)
                if label:
                    parts.append(f" {label} ")
            elif child.tag in {"audio", "video"}:
                parts.append(" [音频] " if child.tag == "audio" else " [视频] ")
            elif child.tag == "iframe":
                parts.append(" [嵌入内容] ")
            else:
                walk(child)
            if child.tail:
                parts.append(child.tail)

    walk(el)
    return "".join(parts)


def blockify(el) -> list[str]:
    """Render an arbitrary HTML block as readable lines, preserving block breaks."""
    lines: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        text = clean_inline("".join(buf))
        if text:
            lines.append(text)
        buf.clear()

    def walk(node) -> None:
        if node.text:
            buf.append(node.text)
        for child in node:
            if not isinstance(child.tag, str):
                continue
            tag = child.tag.lower()

            if should_skip(child):
                if tag in BLOCK_TAGS:
                    flush()
                if child.tail:
                    buf.append(child.tail)
                continue

            if tag == "br":
                flush()
            elif tag == "hr":
                # Horizontal rules here are decorative frames or Twitter separators.
                flush()
            elif tag == "img":
                label = image_label(child)
                if label:
                    buf.append(f" {label} ")
            elif tag in {"audio", "video"}:
                buf.append(" [音频] " if tag == "audio" else " [视频] ")
            elif tag == "iframe":
                buf.append(" [嵌入内容] ")
            elif tag in BLOCK_TAGS:
                flush()
                walk(child)
                flush()
            else:
                walk(child)

            if child.tail:
                buf.append(child.tail)

    walk(el)
    flush()
    return lines


def block_lines(el) -> list[str]:
    """Text of a block element as cleaned non-empty lines."""
    lines = []
    for line in element_text(el).split("\n"):
        line = clean_inline(line)
        if line:
            lines.append(line)
    return lines


def quote_block(blockquote) -> list[str]:
    """Render a blockquote as Markdown-style '>' lines, one paragraph per block."""
    paragraphs = blockquote.xpath("./p")
    rendered: list[str] = []
    if paragraphs:
        for para in paragraphs:
            lines = block_lines(para)
            if not lines:
                continue
            rendered.extend("> " + line for line in lines)
            rendered.append(">")
    else:
        lines = block_lines(blockquote)
        if lines:
            rendered.extend("> " + line for line in lines)
            rendered.append(">")
    if rendered and rendered[-1] == ">":
        rendered.pop()
    return rendered


def music_card_lines(table) -> list[str]:
    """Render an AO3-style music card as a compact text block."""
    title = clean_inline(
        " ".join(table.xpath('.//*[contains(@class,"ao3-track-title")]//text()'))
    )
    artist = clean_inline(
        " ".join(table.xpath('.//*[contains(@class,"ao3-track-meta")]//text()'))
    )
    if not title and not artist:
        return []
    if title and artist:
        first = f"[音乐] {title} — {artist}"
    else:
        first = f"[音乐] {title or artist}"
    return [first, "[音频]"]


def content_blocks(content_div) -> list[str]:
    """Render chapter content, one paragraph per block, preserving the '#' breaks."""
    blocks: list[str] = []
    for child in content_div:
        if not isinstance(child.tag, str):
            continue
        if child.tag == "h1":
            # Empty <h1>&nbsp;</h1> elements are visual spacers, not headings.
            lines = block_lines(child)
            if lines:
                blocks.append("\n".join(lines))
            continue
        if child.tag == "p":
            lines = block_lines(child)
            if not lines:
                continue
            blocks.append("\n".join(lines))
        elif child.tag == "blockquote":
            lines = quote_block(child)
            if lines:
                blocks.append("\n".join(lines))
        elif child.tag == "hr":
            continue
        elif child.tag == "table" and "ao3-music-card" in (child.get("class") or ""):
            lines = music_card_lines(child)
            if not lines:
                lines = blockify(child)
            if lines:
                blocks.append("\n".join(lines))
        else:
            # Twitter-style posts, postcards, audio cards, etc.
            lines = blockify(child)
            if lines:
                blocks.append("\n".join(lines))
    return blocks


def extract_title(doc) -> str:
    nodes = doc.xpath(
        '//div[@id="preface"]//div[contains(concat(" ", normalize-space(@class), " "), " meta ")]/h1'
    )
    if not nodes:
        nodes = doc.xpath('//h1[1]')
    if not nodes:
        return "Untitled"
    return clean_inline(nodes[0].text_content())


def extract_author(doc) -> str:
    nodes = doc.xpath('//div[@id="preface"]//*[contains(@class,"byline")]//a')
    if nodes:
        return clean_inline(nodes[0].text_content())
    nodes = doc.xpath('//div[@id="preface"]//*[contains(@class,"byline")]')
    if nodes:
        return clean_inline(nodes[0].text_content()).removeprefix("by ").strip()
    return ""


def extract_summary(doc):
    nodes = doc.xpath(
        '//div[@id="preface"]//div[contains(concat(" ", normalize-space(@class), " "), " meta ")]//blockquote[contains(@class,"userstuff")]'
    )
    return nodes[0] if nodes else None


def chapter_heading(meta_div) -> str:
    nodes = meta_div.xpath(".//h2")
    if not nodes:
        return ""
    return clean_inline(nodes[0].text_content())


def render(doc) -> str:
    out: list[str] = []
    title = extract_title(doc)
    author = extract_author(doc)

    out.append(title)
    out.append("")
    if author:
        out.append("by")
        out.append("")
        out.append(author)
        out.append("")

    summary = extract_summary(doc)
    if summary is not None:
        lines = quote_block(summary)
        if lines:
            out.append("Summary")
            out.append("")
            out.extend(lines)
            out.append("")

    chapters_root = doc.xpath('//div[@id="chapters"]')
    if not chapters_root:
        return "\n".join(out).rstrip() + "\n"

    pending_notes = False
    for child in chapters_root[0]:
        if not isinstance(child.tag, str):
            continue
        classes = (child.get("class") or "").split()
        node_id = child.get("id") or ""

        if child.tag == "div" and "meta" in classes and "group" in classes:
            heading = chapter_heading(child)
            if heading:
                out.append("## " + heading)
                out.append("")
            note_marker = child.xpath(
                './/p[normalize-space(string(.))="Chapter Summary" or normalize-space(string(.))="Chapter Notes"]'
            )
            summary_block = child.xpath('.//blockquote[contains(@class,"userstuff")]')
            if summary_block and note_marker:
                first_label = clean_inline(note_marker[0].text_content())
                if first_label == "Chapter Summary":
                    lines = quote_block(summary_block[0])
                    if lines:
                        out.append("Chapter Summary")
                        out.append("")
                        out.extend(lines)
                        out.append("")
            if any(clean_inline(p.text_content()) == "Chapter Notes" for p in child.xpath("./p")):
                pending_notes = True
            continue

        if child.tag == "div" and "userstuff" in classes:
            for block in content_blocks(child):
                out.append(block)
                out.append("")
            continue

        if child.tag == "div" and (node_id.startswith("endnotes") or pending_notes):
            blocks = child.xpath('.//blockquote[contains(@class,"userstuff")]')
            if blocks:
                lines = quote_block(blocks[0])
                if lines:
                    out.append("Chapter End Notes")
                    out.append("")
                    out.extend(lines)
                    out.append("")
            pending_notes = False
            continue

    afterword = doc.xpath('//div[@id="afterword"]//p[contains(@class,"message")]')
    if afterword:
        text = clean_inline(afterword[0].text_content())
        if text:
            out.append("## Afterword")
            out.append("")
            out.append(text)
            out.append("")

    return "\n".join(out).rstrip() + "\n"


def strip_tags_from_title(title: str, tags: Iterable[str] = ()) -> str:
    """Remove bracketed tag markers such as 【示例标签】 anywhere in the title."""
    for tag in tags:
        tag = tag.strip()
        if not tag:
            continue
        pattern = re.compile(rf"[【［\[]\s*{re.escape(tag)}[^】］\]]*[】］\]]")
        title = pattern.sub("", title)
    return title


def output_name(title: str, strip_tags: Iterable[str] = ()) -> str:
    stem = strip_tags_from_title(title, strip_tags)
    stem = FANDOM_PREFIX_RE.sub("", stem).strip()
    stem = INVALID_FILENAME_RE.sub(" ", stem)
    stem = MULTI_SPACE_RE.sub(" ", stem).strip(" .")
    return (stem or "Untitled") + ".txt"


def unique_name(name: str, used: set[str]) -> str:
    """Avoid overwriting two different works that share the same title."""
    stem, suffix = Path(name).stem, Path(name).suffix
    candidate = name
    index = 2
    while candidate.lower() in used:
        candidate = f"{stem} ({index}){suffix}"
        index += 1
    return candidate


def convert_file(src: Path, out_dir: Path, used: set[str], strip_tags: Iterable[str]) -> Path:
    doc = lxml.html.parse(str(src)).getroot()
    text = render(doc)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = unique_name(output_name(extract_title(doc), strip_tags), used)
    dst = out_dir / name
    with dst.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    used.add(name.lower())
    return dst


def collect_html_files(src: Path, recursive: bool) -> list[Path]:
    if src.is_file():
        return [src]
    if not src.is_dir():
        return []
    if recursive:
        candidates = src.rglob("*")
    else:
        candidates = src.glob("*")
    return sorted(
        path
        for path in candidates
        if path.is_file() and path.suffix.lower() in {".html", ".htm"}
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="把 AO3 风格的 HTML 文档批量转换为纯净 TXT（一个 HTML 对应一个 TXT）。"
    )
    parser.add_argument("input", help="HTML 文件，或存放 HTML 的文件夹")
    parser.add_argument(
        "-o",
        "--output",
        help="输出文件夹；省略时自动放在输入文件夹（或 HTML 所在文件夹）下的 converted 子目录",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="递归处理输入文件夹下的所有子文件夹",
    )
    parser.add_argument(
        "--strip-tag",
        action="append",
        default=[],
        metavar="TAG",
        help="额外去掉标题中的【TAG】标记，可重复使用，例如 --strip-tag 示例标签",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    args = parser.parse_args()

    src_text = args.input.strip()
    if (
        len(src_text) >= 2
        and src_text[0] == src_text[-1]
        and src_text[0] in {'"', "'"}
    ):
        # Allows pasting paths copied by "Copy as path", which include quotes.
        src_text = src_text[1:-1]
    src = Path(src_text).expanduser()
    if not src.exists():
        print(f"路径不存在：{src}", file=sys.stderr)
        return 2

    if args.output:
        out_dir = Path(args.output).expanduser()
    elif src.is_dir():
        out_dir = src / "converted"
    else:
        out_dir = src.parent / "converted"

    files = collect_html_files(src, args.recursive)
    if not files:
        print(f"没有找到 .html / .htm 文件：{src}", file=sys.stderr)
        return 1

    used: set[str] = set()
    ok = 0
    failed = 0
    for path in files:
        try:
            dst = convert_file(path, out_dir, used, args.strip_tag)
            print(f"[OK] {path.name}  ->  {dst.name}")
            ok += 1
        except Exception as exc:  # noqa: BLE001 - report and continue in batch mode
            print(f"[FAILED] {path}: {exc}", file=sys.stderr)
            failed += 1

    print()
    print(f"完成：成功 {ok} 个，失败 {failed} 个。")
    print(f"输出目录：{out_dir}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

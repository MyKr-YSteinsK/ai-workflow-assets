"""Read-only OOXML triage. Findings are review prompts, not rendering results."""
import argparse
from collections import Counter
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
DEFENSIVE = re.compile(
    r"不是.{1,30}而是|并非.{1,30}而是|本页(?:仅|只|旨在|主要)|"
    r"证据(?:说明|边界|等级)|(?:不能|无法|不足以)(?:据此)?(?:证明|说明|推断|代表)|"
    r"值得(?:注意|强调)的是|需要(?:指出|说明|强调)的是|仅供参考"
)
QUESTION = re.compile(r"[？?]|^(?:如何|为什么|怎样|什么是)|^(?:是否|能否).{7,}")
LIMITS = {"reading": (14, 95), "projection": (18, 65)}


def read_xml(package, name):
    if package.getinfo(name).file_size > 32 * 1024 * 1024:
        raise ValueError(f"XML 部件过大，需另查 {name}")
    data = package.read(name)
    if b"<!DOCTYPE" in data.upper():
        raise ValueError("不支持带 DTD 的 XML")
    return ET.fromstring(data)


def slide_paths(package, presentation):
    rels = read_xml(package, "ppt/_rels/presentation.xml.rels")
    paths = {}
    for link in rels:
        if link.get("Type", "").endswith("/slide") and link.get("TargetMode") != "External":
            target = unquote(link.attrib["Target"])
            paths[link.attrib["Id"]] = posixpath.normpath(posixpath.join("/ppt", target)).lstrip("/")
    for slide_id in presentation.findall(f"{P}sldIdLst/{P}sldId"):
        yield paths[slide_id.attrib[R + "id"]]


def inspect_text(slide, profile, findings):
    min_pt, max_chars = LIMITS[profile]
    for para in slide.iter(A + "p"):
        text = "".join(t.text or "" for t in para.iter(A + "t")).strip()
        if not text or re.fullmatch(r"\d{1,3}(?:\s*/\s*\d{1,3})?", text):
            continue
        # A URL query or a short field name like “是否达标” is not a rhetorical question.
        if QUESTION.search(re.sub(r"https?://\S+", "", text)):
            findings["问句"] += 1
        if DEFENSIVE.search(text):
            findings["核对限定或套话"] += 1
        if len(re.sub(r"\s", "", text)) > max_chars:
            findings["长段"] += 1
        for run in para.findall(A + "r"):
            props = run.find(A + "rPr")
            if props is not None and props.get("sz") and int(props.get("sz")) < 100 * min_pt:
                if run.findtext(A + "t", "").strip():
                    findings[f"显式字号<{min_pt}pt 的段落"] += 1
                    break


def inspect_bounds(slide, width, height, findings):
    tree = slide.find(f"{P}cSld/{P}spTree")
    if tree is None:
        return
    for shape in tree:
        # Child coordinates inside groups do not use the slide coordinate system.
        transform = shape.find(f"{P}spPr/{A}xfrm")
        if transform is None:
            transform = shape.find(P + "xfrm")
        if transform is None:
            transform = shape.find(f"{P}grpSpPr/{A}xfrm")
        if transform is None or int(transform.get("rot", "0")):
            continue
        off, ext = transform.find(A + "off"), transform.find(A + "ext")
        if off is None or ext is None:
            continue
        x, y = int(off.get("x")), int(off.get("y"))
        right, bottom = x + int(ext.get("cx")), y + int(ext.get("cy"))
        if min(x, y, width - right, height - bottom) < -12700:  # 1 pt
            findings["对象边框越界"] += 1


def inspect(path, profile):
    with ZipFile(path) as package:
        deck = read_xml(package, "ppt/presentation.xml")
        size = deck.find(P + "sldSz")
        slides = list(slide_paths(package, deck))
        if not slides:
            raise ValueError("缺少可读取的幻灯片列表")
        print(f"{len(slides)} 页 · {profile} · 仅初筛，须另看放映效果")
        if size is None:
            print("无画幅尺寸，跳过越界检查")
        counts = Counter()
        for number, name in enumerate(slides, 1):
            page = read_xml(package, name)
            flags = Counter()
            inspect_text(page, profile, flags)
            if size is not None:
                inspect_bounds(page, int(size.attrib["cx"]), int(size.attrib["cy"]), flags)
            if flags:
                print(f"{number:03d}  " + "，".join(f"{k} × {v}" for k, v in flags.items()))
                counts.update(flags.keys())
        print("提示涉及页数", dict(counts))
        external = Counter()
        for name in package.namelist():
            if name.endswith(".rels"):
                for rel in read_xml(package, name):
                    if rel.get("TargetMode") == "External":
                        external[rel.get("Type", "").rsplit("/", 1)[-1]] += 1
        print("包内外部关系数（含超链接）", dict(external))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--profile", choices=LIMITS, default="projection")
    args = parser.parse_args()
    try:
        inspect(args.deck, args.profile)
    except (BadZipFile, OSError, KeyError, ET.ParseError, TypeError, ValueError, RuntimeError) as error:
        parser.exit(1, f"检查未完成: {error}\n")

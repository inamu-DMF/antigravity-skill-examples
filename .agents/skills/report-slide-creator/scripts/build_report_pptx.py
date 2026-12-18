#!/usr/bin/env python3
"""Standard-library-only PowerPoint (.pptx) builder, reader, and text replacer for report slides.

Applies the company color palette from report-slide-style:
  Primary: #1B365D | Accent: #0077C8 | Base: #FFFFFF / #F5F7FA | Text: #222222
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
SLIDE_PATTERN = re.compile(r"^ppt/slides/slide(\d+)\.xml$")

# Design tokens aligned with report-slide-style
COLOR_PRIMARY = "1B365D"
COLOR_ACCENT = "0077C8"
COLOR_BG_LIGHT = "F5F7FA"
COLOR_TEXT_DARK = "222222"
COLOR_TEXT_MUTED = "555555"
COLOR_WHITE = "FFFFFF"


def _slide_sort_key(name: str) -> int:
    match = SLIDE_PATTERN.match(name)
    return int(match.group(1)) if match else 0


def read_pptx(path: Path) -> list[dict[str, object]]:
    """Extract slide numbers and text lines from a .pptx archive."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    slides: list[dict[str, object]] = []
    with zipfile.ZipFile(path, "r") as zf:
        slide_names = sorted(
            (n for n in zf.namelist() if SLIDE_PATTERN.match(n)),
            key=_slide_sort_key,
        )
        for name in slide_names:
            slide_num = _slide_sort_key(name)
            root = ET.fromstring(zf.read(name))
            paragraphs: list[str] = []
            for p_elem in root.findall(f".//{{{A_NS}}}p"):
                texts = [t.text for t in p_elem.findall(f".//{{{A_NS}}}t") if t.text]
                joined = "".join(texts).strip()
                if joined:
                    paragraphs.append(joined)
            slides.append({"slide": slide_num, "texts": paragraphs})
    return slides


def replace_text_in_pptx(input_path: Path, output_path: Path, old: str, new: str) -> int:
    """Replace text occurrences inside slide XML <a:t> nodes and write a new .pptx."""
    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_path}")
    if not old:
        raise ValueError("--old must be non-empty")

    replaced_count = 0
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(input_path, "r") as zin, zipfile.ZipFile(
        output_path, "w", compression=zipfile.ZIP_DEFLATED
    ) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if SLIDE_PATTERN.match(item.filename):
                root = ET.fromstring(data)
                changed = False
                for t_elem in root.findall(f".//{{{A_NS}}}t"):
                    if t_elem.text and old in t_elem.text:
                        occurrences = t_elem.text.count(old)
                        t_elem.text = t_elem.text.replace(old, new)
                        replaced_count += occurrences
                        changed = True
                if changed:
                    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            zout.writestr(item, data)
    return replaced_count


def _cover_slide_xml(title: str, subtitle: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation">
  <p:cSld>
    <p:bg><p:bgPr><a:solidFill><a:srgbClr val="{COLOR_PRIMARY}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr/>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="AccentBar"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="762000" y="2200000"/><a:ext cx="120000" cy="2200000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{COLOR_ACCENT}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>
        <p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="CoverTitle"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="1066800" y="2200000"/><a:ext cx="10200000" cy="1400000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
        <p:txBody><a:bodyPr wrap="square"/><a:lstStyle/><a:p><a:r><a:rPr lang="ja-JP" sz="4000" b="1"><a:solidFill><a:srgbClr val="{COLOR_WHITE}"/></a:solidFill></a:rPr><a:t>{escape(title)}</a:t></a:r></a:p></p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="4" name="CoverSubtitle"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="1066800" y="3650000"/><a:ext cx="10200000" cy="700000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
        <p:txBody><a:bodyPr wrap="square"/><a:lstStyle/><a:p><a:r><a:rPr lang="ja-JP" sz="2000"><a:solidFill><a:srgbClr val="{COLOR_BG_LIGHT}"/></a:solidFill></a:rPr><a:t>{escape(subtitle)}</a:t></a:r></a:p></p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>"""


def _content_slide_xml(heading: str, bullets: list[str], page_num: int) -> str:
    bullet_lines = bullets if bullets else [""]
    paragraphs = "\n".join(
        f'<a:p><a:pPr marL="228600" indent="-228600"/><a:r><a:rPr lang="ja-JP" sz="2000"><a:solidFill><a:srgbClr val="{COLOR_TEXT_DARK}"/></a:solidFill></a:rPr><a:t>・{escape(line)}</a:t></a:r></a:p>'
        for line in bullet_lines
    )

    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation">
  <p:cSld>
    <p:bg><p:bgPr><a:solidFill><a:srgbClr val="{COLOR_WHITE}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr/>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="HeaderBand"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="12192000" cy="914400"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{COLOR_PRIMARY}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>
        <p:txBody><a:bodyPr anchor="ctr" lIns="609600"/><a:lstStyle/><a:p><a:r><a:rPr lang="ja-JP" sz="2400" b="1"><a:solidFill><a:srgbClr val="{COLOR_WHITE}"/></a:solidFill></a:rPr><a:t>{escape(heading)}</a:t></a:r></a:p></p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="ContentCard"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="609600" y="1280160"/><a:ext cx="10972800" cy="4800000"/></a:xfrm><a:prstGeom prst="roundRect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{COLOR_BG_LIGHT}"/></a:solidFill><a:ln w="12700"><a:solidFill><a:srgbClr val="{COLOR_ACCENT}"/></a:solidFill></a:ln></p:spPr>
        <p:txBody><a:bodyPr wrap="square" lIns="365760" rIns="365760" tIns="274320" bIns="274320"/><a:lstStyle/>{paragraphs}</p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="4" name="PageNumber"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="10800000" y="6300000"/><a:ext cx="800000" cy="350000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
        <p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:pPr algn="r"/><a:r><a:rPr lang="ja-JP" sz="1200"><a:solidFill><a:srgbClr val="{COLOR_TEXT_MUTED}"/></a:solidFill></a:rPr><a:t>{page_num}</a:t></a:r></a:p></p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>"""


def build_report_pptx(spec: dict[str, object], output_path: Path) -> int:
    """Build a styled multi-slide report .pptx from a structured spec dictionary."""
    title = str(spec.get("title", "報告資料"))
    subtitle = str(spec.get("subtitle", ""))
    raw_slides = spec.get("slides", [])
    if not isinstance(raw_slides, list):
        raise ValueError("spec['slides'] must be a list")

    slide_xmls: list[str] = [_cover_slide_xml(title, subtitle)]
    for idx, item in enumerate(raw_slides, start=2):
        if not isinstance(item, dict):
            raise ValueError("Each slide entry must be an object")
        heading = str(item.get("heading", ""))
        bullets_raw = item.get("bullets", [])
        bullets = [str(b) for b in bullets_raw] if isinstance(bullets_raw, list) else []
        slide_xmls.append(_content_slide_xml(heading, bullets, idx))

    output_path.parent.mkdir(parents=True, exist_ok=True)

    slide_overrides = "\n".join(
        f'  <Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, len(slide_xmls) + 1)
    )
    content_types = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-officedocument.presentationml.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
{slide_overrides}
  <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
  <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""

    sld_ids = "\n".join(
        f'    <p:sldId id="{255 + i}" r:id="rId{i + 1}"/>'
        for i in range(1, len(slide_xmls) + 1)
    )
    presentation = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation">
  <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
  <p:sldIdLst>
{sld_ids}
  </p:sldIdLst>
  <p:sldSz cx="12192000" cy="6858000"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>"""

    slide_rels_entries = "\n".join(
        f'  <Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        for i in range(1, len(slide_xmls) + 1)
    )
    presentation_rels = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>
{slide_rels_entries}
</Relationships>"""

    slide_master = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation">
  <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
  <p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
  <p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>
</p:sldMaster>"""

    slide_master_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
</Relationships>"""

    slide_layout = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation" type="blank">
  <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
</p:sldLayout>"""

    slide_layout_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>"""

    slide_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
</Relationships>"""

    files: dict[str, str] = {
        "[Content_Types].xml": content_types,
        "_rels/.rels": root_rels,
        "ppt/presentation.xml": presentation,
        "ppt/_rels/presentation.xml.rels": presentation_rels,
        "ppt/slideMasters/slideMaster1.xml": slide_master,
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": slide_master_rels,
        "ppt/slideLayouts/slideLayout1.xml": slide_layout,
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels": slide_layout_rels,
    }
    for i, xml_text in enumerate(slide_xmls, start=1):
        files[f"ppt/slides/slide{i}.xml"] = xml_text
        files[f"ppt/slides/_rels/slide{i}.xml.rels"] = slide_rels

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path, xml_text in files.items():
            zf.writestr(rel_path, xml_text.encode("utf-8"))

    return len(slide_xmls)


def parse_markdown_spec(md_text: str) -> dict[str, object]:
    """Parse a report Markdown draft (matching examples/*.md format) into a slide spec."""
    title = "報告資料"
    subtitle = ""
    slides: list[dict[str, object]] = []

    current_heading = ""
    current_bullets: list[str] = []
    in_cover = False
    in_body = False

    def flush_slide() -> None:
        nonlocal current_heading, current_bullets
        if current_heading or current_bullets:
            slides.append({"heading": current_heading, "bullets": current_bullets})
        current_heading = ""
        current_bullets = []

    for raw_line in md_text.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith("## "):
            if not in_cover and (current_heading or current_bullets):
                flush_slide()
            section_title = stripped[3:].strip()
            in_cover = "表紙" in section_title or stripped.startswith("## スライド1")
            in_body = False
            if not in_cover:
                current_heading = re.sub(r"^スライド\d+[：:]\s*", "", section_title)
            continue

        if in_cover:
            m_title = re.match(r"^-\s*\*\*タイトル\*\*[：:]\s*(.+)$", stripped)
            m_sub = re.match(r"^-\s*\*\*サブタイトル\*\*[：:]\s*(.+)$", stripped)
            if m_title:
                title = m_title.group(1).strip()
            elif m_sub:
                subtitle = m_sub.group(1).strip()
            continue

        m_msg = re.match(r"^-\s*\*\*メッセージ\*\*[：:]\s*(.+)$", stripped)
        if m_msg:
            current_heading = m_msg.group(1).strip()
            in_body = False
            continue

        if re.match(r"^-\s*\*\*本文\*\*[：:]\s*$", stripped):
            in_body = True
            continue

        if re.match(r"^\s+-\s+(.+)$", line) or (in_body and stripped.startswith("- ")):
            bullet = re.sub(r"^-\s+", "", stripped)
            current_bullets.append(bullet)

    if not in_cover:
        flush_slide()

    return {"title": title, "subtitle": subtitle, "slides": slides}


def load_spec(spec_path: Path) -> dict[str, object]:
    """Load a slide spec from either .json or .md/.markdown."""
    text = spec_path.read_text(encoding="utf-8")
    if spec_path.suffix.lower() in {".md", ".markdown"}:
        return parse_markdown_spec(text)
    return json.loads(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Report PowerPoint (.pptx) builder & editor")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="Build a styled report .pptx from a Markdown or JSON spec")
    p_build.add_argument("spec", type=Path)
    p_build.add_argument("output", type=Path)

    p_read = sub.add_parser("read", help="Read slide texts from a .pptx file")
    p_read.add_argument("input", type=Path)
    p_read.add_argument("--json", action="store_true", help="Output as JSON")

    p_rep = sub.add_parser("replace", help="Replace text in a .pptx file")
    p_rep.add_argument("input", type=Path)
    p_rep.add_argument("output", type=Path)
    p_rep.add_argument("--old", required=True)
    p_rep.add_argument("--new", required=True)

    args = parser.parse_args(argv)

    if args.command == "build":
        spec = load_spec(args.spec)
        count = build_report_pptx(spec, args.output)
        print(f"Built {count} slide(s) -> {args.output}")
        return 0

    if args.command == "read":
        slides = read_pptx(args.input)
        if args.json:
            print(json.dumps(slides, ensure_ascii=False, indent=2))
        else:
            for s in slides:
                print(f"--- Slide {s['slide']} ---")
                for line in s["texts"]:
                    print(line)
        return 0

    if args.command == "replace":
        count = replace_text_in_pptx(args.input, args.output, args.old, args.new)
        print(f"Replaced {count} occurrence(s) -> {args.output}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Standard-library-only helper for reading, replacing text in, and creating .pptx files."""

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


def create_minimal_pptx(output_path: Path, title: str, body: str) -> None:
    """Create a minimal valid single-slide .pptx file using only the standard library."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    body_lines = [line for line in body.replace("\\n", "\n").splitlines() if line.strip()]
    if not body_lines:
        body_lines = [""]

    body_paragraphs = "\n".join(
        f'<a:p><a:r><a:rPr lang="ja-JP" sz="2000"/><a:t>{escape(line)}</a:t></a:r></a:p>'
        for line in body_lines
    )

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>
  <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
  <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""

    presentation = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation">
  <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
  <p:sldIdLst><p:sldId id="256" r:id="rId2"/></p:sldIdLst>
  <p:sldSz cx="12192000" cy="6858000"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>"""

    presentation_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>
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
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation" type="titleAndObj">
  <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
</p:sldLayout>"""

    slide_layout_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>"""

    slide1 = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/presentation">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr/>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="609600" y="457200"/><a:ext cx="10972800" cy="1143000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
        <p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="ja-JP" sz="3200" b="1"/><a:t>{escape(title)}</a:t></a:r></a:p></p:txBody>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="Body"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>
        <p:spPr><a:xfrm><a:off x="609600" y="1828800"/><a:ext cx="10972800" cy="4343400"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
        <p:txBody><a:bodyPr/><a:lstStyle/>{body_paragraphs}</p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>"""

    slide1_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
</Relationships>"""

    files = {
        "[Content_Types].xml": content_types,
        "_rels/.rels": root_rels,
        "ppt/presentation.xml": presentation,
        "ppt/_rels/presentation.xml.rels": presentation_rels,
        "ppt/slideMasters/slideMaster1.xml": slide_master,
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": slide_master_rels,
        "ppt/slideLayouts/slideLayout1.xml": slide_layout,
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels": slide_layout_rels,
        "ppt/slides/slide1.xml": slide1,
        "ppt/slides/_rels/slide1.xml.rels": slide1_rels,
    }

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path, xml_text in files.items():
            zf.writestr(rel_path, xml_text.encode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PowerPoint (.pptx) helper")
    sub = parser.add_subparsers(dest="command", required=True)

    p_read = sub.add_parser("read", help="Read slide texts from a .pptx file")
    p_read.add_argument("input", type=Path)
    p_read.add_argument("--json", action="store_true", help="Output as JSON")

    p_rep = sub.add_parser("replace", help="Replace text in a .pptx file")
    p_rep.add_argument("input", type=Path)
    p_rep.add_argument("output", type=Path)
    p_rep.add_argument("--old", required=True)
    p_rep.add_argument("--new", required=True)

    p_create = sub.add_parser("create", help="Create a minimal single-slide .pptx file")
    p_create.add_argument("output", type=Path)
    p_create.add_argument("--title", required=True)
    p_create.add_argument("--body", default="")

    args = parser.parse_args(argv)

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

    if args.command == "create":
        create_minimal_pptx(args.output, args.title, args.body)
        print(f"Created -> {args.output}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Install a reviewed, semantic slide palette as native PPTX theme colors."""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.dom import minidom

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
SLOTS = ("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3",
         "accent4", "accent5", "accent6", "hlink", "folHlink")

def validated_palette(palette):
    raw = palette.get("theme_colors",palette)
    result = {}
    for slot in SLOTS:
        value = raw.get(slot)
        if not isinstance(value,str) or not re.fullmatch(r"#?[0-9a-fA-F]{6}",value):
            raise ValueError(f"Missing or invalid color for {slot}; supply 6-digit sRGB.")
        result[slot] = value.lstrip("#").upper()
    return result

def theme_parts(z):
    return [x for x in z.namelist() if re.fullmatch(r"ppt/theme/[^/]+\.xml",x)]

def get_slot(scheme,name):
    return next((el for el in scheme.childNodes if el.nodeType==el.ELEMENT_NODE
                 and el.namespaceURI==A and el.localName==name),None)

def install_theme(input_pptx,output_pptx,palette,parts=None):
    if input_pptx.resolve()==output_pptx.resolve():
        raise ValueError("Use a different output path; original PPTX is never overwritten.")
    if output_pptx.exists():
        raise ValueError("Output exists; choose a new name.")
    colors=validated_palette(palette)
    scheme_name=palette.get("name","Reconstructed palette")
    if not isinstance(scheme_name,str) or not scheme_name.strip():
        raise ValueError("Palette name must be non-empty.")
    replacements={}
    with zipfile.ZipFile(input_pptx) as src:
        known=theme_parts(src)
        targets=parts or known
        if not targets or any(p not in known for p in targets):
            raise ValueError("Specify existing ppt/theme/*.xml part(s).")
        for part in targets:
            doc=minidom.parseString(src.read(part))
            schemes=doc.getElementsByTagNameNS(A,"clrScheme")
            for scheme in schemes:
                scheme.setAttribute("name",scheme_name)
                for slot,rgb in colors.items():
                    el=get_slot(scheme,slot)
                    if el is None:
                        raise ValueError(f"Missing mandatory theme color {slot} in {part}.")
                    for child in list(el.childNodes):
                        if child.nodeType==child.ELEMENT_NODE:
                            el.removeChild(child)
                    prefix=el.prefix
                    srgb=doc.createElementNS(A,(prefix+":" if prefix else "")+"srgbClr")
                    srgb.setAttribute("val",rgb)
                    el.appendChild(srgb)
            if schemes:
                replacements[part]=doc.toxml(encoding="utf-8")
        if not replacements:
            raise ValueError("No color schemes found in selected theme parts.")
        # The text, slides, images, animations, notes and relationship members
        # are copied byte-for-byte. Only selected color scheme XML is replaced.
        created=False
        try:
            with zipfile.ZipFile(output_pptx,"x") as dst:
                created=True
                dst.comment=src.comment
                for info in src.infolist():
                    dst.writestr(info,replacements.get(info.filename,src.read(info.filename)))
        except Exception:
            if created and output_pptx.exists():
                output_pptx.unlink()
            raise
    with zipfile.ZipFile(output_pptx) as z:
        for part in replacements:
            doc=minidom.parseString(z.read(part))
            for scheme in doc.getElementsByTagNameNS(A,"clrScheme"):
                for slot,rgb in colors.items():
                    el=get_slot(scheme,slot)
                    vals=el.getElementsByTagNameNS(A,"srgbClr")
                    if len(vals)!=1 or vals[0].getAttribute("val")!=rgb:
                        raise ValueError(f"Validation failed for {part}: {slot}")
    return {"updated_theme_parts":sorted(replacements),"theme_name":scheme_name,"theme_colors":colors}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--palette",type=Path,required=True)
    parser.add_argument("--theme",action="append",help="Specific ppt/theme/foo.xml path; repeat as needed. Default: all native color schemes.")
    args=parser.parse_args()
    try:
        palette=json.loads(args.palette.read_text(encoding="utf-8"))
        print(json.dumps(install_theme(args.input,args.output,palette,args.theme),ensure_ascii=False,indent=2))
        return 0
    except (OSError,ValueError,TypeError,zipfile.BadZipFile) as e:
        print(f"Theme update failed: {e}",file=sys.stderr)
        return 1
if __name__=="__main__":
    raise SystemExit(main())

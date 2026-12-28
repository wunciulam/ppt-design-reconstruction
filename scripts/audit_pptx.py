#!/usr/bin/env python3
"""Read-only PPTX typography/object audit using only Python's standard library."""
import argparse
import json
import posixpath
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

def q(prefix, local):
    return "{" + NS[prefix] + "}" + local

def xml(z, name):
    return ET.fromstring(z.read(name))

def slide_parts(z):
    root = xml(z, "ppt/presentation.xml")
    rels = xml(z, "ppt/_rels/presentation.xml.rels")
    mapping = {x.get("Id"): x.get("Target") for x in rels
               if x.get("TargetMode") != "External"}
    for el in root.findall("p:sldIdLst/p:sldId", NS):
        target = mapping[el.attrib[q("r","id")]]
        yield target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("ppt", target))

def related_part(z, part, kind):
    path = posixpath.join(posixpath.dirname(part), "_rels", posixpath.basename(part)+".rels")
    if path not in z.namelist():
        return None
    for rel in xml(z,path):
        if rel.get("Type","").endswith("/"+kind) and rel.get("TargetMode")!="External":
            target=rel.get("Target","")
            return target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join(posixpath.dirname(part),target))
    return None

def slide_palette(z, slide):
    """Resolve common slide->layout->master->theme color references conservatively."""
    layout=related_part(z,slide,"slideLayout")
    master=related_part(z,layout,"slideMaster") if layout else None
    theme=related_part(z,master,"theme") if master else None
    if not theme or theme not in z.namelist():
        return {}
    schemes=xml(z,theme).findall(".//a:clrScheme",NS)
    if not schemes:
        return {}
    scheme=schemes[0]
    # Theme overrides are intentionally unresolved here.
    if any(related_part(z,p,"themeOverride") for p in (slide,layout,master) if p):
        return {}
    palette={}
    for slot in scheme:
        direct=slot.find("a:srgbClr",NS)
        system=slot.find("a:sysClr",NS)
        color=direct.get("val") if direct is not None and len(direct)==0 else system.get("lastClr") if system is not None else None
        if color:
            palette[slot.tag.rsplit("}",1)[-1]]=color.upper()
    mapping={}
    if master and master in z.namelist():
        cm=xml(z,master).find("p:clrMap",NS)
        if cm is not None:
            mapping.update(cm.attrib)
    master_map=dict(mapping)
    for part in (layout,slide):
        if part and part in z.namelist():
            ovr=xml(z,part).find("p:clrMapOvr",NS)
            if ovr is not None:
                direct=ovr.find("a:overrideClrMapping",NS)
                if direct is not None:
                    mapping.update(direct.attrib)
                elif ovr.find("a:masterClrMapping",NS) is not None:
                    mapping=master_map.copy()
    return {**palette,**{k:palette[v] for k,v in mapping.items() if v in palette}}

def first_defined(nodes, key):
    for n in nodes:
        if n is not None and key in n.attrib:
            return n.get(key)
    return None

def attr_bool(s):
    if s is None:
        return None
    if s in ("1", "true", "on"):
        return True
    if s in ("0", "false", "off"):
        return False
    return None

def read_style(run, default, body, palette):
    candidates = [run, default, body]
    attrs = {k:first_defined(candidates,k) for k in ("sz","b","spc")}
    fonts = {}
    for tag in ("latin","ea","cs"):
        for n in candidates:
            child = n.find("a:"+tag,NS) if n is not None else None
            if child is not None and child.get("typeface"):
                fonts[tag] = child.get("typeface")
                break
    color = None
    for n in candidates:
        if n is None:
            continue
        sc = n.find("a:solidFill/a:srgbClr",NS)
        if sc is not None:
            # Color transforms invalidate direct RGB comparison.
            if len(sc) == 0:
                color = sc.get("val","").upper()
            break
        scheme = n.find("a:solidFill/a:schemeClr",NS)
        if scheme is not None:
            if len(scheme)==0:
                color=palette.get(scheme.get("val"))
            break
        if any(n.find("a:"+t,NS) is not None for t in
               ("solidFill","gradFill","noFill","pattFill","blipFill","grpFill")):
            break
    return {
        "size_pt": float(attrs["sz"])/100 if attrs["sz"] is not None else None,
        "bold": attr_bool(attrs["b"]),
        "tracking_pt": float(attrs["spc"])/100 if attrs["spc"] is not None else None,
        "fonts": fonts, "color": color
    }

def extract(z):
    shapes = []
    slides = list(slide_parts(z))
    for slide_num,part in enumerate(slides,1):
        root = xml(z,part)
        palette=slide_palette(z,part)
        for shape in root.iter(q("p","sp")):
            info = shape.find("p:nvSpPr/p:cNvPr",NS)
            body = shape.find("p:txBody",NS)
            if info is None or body is None:
                continue
            body_default = body.find("a:lstStyle/a:defPPr/a:defRPr",NS)
            paragraphs, runs = [], []
            for para in body.findall("a:p", NS):
                ppr = para.find("a:pPr",NS)
                default = ppr.find("a:defRPr",NS) if ppr is not None else None
                pieces = []
                for node in para:
                    if node.tag == q("a", "br"):
                        pieces.append("\n")
                    if node.tag not in (q("a","r"), q("a","fld")):
                        continue
                    text = node.findtext("a:t", "", NS)
                    pieces.append(text)
                    if not text.strip():
                        continue
                    run = node.find("a:rPr",NS)
                    runs.append({"text":text,**read_style(run,default,body_default,palette)})
                paragraphs.append("".join(pieces))
            text = "\n".join(paragraphs)
            if text.strip():
                props=body.find("a:bodyPr",NS)
                shapes.append({"slide":slide_num,"id":int(info.get("id")),
                    "name":info.get("name",""),"text":text,"paragraph_count":len(paragraphs),
                    "runs":runs,
                    "auto_shrink":props is not None and props.find("a:normAutofit",NS) is not None})
    return len(slides), shapes

def normalize(s):
    return re.sub(r"\s+","",s)

def audit(pptx,contract):
    with zipfile.ZipFile(pptx) as z:
        slide_count,shapes = extract(z)
    issues=[]
    roles=contract.get("roles",{})
    entries=contract.get("objects",[])
    expected={(o["slide"],o["id"]):o for o in entries}
    seen=set()
    allowed=set(s.casefold() for s in contract.get("allowed_fonts",[]))
    step=contract.get("size_step_pt")
    if step is not None and (not isinstance(step,(int,float)) or step<=0):
        raise ValueError("size_step_pt must be positive")
    def emit(level,shape,rule,detail,r=None):
        item={"level":level,"slide":shape["slide"],"id":shape["id"],"rule":rule,"detail":detail}
        if r is not None:
            item["run"]=r
        if item not in issues:
            issues.append(item)
    for s in shapes:
        key=(s["slide"],s["id"])
        seen.add(key)
        e=expected.get(key)
        role={}
        if e:
            role_name=e.get("role")
            if role_name not in roles:
                emit("error",s,"unknown_role",str(role_name))
            else:
                role=roles[role_name]
            if "expected_text" in e and normalize(e["expected_text"])!=normalize(s["text"]):
                emit("error",s,"source_text","Text differs from mapped source")
        elif entries:
            emit("warning",s,"unmapped","No semantic role mapped; inspect manually")
        if s["auto_shrink"]:
            emit("warning",s,"auto_shrink","Automatic text scaling may change visual size; inspect rendered text")
        for i,r in enumerate(s["runs"],1):
            size=r["size_pt"]
            if step is not None:
                if size is None:
                    emit("warning",s,"size_unresolved","Size may inherit from layout/master",i)
                elif abs(size/step-round(size/step))>1e-7:
                    emit("error",s,"size_step",f"{size:g}pt is not a multiple of {step:g}pt",i)
            if allowed:
                if not r["fonts"]:
                    emit("warning",s,"font_unresolved","Font may inherit from theme",i)
                for script,font in r["fonts"].items():
                    if font.startswith("+"):
                        emit("warning",s,"font_unresolved",f"{script}: theme font {font}",i)
                    elif font.casefold() not in allowed:
                        emit("error",s,"font",f"{script}: {font}",i)
            if contract.get("default_tracking") and r["tracking_pt"] not in (None,0):
                emit("error",s,"tracking",f"Explicit tracking {r['tracking_pt']:g}pt is nondefault",i)
            if contract.get("default_tracking") and r["tracking_pt"] is None:
                # Absence is usually default; it may also be inherited. We cannot certify it.
                emit("warning",s,"tracking_unresolved","No explicit tracking; confirm inherited/default style",i)
            permitted=role.get("allowed_sizes_pt")
            if "size_pt" in role:
                permitted=[role["size_pt"]]
            if permitted is not None:
                if size is None:
                    emit("warning",s,"role_size_unresolved","Cannot resolve inherited role size",i)
                elif size not in permitted:
                    emit("error",s,"role_size",f"Expected {permitted}, got {size:g}pt",i)
            for field in ("bold","color"):
                if field not in role:
                    continue
                val=r[field]; want=role[field]
                if field=="color" and isinstance(want,str):
                    want=want.lstrip("#").upper()
                if val is None:
                    emit("warning",s,"role_"+field+"_unresolved","Style not explicitly resolved",i)
                elif val!=want:
                    emit("error",s,"role_"+field,f"Expected {want}, got {val}",i)
    for key,e in expected.items():
        if key not in seen:
            emit("error",e,"missing_object","Mapped text shape absent")
    return {"slide_count":slide_count,"text_shape_count":len(shapes),
            "errors":sum(i["level"]=="error" for i in issues),
            "warnings":sum(i["level"]=="warning" for i in issues),
            "issues":issues,"shapes":shapes,
            "limits":"Explicit text shape properties and common theme color references only; table cells, grouped semantic roles, complex inheritance, rendered layout and edit behavior require additional review."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pptx",type=Path)
    p.add_argument("--contract",type=Path)
    p.add_argument("--report",type=Path)
    a=p.parse_args()
    if a.report and a.report.resolve()==a.pptx.resolve():
        p.error("report must not overwrite input PPTX")
    try:
        contract=json.loads(a.contract.read_text(encoding="utf-8")) if a.contract else {}
        report=audit(a.pptx,contract)
        out=json.dumps(report,ensure_ascii=False,indent=2)
        if a.report:
            a.report.write_text(out+"\n",encoding="utf-8")
            print(f"{report['slide_count']} slides, {report['text_shape_count']} text shapes, {report['errors']} errors, {report['warnings']} warnings")
        else:
            print(out)
        return 2 if report["errors"] else 0
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"Audit failed: {e}",file=sys.stderr)
        return 1
if __name__=="__main__":
    raise SystemExit(main())

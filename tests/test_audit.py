import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

spec=importlib.util.spec_from_file_location("audit_pptx",Path(__file__).resolve().parents[1]/"scripts/audit_pptx.py")
audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)

P="http://schemas.openxmlformats.org/presentationml/2006/main"
A="http://schemas.openxmlformats.org/drawingml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL="http://schemas.openxmlformats.org/package/2006/relationships"

def fixture(path,size=2800,bold=1,tracking=0,word="Example",font="Microsoft YaHei",color="102547"):
    with zipfile.ZipFile(path,"w") as z:
        z.writestr("ppt/presentation.xml",f'<p:presentation xmlns:p="{P}" xmlns:r="{R}"><p:sldIdLst><p:sldId id="256" r:id="rId3"/></p:sldIdLst></p:presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels",f'<Relationships xmlns="{REL}"><Relationship Id="rId3" Target="slides/slide7.xml"/></Relationships>')
        z.writestr("ppt/slides/slide7.xml",f'<p:sld xmlns:p="{P}" xmlns:a="{A}"><p:cSld><p:spTree><p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/></p:nvSpPr><p:txBody><a:bodyPr/><a:p><a:r><a:rPr sz="{size}" b="{bold}" spc="{tracking}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="{font}"/></a:rPr><a:t>{word}</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld></p:sld>')
    return path

C={"allowed_fonts":["Microsoft YaHei"],"size_step_pt":2,"default_tracking":True,
   "roles":{"title":{"size_pt":28,"bold":True,"color":"102547"}},
   "objects":[{"slide":1,"id":2,"role":"title","expected_text":"Example"}]}

class AuditTests(unittest.TestCase):
    def test_passing_and_slide_order(self):
        with tempfile.TemporaryDirectory() as d:
            result=audit.audit(fixture(Path(d)/"a.pptx"),C)
            self.assertEqual(result["errors"],0)
            self.assertEqual(result["shapes"][0]["slide"],1)
            self.assertEqual(result["text_shape_count"],1)
    def test_reports_bad_styles_and_text(self):
        with tempfile.TemporaryDirectory() as d:
            p=fixture(Path(d)/"b.pptx",size=2750,bold=0,tracking=-50,word="Changed",font="Arial",color="FFFFFF")
            result=audit.audit(p,C)
            rules={i["rule"] for i in result["issues"] if i["level"]=="error"}
            self.assertTrue({"size_step","font","tracking","role_size","role_bold","role_color","source_text"}<=rules)
    def test_missing_objects(self):
        with tempfile.TemporaryDirectory() as d:
            p=fixture(Path(d)/"c.pptx")
            c={**C,"objects":[{"slide":1,"id":5,"role":"title"}]}
            result=audit.audit(p,c)
            self.assertTrue(any(i["rule"]=="missing_object" for i in result["issues"]))
    def test_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=fixture(Path(d)/"d.pptx")
            before=p.read_bytes()
            audit.audit(p,C)
            self.assertEqual(p.read_bytes(),before)
if __name__=="__main__":
    unittest.main()

import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.dom import minidom
import importlib.util

spec=importlib.util.spec_from_file_location("theme_palette",Path(__file__).resolve().parents[1]/"scripts/theme_palette.py")
theme=importlib.util.module_from_spec(spec);spec.loader.exec_module(theme)

def fixture(path):
    base=''.join(f'<a:{s}><a:srgbClr val="AAAAAA"/></a:{s}>' for s in theme.SLOTS)
    markup=f'<a:theme xmlns:a="{theme.A}" name="Original"><a:themeElements><a:clrScheme name="Original">{base}</a:clrScheme><a:fontScheme name="Do not change"/></a:themeElements></a:theme>'
    with zipfile.ZipFile(path,"w") as z:
        z.writestr("ppt/theme/theme1.xml",markup)
        z.writestr("ppt/theme/theme2.xml",markup)
        z.writestr("ppt/slides/slide1.xml",b"slide payload")
        z.writestr("ppt/media/image1.png",b"asset")
    return path

COLORS={slot:f"{i*100+17:06X}" for i,slot in enumerate(theme.SLOTS)}

class ThemeTests(unittest.TestCase):
    def test_all_slots_and_non_theme_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            src=fixture(Path(d)/"a.pptx");out=Path(d)/"b.pptx"
            before=src.read_bytes()
            result=theme.install_theme(src,out,{"name":"Editorial","theme_colors":COLORS})
            self.assertEqual(len(result["updated_theme_parts"]),2)
            self.assertEqual(src.read_bytes(),before)
            with zipfile.ZipFile(src) as a, zipfile.ZipFile(out) as b:
                for n in a.namelist():
                    if not n.startswith("ppt/theme/"):
                        self.assertEqual(a.read(n),b.read(n))
                doc=minidom.parseString(b.read("ppt/theme/theme1.xml"))
                scheme=doc.getElementsByTagNameNS(theme.A,"clrScheme")[0]
                self.assertEqual(scheme.getAttribute("name"),"Editorial")
                self.assertEqual(doc.getElementsByTagNameNS(theme.A,"fontScheme")[0].getAttribute("name"),"Do not change")
                for slot,value in COLORS.items():
                    self.assertEqual(theme.get_slot(scheme,slot).getElementsByTagNameNS(theme.A,"srgbClr")[0].getAttribute("val"),value)
    def test_only_selected_theme_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            src=fixture(Path(d)/"a.pptx");out=Path(d)/"b.pptx"
            theme.install_theme(src,out,COLORS,["ppt/theme/theme2.xml"])
            with zipfile.ZipFile(src) as a, zipfile.ZipFile(out) as b:
                self.assertEqual(a.read("ppt/theme/theme1.xml"),b.read("ppt/theme/theme1.xml"))
            with self.assertRaises(ValueError):
                theme.install_theme(src,out,COLORS)
            with self.assertRaises(ValueError):
                theme.install_theme(src,src,COLORS)
    def test_invalid_or_incomplete(self):
        with self.assertRaises(ValueError):
            theme.validated_palette({"accent1":"blue"})

if __name__=="__main__":
    unittest.main()

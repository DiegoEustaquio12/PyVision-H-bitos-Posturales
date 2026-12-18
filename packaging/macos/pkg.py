from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from PIL import Image
from io import BytesIO

out = Path(sys.argv[1])
resources = out / "resources"
resources.mkdir(exist_ok=True)
root = Path(__file__).resolve().parents[2]
logo = Image.open(root / "IU/pictures/logo3.png").convert("RGB").crop((31, 226, 999, 464))
logo.thumbnail((320, 100), Image.Resampling.LANCZOS)
buffer = BytesIO()
logo.save(buffer, format="PNG")
picture = buffer.getvalue().hex()
welcome = (
    r"{\rtf1\ansi\deff0{\fonttbl{\f0 Helvetica;}}"
    r"\f0\fs24 {\pict\pngblip"
    f"\\picw{logo.width}\\pich{logo.height}\\picwgoal4800\\pichgoal{int(4800 * logo.height / logo.width)} "
    + picture
    + r"}\par\par\b\fs32 Bienvenido a PyVision\b0\fs24\par\par "
    r"Este asistente instalar\'e1 PyVision en la carpeta Aplicaciones. "
    r"Pulsa Continuar para comenzar.\par}"
)
(resources / "Welcome.rtf").write_text(welcome)
(resources / "Conclusion.rtf").write_text(
    r"{\rtf1\ansi\deff0{\fonttbl{\f0 Helvetica;}}\f0\fs24 "
    r"PyVision se instal\'f3 en Aplicaciones. Ya puedes abrirla desde Finder.}"
)
distribution = ET.parse(out / "Distribution.xml")
script = distribution.getroot()
title = ET.Element("title")
title.text = "PyVision"
script.insert(0, title)
script.insert(1, ET.Element("welcome", {"file": "Welcome.rtf"}))
script.insert(2, ET.Element("conclusion", {"file": "Conclusion.rtf"}))
script.find("options").set("hostArchitectures", "arm64")
distribution.write(out / "Distribution.xml", encoding="utf-8", xml_declaration=True)

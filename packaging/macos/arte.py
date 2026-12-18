from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1])
logo = Image.open(root / "IU/pictures/logo3.png").convert("RGB")
icon = Image.new("RGB", (1024, 1024), "#18191d")
eye = logo.crop((29, 222, 424, 458))
eye.thumbnail((395, 236))
eye = eye.resize((768, 459), Image.Resampling.LANCZOS)
icon.paste(eye, (128, 283))
mask = Image.new("L", icon.size)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, 1023, 1023), radius=220, fill=255)
icon.putalpha(mask)
icon.save(out / "PyVision.icns")

bg = Image.new("RGB", (720, 460), "#15191e")
draw = ImageDraw.Draw(bg)
brand = logo.crop((31, 226, 999, 464))
brand.thumbnail((305, 80), Image.Resampling.LANCZOS)
bg.paste(brand, ((720 - brand.width) // 2, 38))
draw.line(((325, 233), (395, 233)), fill="#f2f4f6", width=5)
draw.line(((378, 216), (395, 233), (378, 250)), fill="#f2f4f6", width=5)
font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 25)
draw.text((360, 380), "Arrastra PyVision a Aplicaciones", font=font, fill="#f2f4f6", anchor="mm")
bg.save(out / "fondo.png")

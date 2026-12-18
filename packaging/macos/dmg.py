from pathlib import Path

app = Path(defines["app"])
files = [str(app)]
symlinks = {"Aplicaciones": "/Applications"}
window_rect = ((160, 160), (720, 460))
background = defines["background"]
icon_locations = {"PyVision.app": (211, 233), "Aplicaciones": (509, 233)}
icon_size = 105
text_size = 15
format = "UDZO"

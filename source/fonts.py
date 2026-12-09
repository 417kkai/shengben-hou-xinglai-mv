"""Pick local fonts for pixel art without embedding any font files."""
import os
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=None)
def font_path(style="bitmap"):
    fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    regular = [fonts / "simsun.ttc", fonts / "msyh.ttc", fonts / "simhei.ttf",
               Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
               Path("/System/Library/Fonts/PingFang.ttc")]
    choices = {
        "bitmap": regular,
        "display": [fonts / "simhei.ttf"],
        "title": [fonts / "msyh.ttc"],
        "bold_title": [fonts / "msyhbd.ttc"],
        "mono": [fonts / "consola.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")],
        "bold_mono": [fonts / "consolab.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")],
    }
    supplied = os.environ.get("MV_CJK_FONT")
    overrides = [Path(supplied)] if supplied else []
    if style.endswith("mono"):
        candidates = choices[style] + overrides + regular
    else:
        candidates = overrides + choices[style] + regular
    for path in candidates:
        if path.is_file():
            return str(path)
    raise FileNotFoundError("Set MV_CJK_FONT to the path of an installed Chinese .ttf/.ttc/.otf font.")

from PIL import Image, ImageDraw, ImageFont
from common import RES, SHOTS
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 15)
def shot(title, cmd, text, out, maxlines=None):
    lines = [l.rstrip() for l in text.splitlines()]
    if maxlines: lines = lines[:maxlines]
    w = max(len(l) for l in ([cmd] + lines)) * 9 + 50; h = (len(lines) + 2) * 21 + 62
    im = Image.new("RGB", (max(w, 700), h), "#1e1e1e"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 30], fill="#3a3a3a")
    for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]): d.ellipse([12+i*22, 9, 24+i*22, 21], fill=c)
    d.text((100, 6), title, fill="#cccccc", font=FONT)
    d.text((14, 44), "$ " + cmd, fill="#7ee787", font=FONT)
    for i, l in enumerate(lines): d.text((14, 44 + (i+1)*21), l, fill="#e6e6e6", font=FONT)
    im.save(SHOTS/out)
r = lambda n: (RES/n).read_text(encoding="utf-8")
shot("terminal — batch", "python src/s01_batch_history.py && python src/s03_batch_clean.py", r("01_batch_run.txt") + "\n" + r("03_clean_run.txt"), "run-batch.png")
shot("terminal — streaming", "python src/s02_stream_external.py", r("02_stream_run.txt"), "run-stream.png")
shot("terminal — forecast", "python src/s04_forecast.py", r("forecast_run.txt"), "run-forecast.png")
t = r("reliability_tco_run.txt").split("3. TCO")
shot("terminal — отказоустойчивость", "python src/s05_reliability_tco.py  (часть 1)", t[0], "run-reliability.png")
shot("terminal — TCO", "python src/s05_reliability_tco.py  (часть 2)", "3. TCO" + t[1], "run-tco.png")
shot("terminal — catalog", "python src/s06_catalog.py", r("catalog_run.txt"), "run-catalog.png")
print("терминальные скриншоты созданы")

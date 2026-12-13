from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SHOTS = ROOT / "screenshots"
RES = ROOT / "results"
for p in (DATA/"bronze", DATA/"silver", DATA/"gold", DATA/"stream", SHOTS, RES):
    p.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

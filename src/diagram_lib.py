from xml.sax.saxutils import escape
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from common import ROOT, plt as _p

KIND = {  # fill, stroke
    "source": ("#dae8fc", "#6c8ebf"), "process": ("#ffe6cc", "#d79b00"), "storage": ("#d5e8d4", "#82b366"),
    "ml": ("#e1d5e7", "#9673a6"), "quality": ("#fff2cc", "#d6b656"), "catalog": ("#f8cecc", "#b85450"),
    "owner": ("#ffffff", "#666666"), "gray": ("#f5f5f5", "#666666"),
}
class Diagram:
    def __init__(self, name, W, H, title):
        self.name, self.W, self.H, self.title = name, W, H, title
        self.zones, self.boxes, self.edges, self.texts = [], {}, [], []
    def zone(self, id, label, x, y, w, h, fill="#fafafa", stroke="#888888"):
        self.zones.append(dict(id=id, label=label, x=x, y=y, w=w, h=h, fill=fill, stroke=stroke)); return id
    def box(self, id, label, x, y, w=170, h=62, kind="process"):
        self.boxes[id] = dict(id=id, label=label, x=x, y=y, w=w, h=h, kind=kind); return id
    def edge(self, a, b, label="", dashed=False, color="#444444"):
        self.edges.append(dict(a=a, b=b, label=label, dashed=dashed, color=color))
    def legend(self, items, x, y):
        for i, (k, lab) in enumerate(items):
            self.box(f"lg{i}", lab, x + i*215, y, 205, 30, k)


    def drawio(self, path, extra_pages=None):
        c = []
        for z in self.zones:
            c.append(f'<mxCell id="{z["id"]}" parent="1" vertex="1" value="{escape(z["label"])}" style="rounded=1;whiteSpace=wrap;html=1;dashed=1;'
                     f'fillColor={z["fill"]};strokeColor={z["stroke"]};verticalAlign=top;align=left;spacingLeft=10;fontStyle=1;fontSize=13;arcSize=3;">'
                     f'<mxGeometry x="{z["x"]}" y="{z["y"]}" width="{z["w"]}" height="{z["h"]}" as="geometry"/></mxCell>')
        for b in self.boxes.values():
            f, s = KIND[b["kind"]]
            c.append(f'<mxCell id="{b["id"]}" parent="1" vertex="1" value="{escape(b["label"]).replace(chr(10), "&#xa;")}" style="rounded=1;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};fontSize=11;">'
                     f'<mxGeometry x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" as="geometry"/></mxCell>')
        for i, e in enumerate(self.edges):
            st = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;" + ("dashed=1;" if e["dashed"] else "") + f'strokeColor={e["color"]};fontSize=10;'
            c.append(f'<mxCell id="e{i}" parent="1" edge="1" source="{e["a"]}" target="{e["b"]}" value="{escape(e["label"])}" style="{st}">'
                     f'<mxGeometry relative="1" as="geometry"/></mxCell>')
        return (f'<diagram name="{escape(self.name)}" id="{self.name}"><mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" page="1" pageWidth="{self.W}" pageHeight="{self.H}">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(c)}</root></mxGraphModel></diagram>')


    def png(self, path):
        fig, ax = plt.subplots(figsize=(self.W/100, self.H/100), dpi=110)
        ax.set_xlim(0, self.W); ax.set_ylim(self.H, 0); ax.axis("off")
        ax.text(self.W/2, 22, self.title, ha="center", va="center", fontsize=15, fontweight="bold")
        for z in self.zones:
            ax.add_patch(FancyBboxPatch((z["x"], z["y"]), z["w"], z["h"], boxstyle="round,pad=0,rounding_size=8",
                         fc=z["fill"], ec=z["stroke"], ls="--", lw=1.3, zorder=0))
            ax.text(z["x"]+10, z["y"]+8, z["label"], ha="left", va="top", fontsize=10.5, fontweight="bold", color="#333", zorder=1)
        patches = {}
        for b in self.boxes.values():
            f, s = KIND[b["kind"]]
            p = FancyBboxPatch((b["x"], b["y"]), b["w"], b["h"], boxstyle="round,pad=0,rounding_size=7", fc=f, ec=s, lw=1.4, zorder=3)
            ax.add_patch(p); patches[b["id"]] = p
            ax.text(b["x"]+b["w"]/2, b["y"]+b["h"]/2, b["label"], ha="center", va="center", fontsize=8.6, zorder=4)
        for e in self.edges:
            A, B = self.boxes[e["a"]], self.boxes[e["b"]]
            pa, pb = (A["x"]+A["w"]/2, A["y"]+A["h"]/2), (B["x"]+B["w"]/2, B["y"]+B["h"]/2)
            ar = FancyArrowPatch(pa, pb, patchA=patches[e["a"]], patchB=patches[e["b"]], arrowstyle="-|>", mutation_scale=13,
                                 lw=1.3, color=e["color"], ls="--" if e["dashed"] else "-", shrinkA=2, shrinkB=2, zorder=2)
            ax.add_patch(ar)
            if e["label"]: ax.text((pa[0]+pb[0])/2, (pa[1]+pb[1])/2 - 6, e["label"], fontsize=7.8, ha="center", color="#222",
                                   bbox=dict(fc="white", ec="none", alpha=.85, pad=1), zorder=5)
        plt.savefig(path, bbox_inches="tight", dpi=110, facecolor="white"); plt.close(fig)

def write_drawio(path, diagrams):
    open(path, "w", encoding="utf-8").write('<mxfile host="app.diagrams.net">' + "".join(d.drawio(None) for d in diagrams) + "</mxfile>")

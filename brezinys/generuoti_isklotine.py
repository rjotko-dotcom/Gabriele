"""
Vilniaus koncertų ir sporto rūmai – kūrybinių studijų tribūna.
Preliminari vidaus laiptų IŠKLOTINĖ (vaizdas iš arenos), M 1:100, lapas A1.
Struktūra atkartoja koncepcinę vizualizaciją (foto 1): 6 stikliniai nameliai
(3 apačioje, 3 viršuje), 6 laiptų trasos, laiptuotos darbo / poilsio terasos.

Brėžinys braižomas modelio erdvėje 1:1 (vienetai – mm).
Rėmelis ir spaudas modelyje padidinti 100 kartų (A1 841×594 mm -> 84100×59400),
todėl spausdinant 1:100 gaunamas A1 lapas.

Paleidimas:  python3 generuoti_isklotine.py
Rezultatas:  VKSR_laiptu_isklotine_prelim.dxf
"""
import ezdxf
from ezdxf.enums import TextEntityAlignment

# ---------------------------------------------------------------- parametrai
W = 48000                 # tribūnos plotis išilgai arenos
LV_ARENA = 0
# terasų lygiai (kaip foto: apatinė namelių eilė, 3 darbo terasos, viršutinė namelių eilė)
TIERS = [1200, 4400, 7600, 10400, 13000]
LV_TOP = TIERS[-1]        # viršutinė terasa / koridorius su įėjimais iš fojė
LV_ROOF = 19350           # stogo konstrukcijų apačia (≈129 mm maketo × 150)
SLAB = 300

# laiptų trasos (perpendikuliarios arenai; foto perspektyvoje šoninės atrodo įstrižos)
# (x kairė briauna, plotis)
STAIRS = [(600, 1500), (4000, 2500), (17000, 1500), (21000, 1500), (32000, 1500), (45900, 1500)]
# pakopų skaičius kiekvienam aukščių intervalui
RISERS = {(0, 1200): 7, (1200, 4400): 18, (4400, 7600): 18, (7600, 10400): 16, (10400, 13000): 15}

STUDIO = {  # plotis, aukštis, aukštų sk.
    "L": (5000, 3200, 1),
    "M": (4000, 3200, 1),
    "S": (3000, 6400, 2),
}
AREA = {"L": "5000×5000 · 25 m²", "M": "4000×4000 · 16 m²", "S": "3000×3000 · 2×9 m²"}

# 6 nameliai – vietos pagal foto 1: (žyma, tipas, x, lygis)
STUDIOS = [
    ("L-01", "L", 7500, 1200),    # apačia kairė
    ("M-01", "M", 26500, 1200),   # apačia centras
    ("S-01", "S", 38000, 1200),   # apačia dešinė (2 aukštų)
    ("L-02", "L", 11000, 13000),  # viršus kairė
    ("M-02", "M", 24500, 13000),  # viršus centras
    ("M-03", "M", 35000, 13000),  # viršus dešinė
]
# poilsio zonos (kitur terasose – bendro darbo stalai, kaip foto)
REST = [
    (1200, 13000, 16800, "sofa"),
    (4400, 7000, 12000, "sofa"),
    (7600, 23000, 31500, "apvali"),
    (10400, 38500, 45500, "sofa"),
]

# ---------------------------------------------------------------- dokumentas
doc = ezdxf.new("R2013", setup=True)
doc.units = ezdxf.units.MM
doc.header["$INSUNITS"] = 4
doc.header["$LTSCALE"] = 50
doc.header["$MEASUREMENT"] = 1
msp = doc.modelspace()

doc.styles.add("LT", font="DejaVuSans.ttf")
doc.styles.add("LT_B", font="DejaVuSans-Bold.ttf")

LAYERS = {
    # vardas: (spalva ACI, linijos storis 1/100 mm, linijos tipas)
    "A-KONTURAS":   (7, 50, "CONTINUOUS"),
    "A-GRINDYS":    (7, 70, "CONTINUOUS"),
    "A-TERASOS":    (7, 35, "CONTINUOUS"),
    "A-LAIPTAI":    (1, 25, "CONTINUOUS"),
    "A-TUREKLAI":   (8, 18, "CONTINUOUS"),
    "A-STUDIJOS":   (5, 35, "CONTINUOUS"),
    "A-STIKLAS":    (4, 13, "CONTINUOUS"),
    "A-DURYS":      (6, 18, "CONTINUOUS"),
    "A-INTERJERAS": (8, 13, "DASHED"),
    "A-POILSIS":    (30, 18, "CONTINUOUS"),
    "A-AUGALAI":    (3, 13, "CONTINUOUS"),
    "A-UZPILDAS":   (8, 9, "CONTINUOUS"),
    "A-NEMATOMA":   (8, 13, "HIDDEN"),
    "A-MATMENYS":   (7, 13, "CONTINUOUS"),
    "A-ZYMOS":      (7, 18, "CONTINUOUS"),
    "A-TEKSTAS":    (7, 18, "CONTINUOUS"),
    "A-REMELIS":    (7, 70, "CONTINUOUS"),
    "A-SPAUDAS":    (7, 25, "CONTINUOUS"),
}
for name, (col, lw, lt) in LAYERS.items():
    doc.layers.add(name, color=col, lineweight=lw, linetype=lt)

# matmenų stilius 1:100
ds = doc.dimstyles.new("LT_1-100")
ds.dxf.dimtxsty = "LT"
ds.dxf.dimtxt = 200
ds.dxf.dimasz = 150
ds.dxf.dimblk = "ARCHTICK"
ds.dxf.dimexe = 150
ds.dxf.dimexo = 150
ds.dxf.dimgap = 80
ds.dxf.dimdec = 0
ds.dxf.dimclrd = 7
ds.dxf.dimclre = 7
ds.dxf.dimclrt = 7
ds.dxf.dimtad = 1
ds.dxf.dimtih = 0
ds.dxf.dimtoh = 0
ds.dxf.dimlfac = 1
doc.header["$DIMSTYLE"] = "LT_1-100"


# ---------------------------------------------------------------- pagalbinės
def line(p1, p2, layer, **kw):
    return msp.add_line(p1, p2, dxfattribs={"layer": layer, **kw})


def rect(x, y, w, h, layer, **kw):
    return msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
                              close=True, dxfattribs={"layer": layer, **kw})


def text(s, x, y, h=200, layer="A-TEKSTAS", align="MIDDLE_CENTER", style="LT", rot=0):
    t = msp.add_text(s, height=h, rotation=rot,
                     dxfattribs={"layer": layer, "style": style})
    t.set_placement((x, y), align=TextEntityAlignment[align])
    return t


def mtext(s, x, y, h=200, width=10000, layer="A-TEKSTAS", attach=1, style="LT"):
    return msp.add_mtext(s, dxfattribs={"layer": layer, "char_height": h,
                                        "width": width, "insert": (x, y),
                                        "attachment_point": attach, "style": style})


def hatch_rect(x, y, w, h, pattern="ANSI31", scale=40, layer="A-UZPILDAS"):
    hh = msp.add_hatch(dxfattribs={"layer": layer})
    hh.set_pattern_fill(pattern, scale=scale)
    hh.paths.add_polyline_path([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    return hh


def hdim(x1, x2, y, base_y=None):
    d = msp.add_linear_dim(base=(x1, y), p1=(x1, base_y if base_y is not None else y),
                           p2=(x2, base_y if base_y is not None else y),
                           dimstyle="LT_1-100", dxfattribs={"layer": "A-MATMENYS"})
    d.render()


def vdim(y1, y2, x, base_x=None):
    bx = base_x if base_x is not None else x
    d = msp.add_linear_dim(base=(x, y1), p1=(bx, y1), p2=(bx, y2), angle=90,
                           dimstyle="LT_1-100", dxfattribs={"layer": "A-MATMENYS"})
    d.render()


def level_mark(x, y, label, side="L", note=None):
    """Aukščio žyma: trikampis + lentynėlė + tekstas."""
    s = 250
    msp.add_lwpolyline([(x, y), (x - s / 2, y + s * 0.8), (x + s / 2, y + s * 0.8)],
                       close=True, dxfattribs={"layer": "A-ZYMOS"})
    tail = 2600 if side == "L" else -2600
    line((x, y + s * 0.8), (x - tail if side == "L" else x - tail, y + s * 0.8), "A-ZYMOS")
    tx = x - tail / 2
    text(label, tx, y + s * 0.8 + 80, 200, "A-ZYMOS", "BOTTOM_CENTER")
    if note:
        text(note, tx, y + s * 0.8 - 80, 140, "A-ZYMOS", "TOP_CENTER")
    line((x, y), (x + (300 if side == "L" else -300), y), "A-ZYMOS")


# ---------------------------------------------------------------- elementai
def stair_run(x, y0, y1, n_risers, STAIR_W=1500):
    """Laiptai žiūrint frontaliai – kiekviena pakopa matoma kaip juosta."""
    h = (y1 - y0) / n_risers
    for i in range(n_risers + 1):
        yy = y0 + i * h
        line((x, yy), (x + STAIR_W, yy), "A-LAIPTAI")
    # pakopos priekinės briaunos (nosing) – plona antra linija
    for i in range(1, n_risers + 1):
        yy = y0 + i * h - 30
        line((x + 40, yy), (x + STAIR_W - 40, yy), "A-UZPILDAS")
    # šoninės sienelės / laikančios sijos
    line((x, y0), (x, y1), "A-LAIPTAI")
    line((x + STAIR_W, y0), (x + STAIR_W, y1), "A-LAIPTAI")
    # turėklai abiejose pusėse (h = 900 nuo pakopos)
    for xe in (x + 60, x + STAIR_W - 60):
        line((xe, y0 + 900), (xe, y1 + 900), "A-TUREKLAI")
        msp.add_circle((xe, y0 + 900), 30, dxfattribs={"layer": "A-TUREKLAI"})
        msp.add_circle((xe, y1 + 900), 30, dxfattribs={"layer": "A-TUREKLAI"})
    # kilimo kryptis
    mid = x + STAIR_W / 2
    if y1 - y0 > 2500:
        line((mid, y0 + 300), (mid, y1 - 300), "A-ZYMOS")
        msp.add_lwpolyline([(mid - 90, y1 - 520), (mid, y1 - 300), (mid + 90, y1 - 520)],
                           dxfattribs={"layer": "A-ZYMOS"})
        msp.add_circle((mid, y0 + 300), 50, dxfattribs={"layer": "A-ZYMOS"})
    return h


def studio(kind, x, y, idx):
    w, h, floors = STUDIO[kind]
    t = 100  # rėmo profilis
    rect(x, y, w, h, "A-STUDIJOS")
    rect(x + t, y + t, w - 2 * t, h - 2 * t, "A-STUDIJOS")
    hatch_rect(x, y + h - t, w, t, "SOLID", 1, "A-STUDIJOS")  # stogo briauna
    fh = h / floors
    door_w, door_h = 1000, 2200
    for f in range(floors):
        fy = y + f * fh
        if f > 0:  # tarpaukštinė plokštė
            rect(x + t, fy - 100, w - 2 * t, 200, "A-STUDIJOS")
            hatch_rect(x + t, fy - 100, w - 2 * t, 200, "ANSI31", 15)
        inner_y0 = fy + (t if f == 0 else 100)
        inner_y1 = fy + fh - (t if f == floors - 1 else 100)
        # durys – tik pirmame aukšte, dešinėje pusėje
        if f == 0:
            dx = x + w - t - 300 - door_w
            rect(dx, fy + t, door_w, door_h, "A-DURYS")
            line((dx + door_w - 120, fy + t + 950), (dx + door_w - 120, fy + t + 1250), "A-DURYS")
            # įstiklinimo skaidymas
            mull = [x + t]
            nx = max(1, round((dx - x - t) / 1200))
            for i in range(1, nx):
                mull.append(x + t + i * (dx - x - t) / nx)
            for mx in mull[1:]:
                line((mx, inner_y0), (mx, inner_y1), "A-STIKLAS")
            line((dx, inner_y0), (dx, inner_y1), "A-STIKLAS")
            line((dx + door_w, inner_y0), (dx + door_w, inner_y1), "A-STIKLAS")
            line((dx, fy + t + door_h), (dx + door_w, fy + t + door_h), "A-STIKLAS")
            line((x + t, fy + t + door_h), (dx, fy + t + door_h), "A-STIKLAS")
            # vidaus baldai – stalas su kėdėmis (punktyru)
            tx0 = x + 500
            tw = min(1800, dx - x - 900)
            if tw > 700:
                rect(tx0, fy + t + 720, tw, 40, "A-INTERJERAS")
                line((tx0 + 80, fy + t), (tx0 + 80, fy + t + 720), "A-INTERJERAS")
                line((tx0 + tw - 80, fy + t), (tx0 + tw - 80, fy + t + 720), "A-INTERJERAS")
        else:
            nx = max(1, round((w - 2 * t) / 1200))
            for i in range(1, nx):
                mx = x + t + i * (w - 2 * t) / nx
                line((mx, inner_y0), (mx, inner_y1), "A-STIKLAS")
        # šviestuvas – žiedas (kaip foto)
        lamp_y = fy + fh - 1100
        msp.add_ellipse((x + w / 2, lamp_y), major_axis=(min(700, w / 5), 0), ratio=0.18,
                        dxfattribs={"layer": "A-INTERJERAS"})
        line((x + w / 2, lamp_y), (x + w / 2, fy + fh - (t if f == floors - 1 else 100)),
             "A-INTERJERAS")
    if floors == 2:  # vidiniai laipteliai į antresolę
        sx0, sy0 = x + 350, y + t
        steps = 12
        rise = (fh - t) / steps
        run = (w * 0.45) / steps
        pts = []
        for i in range(steps):
            pts += [(sx0 + i * run, sy0 + i * rise), (sx0 + i * run, sy0 + (i + 1) * rise)]
        pts.append((sx0 + steps * run, sy0 + steps * rise))
        msp.add_lwpolyline(pts, dxfattribs={"layer": "A-INTERJERAS"})
    # žymėjimas
    tag = idx
    ty = y + h - 330
    rect(x + w / 2 - 550, ty - 180, 1100, 360, "A-TEKSTAS")
    text(tag, x + w / 2, ty, 220, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
    text(AREA[kind], x + w / 2, ty - 400, 160, "A-TEKSTAS")


def sofa(x0, x1, y):
    w = x1 - x0
    sw = min(2400, w - 600)
    sx = x0 + (w - sw) / 2
    # sėdimoji dalis + atlošas + porankiai
    rect(sx, y + 100, sw, 350, "A-POILSIS")
    rect(sx + 150, y + 450, sw - 300, 400, "A-POILSIS")
    rect(sx, y + 100, 150, 550, "A-POILSIS")
    rect(sx + sw - 150, y + 100, 150, 550, "A-POILSIS")
    for k in (sx + 100, sx + sw - 100):
        line((k, y), (k, y + 100), "A-POILSIS")
    # žemas staliukas
    if w > 3200:
        pass
    plant(x0 + 300, y)
    plant(x1 - 300, y)
    # toršeras
    lx = sx + sw + 150 if x1 - (sx + sw) > 450 else None
    if lx:
        line((lx, y), (lx, y + 1700), "A-POILSIS")
        msp.add_lwpolyline([(lx - 200, y + 1700), (lx + 200, y + 1700), (lx + 120, y + 1950),
                            (lx - 120, y + 1950)], close=True, dxfattribs={"layer": "A-POILSIS"})


def round_sofa(x0, x1, y):
    """Įleista apvali sofa – centrinė susitikimų erdvė (vaizdas iš priekio)."""
    cx = (x0 + x1) / 2
    r = min(2600, (x1 - x0) / 2 - 500)
    # įgilinimas (nematoma linija – 450 mm žemiau terasos)
    msp.add_lwpolyline([(cx - r - 200, y), (cx - r - 200, y - 450), (cx + r + 200, y - 450),
                        (cx + r + 200, y)], dxfattribs={"layer": "A-NEMATOMA"})
    # sėdynė ir lenktas atlošas
    rect(cx - r, y - 450, 2 * r, 450 + 0, "A-POILSIS")
    msp.add_arc((cx, y - 450), radius=r, start_angle=10, end_angle=170,
                dxfattribs={"layer": "A-NEMATOMA"})
    msp.add_lwpolyline([(cx - r, y), (cx - r, y + 350), (cx + r, y + 350), (cx + r, y)],
                       dxfattribs={"layer": "A-POILSIS"})
    # pagalvėlės
    n = max(2, int(2 * r / 900))
    for i in range(n):
        px = cx - r + (i + 0.5) * (2 * r / n)
        msp.add_ellipse((px, y + 200), major_axis=(300, 0), ratio=0.4,
                        dxfattribs={"layer": "A-POILSIS"})
    # apskritas staliukas centre
    rect(cx - 400, y + 350, 800, 60, "A-POILSIS")
    line((cx, y), (cx, y + 350), "A-POILSIS")
    # pakabinamas šviestuvas
    msp.add_ellipse((cx, y + 2700), major_axis=(900, 0), ratio=0.15,
                    dxfattribs={"layer": "A-INTERJERAS"})
    line((cx, y + 2700), (cx, y + 3400), "A-INTERJERAS")
    plant(x0 + 350, y)
    plant(x1 - 350, y)
    text("POILSIO ZONA", cx, y + 1500, 180, "A-TEKSTAS")
    text("(įleista apvali sofa)", cx, y + 1250, 130, "A-TEKSTAS")


def plant(x, y, big=False):
    pw = 600 if not big else 900
    msp.add_lwpolyline([(x - pw / 2, y), (x + pw / 2, y), (x + pw / 2 + 50, y + 500),
                        (x - pw / 2 - 50, y + 500)], close=True,
                       dxfattribs={"layer": "A-AUGALAI"})
    for dx, dy, r in ((-150, 800, 280), (150, 850, 300), (0, 1150, 330), (-280, 1050, 200),
                      (280, 1100, 220)):
        msp.add_circle((x + dx, y + dy), r, dxfattribs={"layer": "A-AUGALAI"})


def planter_strip(x0, x1, y):
    """Žemas augalų lovelis terasos krašte (kaip foto)."""
    rect(x0, y, x1 - x0, 450, "A-AUGALAI")
    k = x0 + 250
    while k < x1 - 200:
        msp.add_arc((k, y + 450), 230, 0, 180, dxfattribs={"layer": "A-AUGALAI"})
        k += 380


def railing(x0, x1, y):
    """Stiklinis turėklas h=1100 terasos krašte."""
    line((x0, y + 1100), (x1, y + 1100), "A-TUREKLAI")
    line((x0, y + 1050), (x1, y + 1050), "A-TUREKLAI")
    k = x0
    while k <= x1 + 1:
        line((k, y), (k, y + 1100), "A-TUREKLAI")
        k += 1500




def desk_row(x0, x1, y):
    """Bendro darbo stalų eilė (kaip foto): stalai su kompiuteriais ir kėdėmis."""
    mod = 1800
    n = int((x1 - x0) // mod)
    if n < 1:
        return
    off = x0 + ((x1 - x0) - n * mod) / 2
    for i in range(n):
        tx = off + i * mod + 150
        tw = mod - 300
        rect(tx, y + 720, tw, 40, "A-POILSIS")                       # stalviršis
        line((tx + 60, y), (tx + 60, y + 720), "A-POILSIS")
        line((tx + tw - 60, y), (tx + tw - 60, y + 720), "A-POILSIS")
        # nešiojamas kompiuteris
        msp.add_lwpolyline([(tx + tw / 2 - 180, y + 760), (tx + tw / 2 - 150, y + 990),
                            (tx + tw / 2 + 150, y + 990), (tx + tw / 2 + 180, y + 760)],
                           dxfattribs={"layer": "A-INTERJERAS"})
        # kėdės
        for cx in (tx + tw * 0.25, tx + tw * 0.75):
            msp.add_lwpolyline([(cx - 220, y), (cx - 200, y + 450), (cx + 200, y + 450),
                                (cx + 220, y)], dxfattribs={"layer": "A-POILSIS"})
            rect(cx - 200, y + 450, 400, 450, "A-POILSIS")
    # stalinis šviestuvas virš eilės
    line((x0 + 200, y + 2300), (x1 - 200, y + 2300), "A-INTERJERAS")


def spans(x0, x1, cuts):
    """Atkarpa [x0,x1] be iškirpimų."""
    res = [(x0, x1)]
    for a, b in cuts:
        nxt = []
        for s, e in res:
            if b <= s or a >= e:
                nxt.append((s, e))
            else:
                if a > s:
                    nxt.append((s, a))
                if b < e:
                    nxt.append((b, e))
        res = nxt
    return [(s, e) for s, e in res if e - s > 1]


stair_cuts = [(x, x + w) for x, w in STAIRS]

# ---------------------------------------------------------------- BRAIŽYMAS
# arenos grindys
line((-3000, LV_ARENA), (W + 3000, LV_ARENA), "A-GRINDYS")
hatch_rect(-3000, -400, W + 6000, 400, "ANSI31", 60)
line((-3000, -400), (W + 3000, -400), "A-KONTURAS")

# galinės (šoninės) sienos su akustinėmis plokštėmis (kaip foto)
for xe in (-600, W):
    rect(xe, 0, 600, LV_ROOF, "A-KONTURAS")
    hatch_rect(xe, 0, 600, LV_ROOF, "ANSI31", 60)

# galinė siena viršutinėje terasoje ir stogas
line((0, LV_ROOF), (W, LV_ROOF), "A-NEMATOMA")
text("STOGO KONSTRUKCIJŲ APAČIA (esama, tikslinti)", W / 2, LV_ROOF + 200, 180,
     "A-TEKSTAS", "BOTTOM_CENTER")
k = 0
while k < W:  # akustinės plokštės galinėje sienoje
    rect(k + 100, LV_TOP + 3600, 2800, 1500, "A-UZPILDAS")
    k += 3000

# studijų x ribos kiekviename lygyje (S užima du lygius)
def studio_cuts(level):
    c = []
    for tag, kind, x, lv in STUDIOS:
        w, h, _ = STUDIO[kind]
        if lv == level:
            c.append((x, x + w))
    return c

def s_through(level):
    """Dviaukščiai nameliai, kertantys aukštesnę terasą."""
    c = []
    for tag, kind, x, lv in STUDIOS:
        w, h, _ = STUDIO[kind]
        if lv < level < lv + h:
            c.append((x, x + w))
    return c

# podiumas iki I terasos
for a, b in spans(0, W, stair_cuts):
    rect(a, 0, b - a, TIERS[0] - SLAB, "A-TERASOS")
    hatch_rect(a, 0, b - a, TIERS[0] - SLAB, "AR-CONC", 2)

for lv in TIERS:
    # plokštės briauna
    for a, b in spans(0, W, stair_cuts + s_through(lv)):
        rect(a, lv - SLAB, b - a, SLAB, "A-TERASOS")
        hatch_rect(a, lv - SLAB, b - a, SLAB, "ANSI31", 25)
    # atviros terasos dalys (be laiptų ir namelių)
    free = spans(0, W, stair_cuts + studio_cuts(lv) + s_through(lv))
    rest_here = [(x0, x1, t) for l, x0, x1, t in REST if l == lv]
    for a, b in free:
        if lv != TIERS[0]:
            railing(a + 100, b - 100, lv)
        planter_strip(a + 150, b - 150, lv) if lv == TIERS[0] else None
        work = spans(a, b, [(x0, x1) for x0, x1, _ in rest_here])
        for c, d in work:
            if d - c >= 1600:
                if d - c > 2600:
                    plant(c + 450, lv, big=True)
                    desk_row(c + 900, d - 300, lv)
                else:
                    desk_row(c + 100, d - 100, lv)
            elif d - c >= 900:
                plant((c + d) / 2, lv)
    for x0, x1, t in rest_here:
        if t == "sofa":
            sofa(x0, x1, lv)
            text("POILSIO ZONA", (x0 + x1) / 2, lv + 2400, 170, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
        else:
            round_sofa(x0, x1, lv)

# laiptai
levels = [LV_ARENA] + TIERS
for sx, sw in STAIRS:
    for y0, y1 in zip(levels, levels[1:]):
        stair_run(sx, y0, y1, RISERS[(y0, y1)], sw)
    for lv in TIERS:
        line((sx, lv), (sx + sw, lv), "A-TERASOS", lineweight=50)

for i, (sx, sw) in enumerate(STAIRS, 1):
    cx = sx + sw / 2
    msp.add_circle((cx, LV_ROOF - 1200), 380, dxfattribs={"layer": "A-TEKSTAS"})
    text(f"LT-{i}", cx, LV_ROOF - 1200, 220, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
    line((cx, LV_ROOF - 1580), (cx, LV_TOP + 2600), "A-NEMATOMA")

# įėjimai iš fojė viršutinėje terasoje (galinėje sienoje ties laiptų trasomis)
for sx, sw in STAIRS:
    dx = sx + sw / 2 - 900
    rect(dx, LV_TOP, 1800, 2400, "A-DURYS")
    line((dx + 900, LV_TOP), (dx + 900, LV_TOP + 2400), "A-DURYS")
    for kx in (dx + 780, dx + 1020):
        line((kx, LV_TOP + 950), (kx, LV_TOP + 1250), "A-DURYS")
    rect(dx + 500, LV_TOP + 2500, 800, 250, "A-DURYS")   # išėjimo ženklas
text("ĮĖJIMAS IŠ FOJĖ", 19750, LV_TOP + 1200, 220, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
text("(galinėje sienoje,", 19750, LV_TOP + 800, 150, "A-TEKSTAS")
text("ties kiekviena laiptų trasa)", 19750, LV_TOP + 550, 150, "A-TEKSTAS")

# įėjimai iš arenos
for sx, sw in STAIRS:
    cx = sx + sw / 2
    msp.add_lwpolyline([(cx - 120, -1000), (cx, -700), (cx + 120, -1000)],
                       dxfattribs={"layer": "A-ZYMOS"})
    line((cx, -1700), (cx, -700), "A-ZYMOS")
text("ĮĖJIMAI IŠ ARENOS (laiptų pradžia, ±0.000)", W / 2, -1300, 200, "A-TEKSTAS",
     "MIDDLE_CENTER", "LT_B")

# nameliai
for tag, kind, x, lv in STUDIOS:
    studio(kind, x, lv, tag)
    w, h, _ = STUDIO[kind]
    if lv == LV_TOP:
        hdim(x, x + w, lv + h + 700, lv + h)

# terasų pavadinimai
names = {1200: "I TERASA – nameliai L-01, M-01, S-01",
         4400: "II TERASA – darbo / poilsio zona",
         7600: "III TERASA – darbo / poilsio zona",
         10400: "IV TERASA – darbo / poilsio zona",
         13000: "V TERASA – nameliai L-02, M-02, M-03"}
for lv, n in names.items():
    text(n, -3800, lv + 1400, 170, "A-TEKSTAS", "MIDDLE_RIGHT", "LT_B")

# aukščio žymos
marks = [(0, "±0.000")] + [(lv, f"+{lv/1000:.3f}") for lv in TIERS] + \
        [(16200, "+16.200"), (LV_ROOF, "+19.350")]
for lv, lab in marks:
    level_mark(-700, lv, lab, "L")
    level_mark(W + 700, lv, lab, "R")

# ---------------------------------------------------------------- matmenys
chain = [0]
for sx, sw in STAIRS:
    chain += [sx, sx + sw]
chain.append(W)
for a, b in zip(chain, chain[1:]):
    hdim(a, b, -2600, 0)
hdim(0, W, -3700, 0)
lv_chain = [0] + TIERS + [16200, LV_ROOF]
for a, b in zip(lv_chain, lv_chain[1:]):
    vdim(a, b, W + 4200, W + 600)
vdim(0, LV_TOP, W + 5400, W + 600)

mtext("LAIPTŲ TRASOS LT-1…LT-6\\P"
      "LT-2 plotis 2500 mm, kitų – 1500 mm\\P"
      "±0.000→+1.200: 7 pak. ×171\\P"
      "+1.200→+4.400: 18 pak. ×178\\P"
      "+4.400→+7.600: 18 pak. ×178\\P"
      "+7.600→+10.400: 16 pak. ×175\\P"
      "+10.400→+13.000: 15 pak. ×173\\P"
      "Kiekvienoje terasoje – aikštelė",
      46600, -7000, 190, 9000)

text("IŠKLOTINĖ A–A  (vaizdas iš arenos į tribūną)", W / 2, 24200, 500, "A-TEKSTAS",
     "MIDDLE_CENTER", "LT_B")
text("M 1:100", W / 2, 23400, 300, "A-TEKSTAS")

# ---------------------------------------------------------------- schema – pjūvis (M 1:200)
SX, SY = -11000, -22500
kk = 0.5
def P(x, y):
    return (SX + x * kk, SY + y * kk)

msp.add_lwpolyline([P(-2000, 0), P(0, 0), P(22000, 16200), P(26000, 16200)],
                   dxfattribs={"layer": "A-NEMATOMA"})
depths = [6000, 4000, 4000, 3000, 5000]   # terasų gyliai
prof = [(-2000, 0), (0, 0)]
d = 0
for lv, dep in zip(TIERS, depths):
    prof += [(d, lv), (d + dep, lv)]
    d += dep
prof += [(d, LV_TOP + 3200 + 2400), (d + 3000, LV_TOP + 3200 + 2400)]
msp.add_lwpolyline([P(*p) for p in prof], dxfattribs={"layer": "A-KONTURAS", "lineweight": 50})
# nameliai pjūvyje
msp.add_lwpolyline([P(500, 1200), P(5500, 1200), P(5500, 4400), P(500, 4400)], close=True,
                   dxfattribs={"layer": "A-STUDIJOS"})
msp.add_lwpolyline([P(17500, 13000), P(21500, 13000), P(21500, 16200), P(17500, 16200)],
                   close=True, dxfattribs={"layer": "A-STUDIJOS"})
text("L / M / S", *P(3000, 2800), 180, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
text("L / M", *P(19500, 14600), 180, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
# laiptų linija
pts = [(-2100, 0), (0, 1200)]
d = 0
for lv, dep, nlv in zip(TIERS, depths, TIERS[1:]):
    pts += [(d + dep - 4000 if dep > 4000 else d, lv), (d + dep, nlv)]
    d += dep
msp.add_lwpolyline([P(*p) for p in pts], dxfattribs={"layer": "A-LAIPTAI"})
msp.add_lwpolyline([P(-6000, 19350), P(26000, 22500)], dxfattribs={"layer": "A-NEMATOMA"})
for yy in (2500, 14000):
    msp.add_lwpolyline([P(-5500, yy), P(-3000, yy)], dxfattribs={"layer": "A-ZYMOS"})
    msp.add_lwpolyline([P(-3400, yy + 300), P(-3000, yy), P(-3400, yy - 300)],
                       dxfattribs={"layer": "A-ZYMOS"})
    text("A", *P(-6100, yy), 220, "A-ZYMOS", "MIDDLE_CENTER", "LT_B")
text("ARENA", *P(-3000, -900), 160, "A-TEKSTAS")
text("FOJĖ", *P(24500, 17000), 160, "A-TEKSTAS")
text("SCHEMA – TRIBŪNOS PJŪVIS  M 1:200", *P(10000, 25000), 260, "A-TEKSTAS",
     "MIDDLE_CENTER", "LT_B")
text("punktyru – esamas tribūnos nuolydis", *P(10000, 23700), 150, "A-TEKSTAS")

# ---------------------------------------------------------------- rėmelis, legenda, spaudas
FX0, FY0 = -19000, -32000
FW, FH = 84100, 59400
rect(FX0, FY0, FW, FH, "A-REMELIS", lineweight=25)
rect(FX0 + 2000, FY0 + 500, FW - 2500, FH - 1000, "A-REMELIS")

notes = (
    "PASTABOS\\P"
    "1. Brėžinys PRELIMINARUS, struktūra atkartoja koncepcinę vizualizaciją: 6 stikliniai "
    "nameliai (3 apatinėje ir 3 viršutinėje terasoje), 6 laiptų trasos, tarpinės terasos – "
    "bendro darbo ir poilsio zonos su želdiniais.\\P"
    "2. Pastato matmenys gauti iš maketo pjūvio (bazė 600 mm), priimant mastelį 1:150; "
    "tribūnos plotis priimtas ≈48 m. Visus matmenis tikslinti vietoje.\\P"
    "3. Nameliai: L 5000×5000×3200 (25 m²), M 4000×4000×3200 (16 m²), "
    "S 3000×3000×6400, 2 aukštų (2×9 m²).\\P"
    "4. Laiptų pakopa h≈175 mm; turėklai h=900 mm, terasų stikliniai aptvarai h=1100 mm.\\P"
    "5. Prieinamumui numatyti liftą / keltuvą (vieta tikslinama kitame etape).\\P"
    "6. Evakuacijos keliai ir laiptų plotis tikslinami pagal STR."
)
mtext(notes, 9000, -7000, 190, 22000)

LGX, LGY = 33500, -7200
text("SUTARTINIAI ŽYMĖJIMAI", LGX, LGY, 220, "A-TEKSTAS", "MIDDLE_LEFT", "LT_B")
leg = [("A-STUDIJOS", "Namelių karkasas"), ("A-STIKLAS", "Įstiklinimas"),
       ("A-LAIPTAI", "Laiptai (pakopos)"), ("A-TUREKLAI", "Turėklai, aptvarai"),
       ("A-POILSIS", "Baldai (stalai, sofos)"), ("A-AUGALAI", "Želdiniai"),
       ("A-NEMATOMA", "Nematomi / esami kontūrai")]
for i, (lay, lab) in enumerate(leg):
    yy = LGY - 700 - i * 550
    line((LGX, yy), (LGX + 1500, yy), lay)
    text(lab, LGX + 1900, yy, 180, "A-TEKSTAS", "MIDDLE_LEFT")

TBX, TBY = FX0 + FW - 500 - 18000, FY0 + 500
TBW, TBH = 18000, 5500
rect(TBX, TBY, TBW, TBH, "A-SPAUDAS", lineweight=50)
for r in (TBY + 1100, TBY + 2200, TBY + 3300, TBY + 4400):
    line((TBX, r), (TBX + TBW, r), "A-SPAUDAS")
line((TBX + 4000, TBY), (TBX + 4000, TBY + TBH), "A-SPAUDAS")
line((TBX + 12500, TBY), (TBX + 12500, TBY + 2200), "A-SPAUDAS")
cells = [
    (TBY + 4950, "Objektas", "VILNIAUS KONCERTŲ IR SPORTO RŪMAI"),
    (TBY + 3850, "Paskirtis", "Kūrybinių studijų tribūna arenoje"),
    (TBY + 2750, "Brėžinys", "VIDAUS LAIPTŲ IŠKLOTINĖ A–A (preliminari)"),
    (TBY + 1650, "Stadija", "KONCEPCIJA / PRELIMINARUS"),
    (TBY + 550, "Parengė", "______________"),
]
for cy, lab, val in cells:
    text(lab, TBX + 200, cy, 180, "A-SPAUDAS", "MIDDLE_LEFT")
    text(val, TBX + 4200, cy, 200, "A-SPAUDAS", "MIDDLE_LEFT", "LT_B")
text("M 1:100  |  A1", TBX + 12700, TBY + 1650, 180, "A-SPAUDAS", "MIDDLE_LEFT", "LT_B")
text("2026-11  |  Lapas 1/1", TBX + 12700, TBY + 550, 180, "A-SPAUDAS", "MIDDLE_LEFT")

out = "VKSR_laiptu_isklotine_prelim.dxf"
doc.saveas(out)
print("Išsaugota:", out)

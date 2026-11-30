"""
Vilniaus koncertų ir sporto rūmai – kūrybinių studijų tribūna.
Preliminari vidaus laiptų IŠKLOTINĖ (vaizdas iš arenos), M 1:100, lapas A1.

Brėžinys braižomas modelio erdvėje 1:1 (vienetai – mm).
Rėmelis ir spaudas modelyje padidinti 100 kartų (A1 841×594 mm -> 84100×59400),
todėl spausdinant / maketuojant 1:100 gaunamas A1 lapas.

Paleidimas:  python3 generuoti_isklotine.py
Rezultatas:  VKSR_laiptu_isklotine_prelim.dxf (+ PNG/PDF peržiūra)
"""
import math
import ezdxf
from ezdxf.enums import TextEntityAlignment

# ---------------------------------------------------------------- parametrai
W = 48000                 # tribūnos plotis išilgai arenos
LV_ARENA = 0
LV_T1 = 1200              # I terasa  – L studijos
LV_T2 = 5400              # II terasa – M studijos
LV_T3 = 9600              # III terasa – S (2 aukštų) studijos
LV_TOP = 16200            # viršutinis koridorius / fojė
LV_ROOF = 19350           # stogo konstrukcijų apačia (≈129 mm maketo × 150)
SLAB = 300                # terasos plokštės briauna
STAIR_W = 1500
STAIRS_X = [1000, 15500, 31000, 45500]   # laiptų trasų kairiosios briaunos

STUDIO = {  # plotis, aukštis, aukštų sk.
    "L": (5000, 3200, 1),
    "M": (4000, 3200, 1),
    "S": (3000, 6400, 2),
}
AREA = {"L": "25 m²", "M": "16 m²", "S": "2×9 m²"}

# studijų išdėstymas: (tipas, x)
T1_STUDIOS = [("L", 2500), ("L", 10500),
              ("L", 17000), ("L", 26000),
              ("L", 32500), ("L", 40500)]
T2_STUDIOS = [("M", 2500), ("M", 11500),
              ("M", 17500), ("M", 22000), ("M", 26500),
              ("M", 32500), ("M", 41500)]
T3_STUDIOS = [("S", 2500), ("S", 6000), ("S", 12500),
              ("S", 17500), ("S", 27500),
              ("S", 32500), ("S", 39000), ("S", 42500)]
# poilsio zonos: (x0, x1, lygis, tipas)
REST = [
    (7500, 10500, LV_T1, "sofa"),
    (22000, 26000, LV_T1, "apvali"),
    (37500, 40500, LV_T1, "sofa"),
    (6500, 11500, LV_T2, "apvali"),
    (36500, 41500, LV_T2, "apvali"),
    (9000, 12500, LV_T3, "sofa"),
    (20500, 27500, LV_T3, "apvali"),
    (35500, 39000, LV_T3, "sofa"),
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
def stair_run(x, y0, y1, n_risers, label_side=None):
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
        lamp_y = fy + fh - 600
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
    tag = f"{kind}-{idx:02d}"
    rect(x + w / 2 - 550, y + h + 120, 1100, 360, "A-TEKSTAS")
    text(tag, x + w / 2, y + h + 300, 220, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
    text(AREA[kind], x + w / 2, y + h - 380, 160, "A-TEKSTAS")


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


# ---------------------------------------------------------------- BRAIŽYMAS
# arenos grindys
line((-3000, LV_ARENA), (W + 3000, LV_ARENA), "A-GRINDYS")
hatch_rect(-3000, -400, W + 6000, 400, "ANSI31", 60)
line((-3000, -400), (W + 3000, -400), "A-KONTURAS")

# galinės sienos (tribūnos ribos)
for xe, sgn in ((0, -1), (W, 1)):
    rect(xe if sgn > 0 else xe - 600, 0, 600, LV_ROOF, "A-KONTURAS")
    hatch_rect(xe if sgn > 0 else xe - 600, 0, 600, LV_ROOF, "ANSI31", 60)

# stogo konstrukcijų apačia (nematoma)
line((0, LV_ROOF), (W, LV_ROOF), "A-NEMATOMA")
text("STOGO KONSTRUKCIJŲ APAČIA (esama, tikslinti)", W / 2, LV_ROOF + 200, 180,
     "A-TEKSTAS", "BOTTOM_CENTER")

# terasų plokštės (pertraukiamos ties laiptais)
def terrace_band(y, with_planter=True, with_rail=True):
    edges = [0]
    for sx in STAIRS_X:
        edges += [sx, sx + STAIR_W]
    edges.append(W)
    segs = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    for a, b in segs:
        rect(a, y - SLAB, b - a, SLAB, "A-TERASOS")
        hatch_rect(a, y - SLAB, b - a, SLAB, "ANSI31", 25)
        if with_rail:
            railing(a + 150, b - 150, y)
    return segs


# I terasa – podiumas iš arenos (atraminė sienelė + augalai)
segs_t1 = terrace_band(LV_T1, with_rail=False)
for a, b in segs_t1:
    rect(a, 0, b - a, LV_T1 - SLAB, "A-TERASOS")
    hatch_rect(a, 0, b - a, LV_T1 - SLAB, "AR-CONC", 2)
    planter_strip(a + 200, b - 200, LV_T1)
terrace_band(LV_T2)
terrace_band(LV_T3)
# viršutinis koridorius
segs_top = terrace_band(LV_TOP)

# laiptai
risers = [(LV_ARENA, LV_T1, 7), (LV_T1, LV_T2, 24), (LV_T2, LV_T3, 24), (LV_T3, LV_TOP, 38)]
for sx in STAIRS_X:
    for y0, y1, n in risers:
        stair_run(sx, y0, y1, n)
    # laiptų aikštelės terasų lygiuose
    for lv in (LV_T1, LV_T2, LV_T3, LV_TOP):
        line((sx, lv), (sx + STAIR_W, lv), "A-TERASOS", lineweight=50)

# laiptų žymėjimas
for i, sx in enumerate(STAIRS_X, 1):
    text(f"LT-{i}", sx + STAIR_W / 2, LV_TOP + 3000, 220, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
    msp.add_circle((sx + STAIR_W / 2, LV_TOP + 3000), 380, dxfattribs={"layer": "A-TEKSTAS"})

# įėjimai iš fojė (viršutiniame koridoriuje, ties laiptų trasomis)
for sx in STAIRS_X:
    dx = sx + STAIR_W / 2 - 900
    rect(dx, LV_TOP, 1800, 2400, "A-DURYS")
    line((dx + 900, LV_TOP), (dx + 900, LV_TOP + 2400), "A-DURYS")
    for k in (dx + 780, dx + 1020):
        line((k, LV_TOP + 950), (k, LV_TOP + 1250), "A-DURYS")
    # įėjimo rodyklė
    msp.add_lwpolyline([(dx - 250, LV_TOP + 2650), (dx + 2050, LV_TOP + 2650)],
                       dxfattribs={"layer": "A-ZYMOS"})
text("ĮĖJIMAS IŠ FOJĖ", STAIRS_X[1] + STAIR_W / 2 + 4300, LV_TOP + 1200, 220, "A-TEKSTAS",
     "MIDDLE_LEFT", "LT_B")
text("ĮĖJIMAS IŠ FOJĖ", STAIRS_X[2] - 2800, LV_TOP + 1200, 220, "A-TEKSTAS",
     "MIDDLE_RIGHT", "LT_B")
# galinė siena viršuje
line((0, LV_TOP + 2400), (W, LV_TOP + 2400), "A-NEMATOMA")

# įėjimai iš arenos (ties laiptų pradžia)
for sx in STAIRS_X:
    cx = sx + STAIR_W / 2
    msp.add_lwpolyline([(cx - 120, -1000), (cx, -700), (cx + 120, -1000)],
                       dxfattribs={"layer": "A-ZYMOS"})
    line((cx, -1700), (cx, -700), "A-ZYMOS")
text("ĮĖJIMAI IŠ ARENOS (laiptų pradžia, ±0.000)", W / 2, -1300, 200, "A-TEKSTAS",
     "MIDDLE_CENTER", "LT_B")

# studijos
for i, (k, x) in enumerate(T1_STUDIOS, 1):
    studio(k, x, LV_T1, i)
for i, (k, x) in enumerate(T2_STUDIOS, 1):
    studio(k, x, LV_T2, i)
for i, (k, x) in enumerate(T3_STUDIOS, 1):
    studio(k, x, LV_T3, i)

# poilsio zonos
for x0, x1, lv, typ in REST:
    if typ == "sofa":
        sofa(x0, x1, lv)
        text("POILSIO ZONA", (x0 + x1) / 2, lv + 2400, 160, "A-TEKSTAS")
    else:
        round_sofa(x0, x1, lv)

# terasų pavadinimai (kairėje)
for lv, name in ((LV_T1, "I TERASA – L studijos"), (LV_T2, "II TERASA – M studijos"),
                 (LV_T3, "III TERASA – S studijos (2 a.)"), (LV_TOP, "VIRŠUTINIS KORIDORIUS")):
    text(name, -3800, lv + 1600, 180, "A-TEKSTAS", "MIDDLE_RIGHT", "LT_B")

# aukščio žymos
for lv, lab in ((LV_ARENA, "±0.000"), (LV_T1, "+1.200"), (LV_T2, "+5.400"),
                (LV_T3, "+9.600"), (LV_T3 + 3200, "+12.800"), (LV_TOP, "+16.200"),
                (LV_ROOF, "+19.350")):
    level_mark(-700, lv, lab, "L")
    level_mark(W + 700, lv, lab, "R")

# ---------------------------------------------------------------- matmenys
# horizontalios grandinės
chain = [0]
for sx in STAIRS_X:
    chain += [sx, sx + STAIR_W]
chain.append(W)
for a, b in zip(chain, chain[1:]):
    hdim(a, b, -2600, 0)
hdim(0, W, -3700, 0)
# vertikalūs matmenys dešinėje
lvls = [LV_ARENA, LV_T1, LV_T2, LV_T3, LV_TOP, LV_ROOF]
for a, b in zip(lvls, lvls[1:]):
    vdim(a, b, W + 4200, W + 600)
vdim(LV_ARENA, LV_TOP, W + 5400, W + 600)
# studijų pločiai
hdim(T1_STUDIOS[2][1], T1_STUDIOS[2][1] + 5000, LV_T1 + 3200 + 900, LV_T1 + 3200)
hdim(T2_STUDIOS[2][1], T2_STUDIOS[2][1] + 4000, LV_T2 + 3200 + 900, LV_T2 + 3200)
hdim(T3_STUDIOS[3][1], T3_STUDIOS[3][1] + 3000, LV_T3 + 6400 + 900, LV_T3 + 6400)
hdim(STAIRS_X[3], STAIRS_X[3] + STAIR_W, LV_T3 + 3000, LV_T3 + 2000)

# laiptų parametrai
mtext("LAIPTŲ TRASOS LT-1…LT-4\\Pplotis 1500 mm\\P"
      "±0.000→+1.200: 7 pak. ×171\\P"
      "+1.200→+5.400: 24 pak. ×175\\P"
      "+5.400→+9.600: 24 pak. ×175\\P"
      "+9.600→+16.200: 38 pak. ×174",
      46600, -7000, 190, 9000)

# ---------------------------------------------------------------- pavadinimas
text("IŠKLOTINĖ A–A  (vaizdas iš arenos į tribūną)", W / 2, 24200, 500, "A-TEKSTAS",
     "MIDDLE_CENTER", "LT_B")
text("M 1:100", W / 2, 23400, 300, "A-TEKSTAS")

# ---------------------------------------------------------------- schema – pjūvis (M 1:200)
SX, SY = -11000, -22500    # schemos pradžia
k = 0.5                  # 1:200 lape 1:100
def P(x, y):
    return (SX + x * k, SY + y * k)

# esama tribūna (punktyru) – nuo arenos iki ~22 m gylio, +16.2
msp.add_lwpolyline([P(-2000, 0), P(0, 0), P(22000, 16200), P(26000, 16200)],
                   dxfattribs={"layer": "A-NEMATOMA"})
# nauji terasų laiptai (pjūvis)
prof = [(-2000, 0), (0, 0), (0, 1200), (7000, 1200), (7000, 5400), (13000, 5400),
        (13000, 9600), (22000, 9600), (22000, 16200), (26000, 16200)]
msp.add_lwpolyline([P(*p) for p in prof], dxfattribs={"layer": "A-KONTURAS", "lineweight": 50})
# studijos pjūvyje
for x0, lv, (w, h) in ((2000, LV_T1, (5000, 3200)), (9000, LV_T2, (4000, 3200)),
                       (19000, LV_T3, (3000, 6400))):
    msp.add_lwpolyline([P(x0, lv), P(x0 + w, lv), P(x0 + w, lv + h), P(x0, lv + h)],
                       close=True, dxfattribs={"layer": "A-STUDIJOS"})
# laiptų nuolydžio linijos
for a, b in (((0, 1200), (7000, 5400)), ((7000, 5400), (13000, 9600)),
             ((13000, 9600), (22000, 16200)), ((-2100, 0), (0, 1200))):
    line(P(*a), P(*b), "A-LAIPTAI")
# stogas
msp.add_lwpolyline([P(-6000, 19350), P(26000, 22500)], dxfattribs={"layer": "A-NEMATOMA"})
# žiūrėjimo rodyklė A–A
for yy in (2500, 14000):
    msp.add_lwpolyline([P(-5500, yy), P(-3000, yy)], dxfattribs={"layer": "A-ZYMOS"})
    msp.add_lwpolyline([P(-3400, yy + 300), P(-3000, yy), P(-3400, yy - 300)],
                       dxfattribs={"layer": "A-ZYMOS"})
    text("A", *P(-6100, yy), 220, "A-ZYMOS", "MIDDLE_CENTER", "LT_B")
text("L", *P(4500, 2800), 200, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
text("M", *P(11000, 7000), 200, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
text("S", *P(20500, 12800), 200, "A-TEKSTAS", "MIDDLE_CENTER", "LT_B")
text("ARENA", *P(-3000, -900), 160, "A-TEKSTAS")
text("SCHEMA – TRIBŪNOS PJŪVIS  M 1:200", *P(10000, 25000), 260, "A-TEKSTAS",
     "MIDDLE_CENTER", "LT_B")
text("punktyru – esamas tribūnos nuolydis", *P(10000, 23700), 150, "A-TEKSTAS")

# ---------------------------------------------------------------- rėmelis, legenda, spaudas
FX0, FY0 = -19000, -32000
FW, FH = 84100, 59400
rect(FX0, FY0, FW, FH, "A-REMELIS", lineweight=25)
rect(FX0 + 2000, FY0 + 500, FW - 2500, FH - 1000, "A-REMELIS")   # įrišimo paraštė 20 mm

# pastabos
notes = (
    "PASTABOS\\P"
    "1. Brėžinys PRELIMINARUS, skirtas koncepcijai. Visus matmenis tikslinti vietoje "
    "pagal esamos būklės matavimus.\\P"
    "2. Pastato matmenys gauti iš maketo pjūvio (bazė 600 mm) priimant mastelį 1:150; "
    "tribūnos plotis priimtas ≈48 m.\\P"
    "3. Studijų moduliai: L 5000×5000×3200 (25 m²), M 4000×4000×3200 (16 m²), "
    "S 3000×3000×6400, 2 aukštų (2×9 m²).\\P"
    "4. Laiptų pakopa h≈175 mm; turėklai h=900 mm, terasų stikliniai aptvarai h=1100 mm.\\P"
    "5. Prieinamumui numatyti liftą / keltuvą (vieta tikslinama kitame etape).\\P"
    "6. Gaisrinės saugos evakuacijos keliai ir laiptų plotis tikslinami pagal STR."
)
mtext(notes, 9000, -7000, 190, 22000)

# legenda
LGX, LGY = 33500, -7200
text("SUTARTINIAI ŽYMĖJIMAI", LGX, LGY, 220, "A-TEKSTAS", "MIDDLE_LEFT", "LT_B")
leg = [("A-STUDIJOS", "Studijų karkasas"), ("A-STIKLAS", "Įstiklinimas"),
       ("A-LAIPTAI", "Laiptai (pakopos)"), ("A-TUREKLAI", "Turėklai, aptvarai"),
       ("A-POILSIS", "Poilsio zonos baldai"), ("A-AUGALAI", "Želdiniai"),
       ("A-NEMATOMA", "Nematomi / esami kontūrai")]
for i, (lay, lab) in enumerate(leg):
    yy = LGY - 700 - i * 550
    line((LGX, yy), (LGX + 1500, yy), lay)
    text(lab, LGX + 1900, yy, 180, "A-TEKSTAS", "MIDDLE_LEFT")

# spaudas (180×55 mm lape)
TBX, TBY = FX0 + FW - 500 - 18000, FY0 + 500
TBW, TBH = 18000, 5500
rect(TBX, TBY, TBW, TBH, "A-SPAUDAS", lineweight=50)
rows = [TBY + 1100, TBY + 2200, TBY + 3300, TBY + 4400]
for r in rows:
    line((TBX, r), (TBX + TBW, r), "A-SPAUDAS")
line((TBX + 4000, TBY), (TBX + 4000, TBY + TBH), "A-SPAUDAS")
line((TBX + 12500, TBY), (TBX + 12500, TBY + 2200), "A-SPAUDAS")
cells = [
    (TBY + 4950, "Objektas", "VILNIAUS KONCERTŲ IR SPORTO RŪMAI, Rinktinės g. 1, Vilnius"),
    (TBY + 3850, "Paskirtis", "Kūrybinių studijų tribūna arenoje"),
    (TBY + 2750, "Brėžinys", "VIDAUS LAIPTŲ IŠKLOTINĖ A–A (preliminari)"),
    (TBY + 1650, "Stadija", "KONCEPCIJA / PRELIMINARUS"),
    (TBY + 550, "Parengė", "______________"),
]
for cy, lab, val in cells:
    text(lab, TBX + 200, cy, 180, "A-SPAUDAS", "MIDDLE_LEFT")
    text(val, TBX + 4200, cy, 200 if len(val) < 50 else 170, "A-SPAUDAS", "MIDDLE_LEFT", "LT_B")
text("M 1:100  |  A1", TBX + 12700, TBY + 1650, 180, "A-SPAUDAS", "MIDDLE_LEFT", "LT_B")
text("2026-11  |  Lapas 1/1", TBX + 12700, TBY + 550, 180, "A-SPAUDAS", "MIDDLE_LEFT")

out = "VKSR_laiptu_isklotine_prelim.dxf"
doc.saveas(out)
print("Išsaugota:", out)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rechteckige Gegenlichtblende + Steckdeckel fuer TTArtisan 25 mm F2 (APS-C), Filtergewinde M43x0,75
Autor: Stefan J. Kaiser DM5CQ / OE8KKS
Generator mit Unterstuetzung von Claude (Anthropic)
Lizenz: CC BY-NC-SA 4.0 (siehe LICENSE.md)

Drei Teile (STL, bereits in Druckorientierung):
  1) Gewindering   - schraubt ins 43-mm-Filtergewinde, glatter Bund aussen
  2) Blende        - wird auf den Bund gesteckt (Quetschrippen) und ist frei drehbar,
                     dadurch laesst sie sich immer exakt waagerecht ausrichten
  3) Deckel        - wird vorne auf die Blende gesteckt (Quetschrippen)

Aufruf:  python3 gegenlichtblende_ttartisan25.py   (nur numpy noetig)
Alle Masse in mm. Parameter unten anpassen und neu erzeugen.
"""
import math
import struct
import numpy as np

# ---------------- Parameter ----------------
N = 720                    # Punkte pro Umfang (0,5 Grad)

# Gewinde M43 x 0,75 (ISO-Grundprofil, Aussengewinde)
D_NENN = 43.0
STEIGUNG = 0.75
GEW_SPIEL = 0.15           # radiales Spiel; schwergaengig -> erhoehen (0,2), wackelig -> 0,1
GEW_LAENGE = 3.0           # ca. 4 Gaenge
BOHRUNG_R = 20.0           # Innenradius im Gewindebereich (Wand ca. 0,95 mm)

# Bund des Gewinderings (darauf sitzt die Blende)
BUND_R = 24.0              # Aussen-Ø 48
BUND_H = 3.0  
BUND_INNEN_R = 21.5        # Innenradius an der Bund-Oberkante (Konus von BOHRUNG_R)

# Blende
SITZ_SPIEL = 0.20          # radiales Spiel Hülse/Bund
RIPPE_H = 0.35             # Quetschrippen-Hoehe (Klemmung = RIPPE_H - SITZ_SPIEL = 0,15)
RIPPEN = 12
HUELSE_WAND = 1.8
BLENDE_LAENGE = 10.0       # flache Version; laenger = mehr Schutz (frueher 20)
WAND = 1.6
# Bildwinkel APS-C (23,5 x 15,6 mm) bei 25 mm + Sicherheitsreserve
F_MM = 25.0
SENSOR_B, SENSOR_H = 23.5, 15.6
RESERVE_GRAD = 1.0
ECKRADIUS_OBEN = 6.0       # Innen-Eckradius an der Oeffnung
DECKELSITZ_H = 5.0         # gerader Aussenbereich vorne fuer den Deckel

# Deckel
DECKEL_SPIEL = 0.20
DECKEL_RIPPE_H = 0.30      # Klemmung 0,10 (bewusst leichter als Blende/Bund)
DECKEL_TIEFE = 4.5
DECKEL_WAND = 1.6
DECKEL_BODEN = 1.6

# ---------------- Geometrie-Helfer ----------------
TH = np.linspace(0.0, 2 * math.pi, N, endpoint=False)
COS, SIN = np.cos(TH), np.sin(TH)


def rr_radius(a, b, rc):
    """Polarradius eines abgerundeten Rechtecks (Halbbreiten a, b, Eckradius rc)."""
    rc = min(rc, a, b)
    c = np.maximum(np.abs(COS), 1e-12)
    s = np.maximum(np.abs(SIN), 1e-12)
    r = np.empty(N)
    t_side = a / c
    t_top = b / s
    use_side = t_side * s <= (b - rc) + 1e-9
    use_top = (t_top * c <= (a - rc) + 1e-9) & ~use_side
    r[use_side] = t_side[use_side]
    r[use_top] = t_top[use_top]
    m = ~(use_side | use_top)
    cx, cy = a - rc, b - rc
    bb = c[m] * cx + s[m] * cy
    cc = cx * cx + cy * cy - rc * rc
    r[m] = bb + np.sqrt(np.maximum(bb * bb - cc, 0))
    return r


def rippen(r_basis, anzahl, hoehe, breite, winkel_liste=None):
    """Zieht schmale Rippen radial nach innen (Polar-Abzug)."""
    r = r_basis.copy()
    if winkel_liste is None:
        winkel_liste = [2 * math.pi * k / anzahl for k in range(anzahl)]
    for wk in winkel_liste:
        d = np.angle(np.exp(1j * (TH - wk)))
        halb = breite / 2 / r_basis
        prof = np.clip(1 - np.abs(d) / halb, 0, None)          # Dreiecksprofil
        prof = np.clip(prof * 1.6, 0, 1)                         # abgeflachte Spitze
        r = np.minimum(r, r_basis - hoehe * prof)
    return r


def gewinde_radius(z, z_eintritt):
    """Aussengewinde rechtsgaengig: r(theta, z) = f((z - p*theta/2pi) mod p)."""
    p = STEIGUNG
    R_maj = D_NENN / 2 - GEW_SPIEL
    tiefe = 5 / 8 * 0.8660254 * p
    R_min = R_maj - tiefe
    t = np.mod(z - p * TH / (2 * math.pi), p)
    crest, root = p / 8, p / 4
    flank = (p - crest - root) / 2
    # t=0..crest/2 Spitze, Flanke runter, Grund, Flanke hoch, Spitze
    f = np.full(N, R_min)
    u = t
    k1 = u < crest / 2
    f[k1] = R_maj
    k2 = (u >= crest / 2) & (u < crest / 2 + flank)
    f[k2] = R_maj - (u[k2] - crest / 2) / flank * tiefe
    k4 = (u >= p - crest / 2 - flank) & (u < p - crest / 2)
    f[k4] = R_min + (u[k4] - (p - crest / 2 - flank)) / flank * tiefe
    k5 = u >= p - crest / 2
    f[k5] = R_maj
    # 45-Grad-Einfuehrfase am Gewindeanfang
    f = np.minimum(f, R_min + abs(z - z_eintritt) * 1.0 + 0.05)
    return f


def circle(r):
    return np.full(N, float(r))


# ---------------- Mesh-Aufbau ----------------
class Mesh:
    def __init__(self):
        self.v = []
        self.f = []

    def ring(self, r, z):
        i0 = len(self.v)
        self.v.extend(zip(r * COS, r * SIN, np.full(N, z)))
        return i0

    def wall(self, a, b, outward=True):
        for i in range(N):
            j = (i + 1) % N
            A, B, C, D = a + i, a + j, b + j, b + i
            if outward:
                self.f += [(A, B, C), (A, C, D)]
            else:
                self.f += [(A, C, B), (A, D, C)]

    def annulus(self, o, inn, up):
        for i in range(N):
            j = (i + 1) % N
            if up:
                self.f += [(o + i, o + j, inn + j), (o + i, inn + j, inn + i)]
            else:
                self.f += [(o + i, inn + j, o + j), (o + i, inn + i, inn + j)]

    def disc(self, rim, z, up):
        c = len(self.v)
        self.v.append((0.0, 0.0, z))
        for i in range(N):
            j = (i + 1) % N
            self.f.append((c, rim + i, rim + j) if up else (c, rim + j, rim + i))

    def array(self):
        return np.array(self.v), np.array(self.f)


def tube(outer, inner):
    """outer/inner: Listen von (z, r_array), aufsteigend in z, gleiche Start-/End-z."""
    m = Mesh()
    oi = [m.ring(r, z) for z, r in outer]
    ii = [m.ring(r, z) for z, r in inner]
    for k in range(len(oi) - 1):
        m.wall(oi[k], oi[k + 1], True)
    for k in range(len(ii) - 1):
        m.wall(ii[k], ii[k + 1], False)
    m.annulus(oi[0], ii[0], up=False)
    m.annulus(oi[-1], ii[-1], up=True)
    return m


# ---------- 1) Gewindering (Gebrauchslage: z=0 = Linsenseite) ----------
def gewindering():
    outer, inner = [], []
    nz = int(round(GEW_LAENGE / (STEIGUNG / 16)))
    for k in range(nz + 1):
        z = GEW_LAENGE * k / nz
        outer.append((z, gewinde_radius(z, 0.0)))
    # Stufe auf den Bund (mit 0,4-mm-Fase unten)
    outer.append((GEW_LAENGE, circle(BUND_R - 0.4)))
    outer.append((GEW_LAENGE + 0.4, circle(BUND_R)))
    outer.append((GEW_LAENGE + BUND_H - 0.4, circle(BUND_R)))
    outer.append((GEW_LAENGE + BUND_H, circle(BUND_R - 0.4)))   # Fase oben = Einfuehrung
    inner.append((0.0, circle(BOHRUNG_R)))
    inner.append((GEW_LAENGE, circle(BOHRUNG_R)))
    inner.append((GEW_LAENGE + BUND_H, circle(BUND_INNEN_R)))
    return tube(outer, inner)


# ---------- 2) Blende (Gebrauchslage: z=0 = Hülsenunterkante) ----------
tx = math.tan(math.atan(SENSOR_B / 2 / F_MM) + math.radians(RESERVE_GRAD))
ty = math.tan(math.atan(SENSOR_H / 2 / F_MM) + math.radians(RESERVE_GRAD))
R0 = BUND_INNEN_R


def innen(s):
    a, b = R0 + s * tx, R0 + s * ty
    rc = R0 + (ECKRADIUS_OBEN - R0) * s / BLENDE_LAENGE
    return a, b, rc


A_TOP, B_TOP, RC_TOP = innen(BLENDE_LAENGE)
SEAT_A, SEAT_B, SEAT_RC = A_TOP + WAND, B_TOP + WAND, RC_TOP + WAND


def blende():
    S = BUND_H                                   # Hülsenlaenge = Bundhoehe
    r_si = BUND_R + SITZ_SPIEL
    r_so = r_si + HUELSE_WAND
    outer, inner = [], []
    # Huelse: Rippen mit Einfuehrschraege (erste 1,2 mm)
    rib_full = rippen(circle(r_si), RIPPEN, RIPPE_H, 2.5)
    inner.append((0.0, circle(r_si + 0.4)))
    inner.append((0.4, circle(r_si)))
    inner.append((1.6, rib_full))
    inner.append((S, rib_full))
    zs = [0.0, 0.4, 1.6, S]
    # Konus der Blende
    ns = 60
    for k in range(ns + 1):
        s = BLENDE_LAENGE * k / ns
        a, b, rc = innen(s)
        inner.append((S + s, rr_radius(a, b, rc)))
    # Aussen
    for z in zs:
        outer.append((z, circle(r_so)))
    for k in range(ns + 1):
        s = BLENDE_LAENGE * k / ns
        a, b, rc = innen(s)
        if s >= BLENDE_LAENGE - DECKELSITZ_H - 1e-9:
            ao, bo, rco = SEAT_A, SEAT_B, SEAT_RC
        else:
            d = (BLENDE_LAENGE - DECKELSITZ_H) - s
            ao = max(a + WAND, SEAT_A - 1.5 * d)
            bo = max(b + WAND, SEAT_B - 1.5 * d)
            rco = rc + WAND
        r = np.maximum(rr_radius(ao, bo, rco), r_so)
        outer.append((S + s, r))
    # gemeinsame z-Werte an der Stufe: inner hat bei z=S zwei Schnitte (Rippen -> Konusbeginn)
    return tube(outer, inner)


# ---------- 3) Deckel (Druckorientierung: Boden auf z=0) ----------
def deckel():
    m = Mesh()
    ra = SEAT_A + DECKEL_SPIEL
    rb = SEAT_B + DECKEL_SPIEL
    rrc = SEAT_RC + DECKEL_SPIEL
    r_in = rr_radius(ra, rb, rrc)
    r_out = rr_radius(ra + DECKEL_WAND, rb + DECKEL_WAND, rrc + DECKEL_WAND)
    # Rippen: Mitte jeder Seite + je 2 auf den langen Seiten (oben/unten bei b)
    w = []
    for x in (0.0, -0.45, 0.45):
        w.append(math.atan2(rb, x * ra))        # oben
        w.append(math.atan2(-rb, x * ra))       # unten
    w += [0.0, math.pi]                          # links/rechts
    r_rib = rippen(r_in, 0, DECKEL_RIPPE_H, 3.0, w)
    H = DECKEL_BODEN + DECKEL_TIEFE
    # aussen: 0,6-mm-Fase am Boden
    o0 = m.ring(rr_radius(ra + DECKEL_WAND - 0.6, rb + DECKEL_WAND - 0.6, rrc + DECKEL_WAND - 0.6), 0.0)
    o1 = m.ring(r_out, 0.6)
    o2 = m.ring(r_out, H)
    i_list = [(DECKEL_BODEN, r_rib), (H - 1.2, r_rib), (H - 0.4, r_in), (H, r_in + 0.4)]
    ii = [m.ring(r, z) for z, r in i_list]
    m.disc(o0, 0.0, up=False)
    m.wall(o0, o1, True)
    m.wall(o1, o2, True)
    for k in range(len(ii) - 1):
        m.wall(ii[k], ii[k + 1], False)
    m.disc(ii[0], DECKEL_BODEN, up=True)
    m.annulus(o2, ii[-1], up=True)
    return m


# ---------- 4) Runder Deckel fuer den Bund des Gewinderings (Boden auf z=0) ----------
RUND_SPIEL = 0.20
RUND_RIPPE_H = 0.30        # Klemmung 0,10
RUND_RIPPEN = 8
RUND_TIEFE = 2.6           # Bund ist 3,0 hoch -> Deckel beruehrt das Objektiv nicht
RUND_WAND = 1.6
RUND_BODEN = 1.6
RUND_GRIFF = 24            # aeussere Griffrippen
RUND_GRIFF_H = 0.6


def deckel_rund():
    m = Mesh()
    r_in = circle(BUND_R + RUND_SPIEL)
    r_rib = rippen(r_in, RUND_RIPPEN, RUND_RIPPE_H, 2.5)
    r_o = BUND_R + RUND_SPIEL + RUND_WAND
    # Griffrippen aussen (positiv: Polar-Zuschlag)
    griff = r_o + (r_o - rippen(circle(r_o), RUND_GRIFF, RUND_GRIFF_H, 2.2))
    H = RUND_BODEN + RUND_TIEFE
    o0 = m.ring(circle(r_o - 0.5), 0.0)
    o1 = m.ring(griff - 0.0, 0.5)
    o2 = m.ring(griff, H - 0.4)
    o3 = m.ring(circle(r_o), H)
    i_list = [(RUND_BODEN, r_rib), (H - 1.0, r_rib), (H - 0.4, r_in), (H, r_in + 0.4)]
    ii = [m.ring(r, z) for z, r in i_list]
    m.disc(o0, 0.0, up=False)
    m.wall(o0, o1, True)
    m.wall(o1, o2, True)
    m.wall(o2, o3, True)
    for k in range(len(ii) - 1):
        m.wall(ii[k], ii[k + 1], False)
    m.disc(ii[0], RUND_BODEN, up=True)
    m.annulus(o3, ii[-1], up=True)
    return m


# ---------------- Ausgabe ----------------
def flip(v):
    """180 Grad um X drehen (keine Spiegelung -> Gewinde bleibt rechtsgaengig)."""
    v = v.copy()
    v[:, 1] *= -1
    v[:, 2] *= -1
    v[:, 2] -= v[:, 2].min()
    return v


def save_stl(path, v, f, name):
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.divide(n, ln, out=np.zeros_like(n), where=ln > 0)
    data = np.zeros(len(f), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    data['n'] = n
    data['v'] = tri
    with open(path, 'wb') as fh:
        fh.write(name.encode()[:80].ljust(80, b' '))
        fh.write(struct.pack('<I', len(f)))
        fh.write(data.tobytes())


def check(v, f, name):
    edges = {}
    for t in f:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges[(a, b)] = edges.get((a, b), 0) + 1
    bad = sum(1 for (a, b), c in edges.items() if c != 1 or edges.get((b, a), 0) != 1)
    tri = v[f]
    vol = np.einsum('ij,ij->i', tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6
    ext = v.max(0) - v.min(0)
    print(f"{name:12s} Dreiecke {len(f):7d}  offene/falsche Kanten {bad}  Volumen {vol/1000:6.2f} cm3  "
          f"Abmessung {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm")
    return bad, vol


if __name__ == '__main__':
    teile = {
        'TTArtisan25_1_Gewindering_M43': (gewindering(), True),
        'TTArtisan25_2_Gegenlichtblende': (blende(), True),
        'TTArtisan25_3_Deckel': (deckel(), False),
        'TTArtisan25_4_Deckel_rund_Gewindering': (deckel_rund(), False),
    }
    for name, (mesh, umdrehen) in teile.items():
        v, f = mesh.array()
        if umdrehen:
            v = flip(v)
        check(v, f, name.split('_', 2)[2])
        save_stl(name + '.stl', v, f, name)
    print(f"Oeffnung innen {2*A_TOP:.1f} x {2*B_TOP:.1f} mm, aussen (Deckelsitz) {2*SEAT_A:.1f} x {2*SEAT_B:.1f} mm")
    print(f"Ueberstand vor dem Filtergewinde: {BUND_H + BLENDE_LAENGE:.1f} mm")

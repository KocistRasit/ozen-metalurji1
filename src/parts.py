# -*- coding: utf-8 -*-
"""Ürün kataloğu verisi ve ürün çizimleri (SVG).

Fotoğrafı olmayan ürün grupları için malzeme rengine göre gölgelendirilmiş, sade
teknik çizimler üretilir. Gerçek parça fotoğrafları geldiğinde PRODUCTS içindeki
"img" alanına dosya adı yazmak yeterlidir; çizim yerine fotoğraf kullanılır.
"""
import math

MAT = {
    # açık, orta, koyu, kenar
    "alu": ("#f2f5f8", "#bcc6d1", "#7b8794", "#5c6672"),
    "brass": ("#fbe7a1", "#d9ab3f", "#94691a", "#6e4d12"),
    "bronze": ("#f1b98f", "#bd7444", "#73391b", "#552811"),
    "zamak": ("#f3f6fb", "#a3b0c3", "#5d687b", "#434c5b"),
}


def _defs(uid, m):
    a, b, c, _ = MAT[m]
    return ('<defs>'
            '<linearGradient id="t%(u)s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%(a)s"/><stop offset=".55" stop-color="%(b)s"/><stop offset="1" stop-color="%(c)s"/></linearGradient>'
            '<linearGradient id="s%(u)s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%(c)s"/><stop offset=".35" stop-color="%(b)s"/><stop offset=".6" stop-color="%(a)s"/><stop offset="1" stop-color="%(c)s"/></linearGradient>'
            '<linearGradient id="v%(u)s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%(c)s"/><stop offset=".3" stop-color="%(a)s"/><stop offset=".55" stop-color="%(b)s"/><stop offset="1" stop-color="%(c)s"/></linearGradient>'
            '<radialGradient id="r%(u)s" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="%(a)s"/><stop offset=".6" stop-color="%(b)s"/><stop offset="1" stop-color="%(c)s"/></radialGradient>'
            '<radialGradient id="sh%(u)s"><stop offset="0" stop-color="#0b2540" stop-opacity=".28"/><stop offset="1" stop-color="#0b2540" stop-opacity="0"/></radialGradient>'
            '</defs>') % {"u": uid, "a": a, "b": b, "c": c}


def _pts(p):
    return " ".join("%.1f,%.1f" % xy for xy in p)


def _circle(r, n=72, start=0.0):
    return [(r * math.cos(start + 2 * math.pi * i / n), r * math.sin(start + 2 * math.pi * i / n)) for i in range(n)]


class P:
    """Basit 2,5B çizici: üstten görünüşteki şekli eğip yükseklik verir."""

    def __init__(self, uid, m, k=0.5):
        self.u, self.m, self.k, self.o = uid, m, k, []
        self.edge = MAT[m][3]

    def prism(self, pts, cx, cy, h, top=None, side=None):
        k = self.k
        P2 = [(cx + x, cy + y * k) for x, y in pts]
        n = len(P2)
        area = sum(P2[i][0] * P2[(i + 1) % n][1] - P2[(i + 1) % n][0] * P2[i][1] for i in range(n))
        sgn = 1 if area > 0 else -1
        quads = []
        for i in range(n):
            a, b = P2[i], P2[(i + 1) % n]
            # dış normalin y bileşeni > 0 ise kenar izleyiciye (aşağıya) bakar
            if sgn * (b[0] - a[0]) < 0:
                quads.append(((a[1] + b[1]) / 2, a, b))
        quads.sort()
        self.gid = getattr(self, "gid", 0) + 1
        gid = "%s-g%d" % (self.u, self.gid)
        xs = [x for x, _ in P2]
        a_, b_, c_, _ = MAT[self.m]
        self.o.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%.1f" y1="0" x2="%.1f" y2="0">'
                      '<stop offset="0" stop-color="%s"/><stop offset=".3" stop-color="%s"/><stop offset=".58" stop-color="%s"/>'
                      '<stop offset=".8" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (
                          gid, min(xs), max(xs), c_, b_, a_, b_, c_))
        fill = side or "url(#%s)" % gid
        for _, a, b in quads:
            self.o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width=".7"/>' % (
                _pts([a, b, (b[0], b[1] + h), (a[0], a[1] + h)]), fill, fill))
        for _, a, b in quads:
            self.o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>' % (
                a[0], a[1] + h, b[0], b[1] + h, self.edge))
        self.o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="1" stroke-linejoin="round"/>' % (
            _pts(P2), top or "url(#t%s)" % self.u, self.edge))
        return self

    def cyl(self, cx, cy, r, h, n=72):
        return self.prism([(-x, y) for x, y in _circle(r, n)], cx, cy, h)

    def hole(self, cx, cy, r, depth=None):
        k = self.k
        self.o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width=".8"/>' % (
            cx, cy, r, r * k, MAT[self.m][2], self.edge))
        self.o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#1d2430" opacity=".55"/>' % (
            cx, cy + r * k * .18, r * .92, r * k * .78))
        return self

    def ring_holes(self, cx, cy, R, r, n, start=0.0):
        for i in range(n):
            t = start + 2 * math.pi * i / n
            self.hole(cx + R * math.cos(t), cy + R * math.sin(t) * self.k, r)
        return self

    def raw(self, s):
        self.o.append(s % {"u": self.u, "e": self.edge, "a": MAT[self.m][0], "b": MAT[self.m][1], "c": MAT[self.m][2]})
        return self

    def svg(self, label):
        return ('<svg class="part-svg" viewBox="0 0 400 300" role="img" aria-label="%s">%s'
                '<ellipse cx="200" cy="262" rx="150" ry="20" fill="url(#sh%s)"/>%s</svg>') % (
            label, _defs(self.u, self.m), self.u, "".join(self.o))


# ------------------------------------------------------------------ parçalar
def pompa_govdesi(u="pg"):
    p = P(u, "alu", .55)
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        r = 95 + 22 * (i / 80)
        pts.append((-r * math.cos(t), r * math.sin(t)))
    pts = pts[:70] + [(-122, -112), (-168, -112), (-168, -62)] + pts[74:]
    p.prism(pts, 205, 150, 46)
    p.prism([(-x, y) for x, y in _circle(56)], 205, 136, 14)
    p.hole(205, 128, 30)
    p.ring_holes(205, 128, 44, 4.5, 6, .3)
    return p.svg("Alüminyum pompa gövdesi çizimi")


def motor_kapagi(u="mk"):
    p = P(u, "alu", .5)
    p.cyl(200, 150, 140, 26)
    for i in range(12):
        t = 2 * math.pi * i / 12
        x1, y1 = 200 + 62 * math.cos(t), 150 + 62 * math.sin(t) * .5
        x2, y2 = 200 + 128 * math.cos(t), 150 + 128 * math.sin(t) * .5
        p.raw('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%%(c)s" stroke-width="5" stroke-linecap="round" opacity=".55"/>' % (x1, y1, x2, y2))
    p.prism([(-x, y) for x, y in _circle(60)], 200, 140, 22)
    p.hole(200, 132, 26)
    p.ring_holes(200, 150, 122, 6, 6, .5)
    return p.svg("Alüminyum motor kapağı çizimi")


def makine_govdesi(u="mg"):
    p = P(u, "alu", .52)
    r, w, d = 22, 150, 95
    pts = []
    for cx, cy, a0 in ((w - r, -(d - r), -90), (w - r, d - r, 0), (-(w - r), d - r, 90), (-(w - r), -(d - r), 180)):
        for i in range(10):
            a = math.radians(a0 + 9 * i)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts = [(x, y) for x, y in pts]
    p.prism(pts[::-1], 200, 130, 70)
    p.raw('<rect x="95" y="104" width="210" height="52" rx="12" fill="%(c)s" stroke="%(e)s" stroke-width=".8" opacity=".75"/>')
    p.raw('<rect x="102" y="110" width="196" height="44" rx="10" fill="#1d2430" opacity=".35"/>')
    for x in (130, 165, 200, 235, 270):
        p.raw('<rect x="%d" y="112" width="6" height="40" rx="2" fill="url(#t%%(u)s)" stroke="%%(e)s" stroke-width=".5"/>' % (x - 3))
    for x, y in ((70, 96), (330, 96), (70, 164), (330, 164)):
        p.hole(x, y, 8)
    return p.svg("Alüminyum makine gövdesi çizimi")


def flans(u="fl"):
    p = P(u, "alu", .5)
    p.cyl(200, 158, 140, 24)
    p.ring_holes(200, 158, 112, 9, 8, .2)
    p.prism([(-x, y) for x, y in _circle(70)], 200, 146, 60)
    p.raw('<ellipse cx="200" cy="146" rx="70" ry="35" fill="url(#t%(u)s)" stroke="%(e)s"/>')
    p.hole(200, 146, 48)
    return p.svg("Alüminyum flanş çizimi")


def kasnak(u="ks"):
    p = P(u, "alu", .45)
    for i, (r, y) in enumerate(((130, 190), (112, 176), (130, 162), (112, 148), (130, 134), (112, 120), (130, 106))):
        p.cyl(200, y, r, 14)
    p.prism([(-x, y) for x, y in _circle(46)], 200, 98, 12)
    p.hole(200, 94, 24)
    p.raw('<rect x="194" y="74" width="12" height="10" fill="#1d2430" opacity=".55"/>')
    return p.svg("Alüminyum V kasnak çizimi")


def braket(u="br"):
    p = P(u, "alu", .55)
    p.prism([(-140, -40), (60, -40), (60, 60), (-140, 60)][::-1], 215, 190, 22)
    p.hole(110, 205, 10)
    p.hole(180, 205, 10)
    p.raw('<polygon points="230,70 275,48 275,180 230,203" fill="url(#s%(u)s)" stroke="%(e)s"/>')
    p.raw('<polygon points="230,70 275,48 300,58 255,80" fill="url(#t%(u)s)" stroke="%(e)s"/>')
    p.raw('<polygon points="255,80 300,58 300,190 255,212" fill="url(#t%(u)s)" stroke="%(e)s"/>')
    p.raw('<ellipse cx="278" cy="105" rx="9" ry="13" fill="#1d2430" opacity=".6"/><ellipse cx="278" cy="160" rx="9" ry="13" fill="#1d2430" opacity=".6"/>')
    p.raw('<polygon points="160,188 255,120 255,212 180,226" fill="url(#t%(u)s)" stroke="%(e)s" opacity=".95"/>')
    return p.svg("Alüminyum bağlantı braketi çizimi")


def _hcyl(p, x, y, w, r, cap=True):
    """yatay silindir (yandan)"""
    p.raw('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#v%%(u)s)" stroke="%%(e)s"/>' % (x, y - r, w, 2 * r))
    if cap:
        p.raw('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="url(#t%%(u)s)" stroke="%%(e)s"/>' % (x + w, y, r * .32, r))


def _hex_side(p, x, y, w, r):
    p.raw('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%%(c)s" stroke="%%(e)s"/>' % (x, y - r, w, r * .5))
    p.raw('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#t%%(u)s)" stroke="%%(e)s"/>' % (x, y - r * .5, w, r))
    p.raw('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%%(b)s" stroke="%%(e)s"/>' % (x, y + r * .5, w, r * .5))


def vana_govdesi(u="vg"):
    p = P(u, "brass")
    _hex_side(p, 58, 180, 40, 44)
    _hex_side(p, 302, 180, 40, 44)
    _hcyl(p, 96, 180, 208, 34, cap=False)
    p.raw('<circle cx="200" cy="176" r="62" fill="url(#r%(u)s)" stroke="%(e)s"/>')
    p.raw('<rect x="176" y="60" width="48" height="70" fill="url(#s%(u)s)" stroke="%(e)s"/>')
    p.raw('<ellipse cx="200" cy="60" rx="24" ry="8" fill="url(#t%(u)s)" stroke="%(e)s"/><ellipse cx="200" cy="60" rx="11" ry="4" fill="#2a1d08" opacity=".6"/>')
    p.raw('<ellipse cx="342" cy="180" rx="10" ry="40" fill="url(#t%(u)s)" stroke="%(e)s"/><ellipse cx="342" cy="180" rx="6" ry="24" fill="#2a1d08" opacity=".55"/>')
    return p.svg("Pirinç vana gövdesi çizimi")


def rakor(u="rk"):
    p = P(u, "brass", .55)
    _hcyl(p, 70, 160, 130, 34, cap=False)
    for x in range(78, 196, 9):
        p.raw('<line x1="%d" y1="127" x2="%d" y2="193" stroke="%%(c)s" stroke-width="2.4" opacity=".65"/>' % (x, x + 4))
    _hex_side(p, 196, 160, 70, 62)
    _hcyl(p, 266, 160, 60, 30)
    p.raw('<ellipse cx="70" cy="160" rx="11" ry="34" fill="url(#t%(u)s)" stroke="%(e)s"/><ellipse cx="70" cy="160" rx="7" ry="22" fill="#2a1d08" opacity=".55"/>')
    p.raw('<ellipse cx="326" cy="160" rx="6" ry="18" fill="#2a1d08" opacity=".55"/>')
    return p.svg("Pirinç rakor çizimi")


def armatur(u="ar"):
    p = P(u, "brass")
    p.raw('<rect x="172" y="52" width="56" height="110" fill="url(#s%(u)s)" stroke="%(e)s"/>')
    p.raw('<ellipse cx="200" cy="52" rx="28" ry="9" fill="url(#t%(u)s)" stroke="%(e)s"/><ellipse cx="200" cy="52" rx="17" ry="5.5" fill="#2a1d08" opacity=".6"/>')
    _hcyl(p, 70, 190, 260, 38, cap=False)
    p.raw('<ellipse cx="70" cy="190" rx="12" ry="38" fill="url(#t%(u)s)" stroke="%(e)s"/><ellipse cx="70" cy="190" rx="8" ry="25" fill="#2a1d08" opacity=".55"/>')
    p.raw('<ellipse cx="330" cy="190" rx="12" ry="38" fill="url(#t%(u)s)" stroke="%(e)s"/><ellipse cx="330" cy="190" rx="8" ry="25" fill="#2a1d08" opacity=".55"/>')
    p.raw('<path d="M172 152 Q200 170 228 152 L228 162 Q200 178 172 162z" fill="%(c)s" opacity=".45"/>')
    for x in (88, 312):
        p.raw('<rect x="%d" y="150" width="10" height="80" fill="%%(c)s" opacity=".35"/>' % (x - 5))
    return p.svg("Pirinç T armatür çizimi")


def burc(u="bc"):
    p = P(u, "bronze", .5)
    p.cyl(200, 205, 74, 28)
    p.prism([(-x, y) for x, y in _circle(58)], 200, 80, 125)
    p.raw('<ellipse cx="200" cy="80" rx="58" ry="29" fill="url(#t%(u)s)" stroke="%(e)s"/>')
    p.hole(200, 80, 40)
    p.raw('<path d="M200 51 q12 29 0 58" stroke="%(c)s" stroke-width="3" fill="none" opacity=".5"/>')
    return p.svg("Bronz flanşlı burç çizimi")


def sonsuz_vida_carki(u="sv"):
    p = P(u, "bronze", .5)
    pts = []
    n = 28
    for i in range(n * 4):
        t = 2 * math.pi * i / (n * 4)
        r = 140 if (i % 4) in (1, 2) else 124
        pts.append((-r * math.cos(t), r * math.sin(t)))
    p.prism(pts, 200, 140, 40)
    p.prism([(-x, y) for x, y in _circle(56)], 200, 132, 10)
    p.ring_holes(200, 140, 92, 11, 6, .4)
    p.hole(200, 128, 32)
    p.raw('<rect x="194" y="104" width="12" height="9" fill="#1b0f08" opacity=".6"/>')
    return p.svg("Bronz sonsuz vida çarkı çizimi")


def pompa_carki(u="pc"):
    p = P(u, "bronze", .5)
    p.cyl(200, 165, 140, 18)
    for i in range(7):
        t0 = 2 * math.pi * i / 7
        pts = []
        for j in range(12):
            r = 44 + 90 * j / 11
            t = t0 + 0.9 * j / 11
            pts.append((200 + r * math.cos(t), 165 + r * math.sin(t) * .5))
        d = "M" + " L".join("%.1f %.1f" % xy for xy in pts)
        up = " L".join("%.1f %.1f" % (x, y - 22) for x, y in reversed(pts))
        p.raw('<path d="%s L%s Z" fill="url(#s%%(u)s)" stroke="%%(e)s" stroke-width=".8" stroke-linejoin="round"/>' % (d, up))
        p.raw('<path d="M%s" fill="none" stroke="%%(a)s" stroke-width="3" stroke-linecap="round"/>' % " L".join("%.1f %.1f" % (x, y - 22) for x, y in pts))
    p.prism([(-x, y) for x, y in _circle(46)], 200, 140, 26)
    p.hole(200, 140, 22)
    return p.svg("Bronz pompa çarkı çizimi")


def kulp(u="kl"):
    p = P(u, "zamak", .5)
    p.prism([(-x, y) for x, y in _circle(34)], 92, 196, 16)
    p.prism([(-x, y) for x, y in _circle(34)], 308, 196, 16)
    p.raw('<path d="M92 196 C92 60 308 60 308 196" fill="none" stroke="%(e)s" stroke-width="40" stroke-linecap="round"/>')
    p.raw('<path d="M92 196 C92 60 308 60 308 196" fill="none" stroke="url(#v%(u)s)" stroke-width="37" stroke-linecap="round"/>')
    p.raw('<path d="M100 170 C110 84 290 84 300 170" fill="none" stroke="%(a)s" stroke-width="5" stroke-linecap="round" opacity=".9"/>')
    p.hole(92, 196, 7)
    p.hole(308, 196, 7)
    return p.svg("Zamak kulp çizimi")


def mentese(u="mt"):
    p = P(u, "zamak", .55)
    p.prism([(-10, -70), (-130, -70), (-130, 70), (-10, 70)], 200, 160, 12)
    p.prism([(130, -70), (10, -70), (10, 70), (130, 70)], 200, 160, 12)
    for x in (130, 270):
        p.hole(x, 140, 9)
        p.hole(x, 180, 9)
    for i, (y, w) in enumerate(((95, 40), (137, 40), (179, 40))):
        p.raw('<rect x="186" y="%d" width="28" height="%d" rx="4" fill="url(#s%%(u)s)" stroke="%%(e)s"/>' % (y - 8, w))
    p.raw('<ellipse cx="200" cy="86" rx="14" ry="5" fill="url(#t%(u)s)" stroke="%(e)s"/>')
    return p.svg("Zamak menteşe çizimi")


def kilit_govdesi(u="kg"):
    p = P(u, "zamak", .5)
    r, w, d = 30, 120, 70
    pts = []
    for cx, cy, a0 in ((w - r, -(d - r), -90), (w - r, d - r, 0), (-(w - r), d - r, 90), (-(w - r), -(d - r), 180)):
        for i in range(10):
            a = math.radians(a0 + 9 * i)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    p.prism(pts[::-1], 200, 130, 80)
    p.raw('<circle cx="200" cy="122" r="17" fill="#1d2430" opacity=".7"/><path d="M193 128 L207 128 L203 150 L197 150z" fill="#1d2430" opacity=".7"/>')
    p.raw('<ellipse cx="200" cy="122" rx="26" ry="13" fill="none" stroke="%(a)s" stroke-width="3"/>')
    for x in (105, 295):
        p.hole(x, 130, 8)
    return p.svg("Zamak kilit gövdesi çizimi")


DRAW = {
    "pompa-govdesi": pompa_govdesi, "motor-kapagi": motor_kapagi, "makine-govdesi": makine_govdesi,
    "flans": flans, "kasnak": kasnak, "braket": braket,
    "vana-govdesi": vana_govdesi, "rakor": rakor, "armatur": armatur,
    "burc": burc, "sonsuz-vida-carki": sonsuz_vida_carki, "pompa-carki": pompa_carki,
    "kulp": kulp, "mentese": mentese, "kilit-govdesi": kilit_govdesi,
}

# ------------------------------------------------------------------ katalog verisi
GROUPS = [
    # slug (hizmet), kod, ad, malzeme anahtarı, kısa tanıtım
    ("aluminyum-kum-dokum", "AK", "Alüminyum Kum Döküm", "alu",
     "Numuneden seriye; büyük, karmaşık ve maça gerektiren alüminyum gövdeler. Model ve maça bizde."),
    ("aluminyum-kokil-dokum", "AL", "Alüminyum Kokil Döküm", "alu",
     "Metal kalıpla tekrarlanabilir ölçü, düzgün yüzey ve sık yapılı, sağlam seri parçalar."),
    ("pirinc-dokum", "PR", "Pirinç (Sarı) Döküm", "brass",
     "Kolay işlenen, korozyona dayanıklı vana, rakor, armatür ve makine parçaları."),
    ("bronz-dokum", "BR", "Bronz (Kızıl) Döküm", "bronze",
     "Sürtünme ve aşınma altında çalışan burç, yatak, dişli ve pompa parçaları."),
    ("zamak-dokum", "ZM", "Zamak Döküm", "zamak",
     "İnce detaylı, kaplamaya hazır yüzeyli kulp, menteşe, kilit ve aksesuar parçaları."),
    ("anot-dokum", "AN", "Alüminyum Anot Döküm", "alu",
     "%99,80 saflıkta ithal alüminyumdan anot blokları; 2,5 tonluk paletlerde sevkiyat."),
]

PRODUCTS = [
    # grup, kod, ad, alaşım, açıklama, çizim/foto
    ("aluminyum-kum-dokum", "AK-01", "Pompa gövdesi", "AlSi10Mg (EN AC-43000)", "Salyangoz gövdeli santrifüj pompa gövdeleri; iç kanallar maça ile.", "pompa-govdesi"),
    ("aluminyum-kum-dokum", "AK-02", "Motor ve redüktör kapağı", "AlSi12 (EN AC-44100)", "Nervürlü, ince cidarlı kapaklar; işleme payıyla teslim.", "motor-kapagi"),
    ("aluminyum-kum-dokum", "AK-03", "Makine gövdesi", "AlSi7Mg0,3 (EN AC-42100)", "Yük taşıyan, ısıl işleme uygun büyük gövde ve tablalar.", "makine-govdesi"),
    ("aluminyum-kokil-dokum", "AL-01", "Flanş", "AlSi10Mg (EN AC-43000)", "Sızdırmazlık gereken bağlantı flanşları ve boğazlı flanşlar.", "flans"),
    ("aluminyum-kokil-dokum", "AL-02", "V kasnak", "AlSi7Mg0,3 (EN AC-42100)", "Çok kanallı kasnaklar; tekrarlanabilir ölçü, dengeli kütle.", "kasnak"),
    ("aluminyum-kokil-dokum", "AL-03", "Bağlantı braketi", "AlSi12 (EN AC-44100)", "Otomotiv yan sanayi ve makine için hafif, rijit braketler.", "braket"),
    ("pirinc-dokum", "PR-01", "Vana gövdesi", "CuZn39Pb1Al-C (CC754S)", "Küresel ve sürgülü vana gövdeleri; temiz talaşlı işleme.", "vana-govdesi"),
    ("pirinc-dokum", "PR-02", "Rakor ve bağlantı parçası", "CuZn33Pb2-C (CC750S)", "Altıgen somunlu rakorlar ve dişli bağlantı parçaları.", "rakor"),
    ("pirinc-dokum", "PR-03", "T armatür", "CuZn35Mn2Al1Fe1-C (CC765S)", "Yük altında çalışan dağıtım ve armatür parçaları.", "armatur"),
    ("bronz-dokum", "BR-01", "Flanşlı burç", "CuSn10-C (CC480K)", "Kaymalı yatak ve burçlar; yüksek aşınma dayanımı.", "burc"),
    ("bronz-dokum", "BR-02", "Sonsuz vida çarkı", "CuSn12-C (CC483K)", "Ağır yük, düşük hız; redüktör çark ham dökümleri.", "sonsuz-vida-carki"),
    ("bronz-dokum", "BR-03", "Pompa çarkı", "CuAl10Fe5Ni5-C (CC333G)", "Deniz suyu ve zorlu ortamlar için alüminyum bronzu çarklar.", "pompa-carki"),
    ("zamak-dokum", "ZM-01", "Kulp ve kol", "Zamak 5 (ZnAl4Cu1)", "Mobilya ve kapı kulpları; krom ve nikel kaplamaya hazır.", "kulp"),
    ("zamak-dokum", "ZM-02", "Menteşe", "Zamak 3 (ZnAl4)", "Boyutsal kararlılığı yüksek menteşe ve donanım parçaları.", "mentese"),
    ("zamak-dokum", "ZM-03", "Kilit gövdesi", "Zamak 2 (ZnAl4Cu3)", "Sertlik ve aşınma dayanımı gereken kilit gövdeleri.", "kilit-govdesi"),
    ("anot-dokum", "AN-01", "Alüminyum anot bloğu", "Al %99,80", "Analizli, ölçü ve ağırlığı sabit anot blokları.", "img:anot-dokum.jpg"),
    ("anot-dokum", "AN-02", "Paletli anot sevkiyatı", "Al %99,80 · 2,5 t palet", "Ambalajlı, istiflenmiş 2,5 tonluk paletler.", "img:anot-palet-ambalaj.jpg"),
    ("anot-dokum", "AN-03", "Alüminyum hammadde", "İthal külçe · %99,80", "Yurt dışı menşeli, saflığı belgelenmiş külçe hammadde.", "img:anot-aluminyum-hammadde.jpg"),
]


def visual(key, asset_prefix="[[A]]img/", alt=""):
    if key.startswith("img:"):
        return '<img src="%s%s" alt="%s" loading="lazy" decoding="async" width="600" height="450">' % (asset_prefix, key[4:], alt)
    return DRAW[key]()

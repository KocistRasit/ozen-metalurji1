# -*- coding: utf-8 -*-
"""Özen Metalurji PDF ürün kataloğu.

Kullanım:  python3 src/catalog.py
Çıktı:     katalog/ozen-metalurji-urun-katalogu.pdf  ve  katalog/katalog-kapak.png
(Playwright + Chromium ile A4 yazdırılır. Site derlemesi bu dosyaları dist/katalog/ altına kopyalar.)
"""
import os, sys, re, base64, mimetypes
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from data import OFFICE, FACTORY, EMAIL, MACHINES, SITE_URL  # noqa
from parts import GROUPS, PRODUCTS, DRAW  # noqa
import ui  # noqa
from pages_services import SVC  # noqa

OUT = os.path.join(ROOT, "katalog")
IMG = os.path.join(ROOT, "assets-img")
SITE = "www.ozenmetalurji.com.tr"
YEAR = "2026"


def data_uri(fn):
    p = os.path.join(IMG, fn)
    if not os.path.exists(p):
        p = os.path.join(HERE, "assets", "img", fn)
    mt = mimetypes.guess_type(p)[0] or "image/jpeg"
    with open(p, "rb") as f:
        return "data:%s;base64,%s" % (mt, base64.b64encode(f.read()).decode())


def vis(key, alt=""):
    if key.startswith("img:"):
        return '<img src="%s" alt="%s">' % (data_uri(key[4:]), escape(alt))
    return DRAW[key]("c" + re.sub(r"\W", "", key))


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def qr_svg(url):
    try:
        import segno
        q = segno.make(url, error="m")
        import io
        b = io.BytesIO()
        q.save(b, kind="svg", scale=4, border=0, dark="#0b2b4f", xmldecl=False, svgns=True)
        return b.getvalue().decode()
    except Exception:
        return ""


LOGO = ui.LOGO
PAGE_NO = [0]


def page(content, cls="", foot=True, title=""):
    PAGE_NO[0] += 1
    f = ""
    if foot:
        f = ('<footer class="pf"><span class="pf-brand">ÖZEN METALURJİ · Ürün Kataloğu %s</span>'
             '<span>%s</span><span class="pf-n">%02d</span></footer>') % (YEAR, escape(title), PAGE_NO[0])
    return '<section class="page %s">%s%s</section>' % (cls, content, f)


def head_band(code, kicker, title, lead=""):
    return ('<header class="band"><div class="band-code">%s</div><div><p class="kick">%s</p><h1>%s</h1>%s</div></header>'
            % (code, kicker, title, '<p class="band-lead">%s</p>' % lead if lead else ""))


# ------------------------------------------------------------------ sayfalar
def cover():
    return page("""
<div class="cv-photo" style="background-image:url('%(photo)s')"></div>
<div class="cv-panel">
  <div class="cv-logo">%(logo)s<div><b>ÖZEN</b><span>METALURJİ · 1974</span></div></div>
  <p class="cv-kick">Ürün Kataloğu %(year)s</p>
  <h1>ALÜMİNYUM<br>PİRİNÇ · BRONZ<br>ZAMAK DÖKÜM</h1>
  <p class="cv-sub">ve %%99,80 saf alüminyum anot üretimi</p>
  <ul class="cv-list"><li>Model, kalıp ve maça</li><li>Kum ve kokil döküm</li><li>XRF ile doğrulanan alaşım</li></ul>
</div>
<div class="cv-parts">%(p1)s%(p2)s%(p3)s</div>
<div class="cv-foot"><span>%(site)s</span><span>%(tel)s</span><span>%(email)s</span></div>
""" % {"photo": data_uri("ozen-metalurji-banner.jpg"), "logo": LOGO, "year": YEAR, "site": SITE,
       "tel": OFFICE["phone_display"], "email": EMAIL,
       "p1": DRAW["vana-govdesi"]("cv1"), "p2": DRAW["sonsuz-vida-carki"]("cv2"), "p3": DRAW["pompa-govdesi"]("cv3")},
        cls="cover", foot=False)


def about():
    toc = "".join('<li><span class="toc-code">%s</span>%s<span class="toc-dots"></span><span class="toc-p">%02d</span></li>'
                  % (c, escape(n), 4 + i) for i, (_, c, n, _, _) in enumerate(GROUPS))
    return page("""
%(band)s
<div class="two">
  <div>
    <p class="lead">Özen Metalurji; teknik resminizden model ve kalıba, XRF ile doğrulanmış alaşımdan sevkiyata kadar dökümün her adımını Kastamonu Abana'daki fabrikasında tek elden yürüten bir demir dışı metal dökümhanesidir.</p>
    <p>Firmamız 1974'te <b>Mehmet ve Cemal Baş</b> kardeşler tarafından <b>Özen Döküm Sanayi</b> unvanıyla İstanbul Topçular'da kuruldu. 2007'de <b>Murat, Mustafa ve Musa Baş</b> kardeşler bayrağı devraldı ve firma <b>Özen Metalurji Makine ve Kalıp Sanayi</b> unvanıyla yoluna devam etti.</p>
    <p>2014'ten bu yana üretim, Kastamonu Abana'da <b>2.000 m² açık ve 1.000 m² kapalı</b> alana sahip fabrikamızda sürüyor. İstanbul Eyüpsultan'daki ofisimiz satış, teklif ve proje koordinasyonunu yürütüyor.</p>
    <p>Makine yedek parçası, cam sanayi, plastik şişirme kalıpları, tekstil yedek parçaları, otomotiv yan sanayi ve anot döküm sistemleri başta olmak üzere yurt içi ve yurt dışındaki müşterilerimize üretim yapıyoruz.</p>
    <div class="tl">
      <div><b>1974</b><span>Özen Döküm Sanayi, Topçular / İstanbul</span></div>
      <div><b>2007</b><span>Özen Metalurji Makine ve Kalıp Sanayi</span></div>
      <div><b>2014</b><span>Abana / Kastamonu fabrikası</span></div>
      <div><b>Bugün</b><span>Al, pirinç, bronz, zamak, anot döküm</span></div>
    </div>
  </div>
  <div>
    <div class="photo"><img src="%(ph)s" alt=""></div>
    <div class="stats">
      <div><b>50+</b><span>yıllık tecrübe</span></div>
      <div><b>3.000 m²</b><span>Abana tesisi</span></div>
      <div><b>500 kg</b><span>indüksiyonla ergitme</span></div>
      <div><b>%%99,80</b><span>anot alüminyum saflığı</span></div>
    </div>
    <h3 class="toc-h">İçindekiler</h3>
    <ol class="toc"><li><span class="toc-code">··</span>Hizmet yelpazesi ve yöntem seçimi<span class="toc-dots"></span><span class="toc-p">03</span></li>%(toc)s
    <li><span class="toc-code">··</span>Tesis ve makine parkuru<span class="toc-dots"></span><span class="toc-p">10</span></li>
    <li><span class="toc-code">··</span>Kalite, süreç ve teklif<span class="toc-dots"></span><span class="toc-p">11</span></li>
    <li><span class="toc-code">··</span>İletişim<span class="toc-dots"></span><span class="toc-p">12</span></li></ol>
  </div>
</div>""" % {"band": head_band("01", "Biz Kimiz", "1974'ten bu yana döküm"), "ph": data_uri("anot-dokum.jpg"), "toc": toc},
        title="Hakkımızda")


def overview():
    cards = "".join('<div class="ov-card"><span class="ov-code">%s</span><div class="ov-vis">%s</div><h3>%s</h3><p>%s</p></div>'
                    % (c, vis(next(p[5] for p in PRODUCTS if p[0] == s), n) if not s.startswith("anot") else vis("img:anot-palet-ambalaj.jpg"),
                       escape(n), escape(intro)) for s, c, n, _, intro in GROUPS)
    rows = [("Alüminyum kum döküm", "Numune – orta seri", "Düşük kalıp maliyeti, büyük ve karmaşık parça", "Gövde, kapak, kalıp parçası"),
            ("Alüminyum kokil döküm", "Orta – yüksek seri", "Tekrarlanabilir ölçü, düzgün yüzey", "Otomotiv ve makine parçaları"),
            ("Pirinç (sarı) döküm", "Numune – seri", "Kolay işlenebilirlik, korozyon direnci", "Vana, rakor, armatür"),
            ("Bronz (kızıl) döküm", "Numune – seri", "Aşınma ve sürtünme dayanımı", "Burç, yatak, dişli"),
            ("Zamak döküm", "Orta – yüksek seri", "İnce detay, kaplamaya uygun yüzey", "Kulp, kilit, aksesuar"),
            ("Alüminyum anot döküm", "Tonaj bazlı", "%99,80 saf Al, paletli sevkiyat", "Anot blokları")]
    table = ('<table><thead><tr><th>Yöntem / alaşım</th><th>En uygun adet</th><th>Öne çıkan avantaj</th><th>Tipik parçalar</th></tr></thead><tbody>%s</tbody></table>'
             % "".join("<tr><th>%s</th><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in rows))
    return page("""%s<div class="ov-grid">%s</div><h3 class="sub-h">Hangi yöntem size uygun?</h3>%s""" % (
        head_band("02", "Hizmet Yelpazesi", "Altı ürün grubu, tek çatı", "Alaşımı ve yöntemi parçanızın kullanım yerine göre seçiyoruz. Model, kalıp, maça ve analiz kendi bünyemizde."),
        cards, table), title="Hizmet yelpazesi")


def group_page(i, g):
    slug, code, name, mat, intro = g
    d = SVC[slug]
    when = "".join("<li>%s</li>" % escape(w) for w in d["when"])
    if d.get("alloys"):
        h, rows = d["alloys"]
        spec = ('<table class="alloy"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (
            "".join("<th>%s</th>" % x for x in h),
            "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if j == 0 else "<td>%s</td>") % escape(c) for j, c in enumerate(r)) for r in rows)))
        spec_h = "Sık talep edilen alaşımlar"
    else:
        spec = '<table class="alloy facts"><tbody>%s</tbody></table>' % "".join(
            "<tr><th>%s</th><td>%s</td></tr>" % (escape(k), escape(v)) for k, v in d["facts"])
        spec_h = "Ürün özeti"
    prods = "".join('<div class="pc"><div class="pc-vis">%s</div><div class="pc-b"><span class="pc-code">%s</span><h3>%s</h3>'
                    '<p class="pc-al">%s</p><p>%s</p></div></div>' % (vis(v, n), c, escape(n), escape(a), escape(ds))
                    for gg, c, n, a, ds, v in PRODUCTS if gg == slug)
    pros = "".join('<div class="pro"><b>%s</b><span>%s</span></div>' % (escape(a), escape(b)) for a, b in d["pros"])
    return page("""%(band)s
<div class="gp-top"><div class="gp-ans"><p class="kick-s">%(q)s</p><p>%(a)s</p></div>
<div class="gp-when"><p class="kick-s">Ne zaman tercih edilir?</p><ul>%(when)s</ul></div></div>
<div class="pcs">%(prods)s</div>
<h3 class="sub-h">%(spec_h)s</h3>%(spec)s
<div class="pros">%(pros)s</div>""" % {
        "band": head_band(code, "Ürün Grubu %02d / 06" % (i + 1), escape(name), escape(intro)),
        "q": escape(d["q"]), "a": escape(d["a"]), "when": when, "prods": prods, "spec_h": spec_h, "spec": spec, "pros": pros},
        title=name, cls="gp gp-" + mat)


def plant():
    mach = "".join('<div class="mg"><h3>%s</h3><ul>%s</ul></div>' % (escape(g), "".join("<li>%s</li>" % escape(m) for m in items))
                   for g, items in MACHINES)
    gal = "".join('<figure><img src="%s" alt=""><figcaption>%s</figcaption></figure>' % (data_uri(f), c) for f, c in (
        ("anot-dokum.jpg", "Üretim holü"), ("anot-malzeme-depolama.jpg", "Malzeme depolama"),
        ("anot-palet-ambalaj.jpg", "2,5 t paletler"), ("anot-aluminyum-hammadde.jpg", "Tıra yükleme")))
    return page("""%s
<div class="plants"><div class="pl"><p class="kick-s">Üretim</p><h3>Abana Döküm Fabrikası</h3><p>2014'te faaliyete geçen fabrikamız 2.000 m² açık ve 1.000 m² kapalı alan üzerinde kuruludur. Ergitme, kalıplama, maça, döküm, dekopaj, kumlama ve analiz aynı tesiste yapılır.</p><p class="addr">%s, Abana / Kastamonu · %s</p></div>
<div class="pl"><p class="kick-s">Satış ve proje</p><h3>İstanbul Merkez Ofis</h3><p>Eyüpsultan Topçular'daki ofisimiz teklif, teknik görüşme, numune onayı ve sevkiyat koordinasyonunu yürütür.</p><p class="addr">%s, Eyüpsultan / İstanbul · %s</p></div></div>
<h3 class="sub-h">Makine parkuru</h3><div class="mgrid">%s</div>
<div class="gal">%s</div>""" % (head_band("03", "Tesislerimiz", "Tesis ve makine parkuru", "Tek seferde 500 kg'a kadar indüksiyonla ergitme; alüminyum için ayrı rezistanslı ocaklar."),
                                FACTORY["street"], FACTORY["phone_display"], OFFICE["street"], OFFICE["phone_display"], mach, gal),
                title="Tesis ve makine parkuru")


def quality():
    steps = [("Teknik resim ve teklif", "Resim, alaşım ve adet bilgisiyle yöntem (kum / kokil) ve fiyat netleşir."),
             ("Çekme ve işleme payı", "Metalin çekmesi ve talaş payları hesaplanır; ölçü riski numuneden önce çözülür."),
             ("Model, kalıp ve maça", "Modelhanemizde hazırlanır; maçalar tam otomatik maça makinesinde üretilir."),
             ("Ergitme ve analiz", "İndüksiyon veya rezistanslı ocakta ergitme; XRF ile bileşim, IMPAC ile sıcaklık kontrolü."),
             ("Döküm ve ilk numune", "İlk numune dökülür, ölçü ve analiz değerleri sizinle paylaşılır."),
             ("Seri üretim ve sevkiyat", "Dekopaj, kumlama, kontrol ve ambalaj sonrası yurt içi ve yurt dışına sevkiyat.")]
    st = "".join('<li><b>%02d</b><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, a, b) for i, (a, b) in enumerate(steps))
    need = ["<b>Teknik resim:</b> PDF ölçülü resim; mümkünse STEP veya DWG/DXF. Resim yoksa numune parça.",
            "<b>Alaşım:</b> Standart adı (ör. AlSi12, CuSn10, Zamak 3) ya da parçanın çalıştığı ortam.",
            "<b>Adet:</b> Numune adedi ve yıllık tahmini ihtiyaç.",
            "<b>Kritik ölçüler:</b> İşlenecek yüzeyler ve toleranslar.",
            "<b>Teslim durumu:</b> Ham, kumlanmış veya işlenmiş.",
            "<b>Belge:</b> Kimyasal analiz raporu veya ek test ihtiyacı.",
            "<b>Sevkiyat:</b> Teslim adresi, ambalaj ve palet beklentisi."]
    return page("""%s
<div class="two">
  <div><h3 class="sub-h first">Üretim sürecimiz</h3><ol class="steps">%s</ol></div>
  <div>
    <div class="xrf"><p class="kick-s">Laboratuvar</p><h3>Bruker S1 TITAN XRF</h3><p>Ergitilen metalin kimyasal bileşimi tam kalibrasyonlu XRF cihazımızla döküm öncesinde ve sonrasında ölçülür; talep edilirse partiyle birlikte raporlanır. Döküm sıcaklığı IMPAC ölçüm cihazıyla takip edilir.</p></div>
    <h3 class="sub-h">Teklif için gerekenler</h3><ol class="need">%s</ol>
    <div class="policy"><p class="kick-s">Kalite politikamız</p><p>Müşteri memnuniyetini ihtiyaç ve talepler doğrultusunda en üst seviyede tutmak; tekrarlanabilir kaliteyi, dürüstlüğü, güvenilirliği ve sürekli yeniliği değerlerimizin başında görmek.</p></div>
  </div>
</div>""" % (head_band("04", "Kalite ve Süreç", "Teknik resimden sevkiyata", "Alaşımı tahmine bırakmıyoruz: her ergitmede XRF ile ölçüm, onaylı ilk numune ve tekrarlanabilir seri üretim."),
             st, "".join("<li>%s</li>" % n for n in need)), title="Kalite, süreç ve teklif")


def back():
    def loc(l, extra=""):
        return ('<div class="bc-loc"><p class="kick-s">%s</p><h3>%s</h3><p>%s<br>%s / %s</p><p>Tel: %s%s<br>Faks: %s</p></div>'
                % (l["label"], l["name"], l["street"], l["district"], l["city"], l["phone_display"], extra, l["fax_display"]))
    return page("""
<div class="bc-top">
  <div class="cv-logo">%(logo)s<div><b>ÖZEN</b><span>METALURJİ · 1974</span></div></div>
  <h1>Parçanızı konuşalım.</h1>
  <p class="bc-lead">Teknik resim, alaşım ve adet bilgisini gönderin; yöntem önerisiyle birlikte teklifimizi hazırlayalım.</p>
  <div class="bc-cta"><span>%(email)s</span><span>%(tel)s</span></div>
</div>
<div class="bc-grid">%(l1)s%(l2)s
  <div class="bc-qr"><div class="qr">%(qr)s</div><p>%(site)s</p></div>
</div>
<p class="bc-legal">Özen Metalurji Makine ve Kalıp San. Tic. Ltd. Şti. · Ürün görselleri ürün tiplerini temsil eden çizimlerdir; tüm parçalar müşterinin teknik resmine göre siparişe özel üretilir. Teknik bilgiler bilgilendirme amaçlıdır; nihai alaşım ve ölçüler sipariş aşamasında yazılı olarak teyit edilir. © %(year)s</p>
""" % {"logo": LOGO, "email": EMAIL, "tel": OFFICE["phone_display"], "site": SITE, "year": YEAR,
       "l1": loc(OFFICE, " / " + OFFICE["phone_alt_display"]), "l2": loc(FACTORY), "qr": qr_svg("https://" + SITE)},
        cls="backc", foot=False)


CSS = r"""
@page{size:A4;margin:0}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{font:400 9.4pt/1.55 Rubik,Arial,sans-serif;color:#2b333d;-webkit-print-color-adjust:exact;print-color-adjust:exact}
h1,h2,h3{font-family:Rubik,Arial,sans-serif;color:#141b24;margin:0}
p{margin:0 0 2.4mm}
.page{position:relative;width:210mm;height:297mm;overflow:hidden;padding:0 14mm 18mm;page-break-after:always;break-after:page;background:#fff}
.page:last-child{page-break-after:auto}
.pf{position:absolute;left:14mm;right:14mm;bottom:8mm;display:flex;justify-content:space-between;align-items:center;font-size:7.4pt;color:#8794a5;border-top:.3mm solid #e2e7ee;padding-top:2.5mm}
.pf-brand{font:700 7.4pt 'Roboto Condensed',Arial;letter-spacing:.12em;color:#1f86c9}
.pf-n{display:inline-grid;place-items:center;width:8mm;height:8mm;background:#1f86c9;color:#fff;font:700 9pt 'Roboto Condensed'}
.kick,.kick-s{font:700 10pt/1.2 'Roboto Condensed',Arial;color:#1f86c9;margin:0 0 1.4mm}
.kick-s{font-size:9pt;letter-spacing:.02em}
.band{display:flex;gap:6mm;align-items:center;margin:0 -14mm 7mm;padding:11mm 14mm 9mm;background:linear-gradient(160deg,#2a97d7,#1667a6);color:#fff;border-bottom-right-radius:28mm}
.band h1{color:#fff;font-size:23pt;line-height:1.1}
.band .kick{color:#cdeeff}
.band-lead{color:#e6f5ff;margin:2mm 0 0;max-width:140mm;font-size:9.6pt}
.band-code{flex:none;display:grid;place-items:center;width:20mm;height:20mm;border:.5mm solid rgba(255,255,255,.6);font:700 15pt 'Roboto Condensed';letter-spacing:.06em}
.lead{font-size:11pt;color:#141b24;font-weight:500}
.two{display:grid;grid-template-columns:1fr 1fr;gap:8mm}
.photo img{width:100%;height:58mm;object-fit:cover;display:block}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:0;margin:4mm 0;border:.3mm solid #e2e7ee}
.stats div{padding:3.4mm;border-bottom:.3mm solid #e2e7ee;border-right:.3mm solid #e2e7ee}
.stats div:nth-child(2n){border-right:0}.stats div:nth-child(n+3){border-bottom:0}
.stats b{display:block;font:700 17pt/1 'Roboto Condensed';color:#1f86c9}
.stats span{font-size:8pt;color:#647182}
.tl{margin-top:4mm;border-left:.6mm solid #1f86c9;padding-left:4mm}
.tl div{margin-bottom:2.2mm}.tl b{font:700 11pt 'Roboto Condensed';color:#1f86c9;display:block}.tl span{font-size:8.6pt;color:#647182}
.toc-h{font-size:12pt;margin:5mm 0 2mm}
.toc{list-style:none;padding:0;margin:0}
.toc li{display:flex;align-items:center;gap:2.4mm;padding:1.7mm 0;border-bottom:.3mm solid #eef1f5;font-size:9pt}
.toc-code{flex:none;width:9mm;font:700 8.6pt 'Roboto Condensed';color:#1f86c9}
.toc-dots{flex:1}.toc-p{font:700 9pt 'Roboto Condensed';color:#141b24}
.ov-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.ov-card{position:relative;border:.3mm solid #e2e7ee;padding:0 0 3.6mm}
.ov-code{position:absolute;left:0;top:0;background:#1f86c9;color:#fff;font:700 9pt 'Roboto Condensed';padding:1.2mm 2.4mm;z-index:1}
.ov-vis{height:38mm;background:radial-gradient(120% 90% at 50% 20%,#fff,#eef2f6);display:grid;place-items:center;overflow:hidden}
.ov-vis svg{width:88%;height:auto}.ov-vis img{width:100%;height:100%;object-fit:cover}
.ov-card h3{font-size:10.4pt;margin:3mm 3.6mm 1.2mm}.ov-card p{font-size:8.2pt;color:#647182;margin:0 3.6mm}
.sub-h{font-size:12pt;margin:6mm 0 2.6mm;padding-left:3mm;border-left:1mm solid #1f86c9}
.sub-h.first{margin-top:0}
table{width:100%;border-collapse:collapse;font-size:8.4pt}
th,td{text-align:left;padding:2.2mm 2.6mm;border-bottom:.3mm solid #e2e7ee;vertical-align:top}
thead th{background:#0b2b4f;color:#fff;font:700 7.8pt 'Roboto Condensed';letter-spacing:.06em;text-transform:uppercase}
tbody tr:nth-child(even){background:#f6f8fb}
tbody th{font-weight:600;color:#141b24}
.gp-top{display:grid;grid-template-columns:1.25fr 1fr;gap:6mm;margin-bottom:5mm}
.gp-ans{background:#e8f4fc;border-left:1mm solid #1f86c9;padding:3.6mm 4mm}
.gp-ans p:last-child{margin:0;font-size:8.8pt}
.gp-when ul{margin:0;padding:0;list-style:none}
.gp-when li{position:relative;padding-left:5mm;margin-bottom:1.5mm;font-size:8.8pt}
.gp-when li::before{content:"";position:absolute;left:0;top:1.6mm;width:2.4mm;height:1.2mm;border-left:.5mm solid #1f86c9;border-bottom:.5mm solid #1f86c9;transform:rotate(-45deg)}
.pcs{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.pc{border:.3mm solid #e2e7ee}
.pc-vis{height:44mm;background:radial-gradient(120% 90% at 50% 20%,#fff,#eef2f6);display:grid;place-items:center;overflow:hidden}
.pc-vis svg{width:92%;height:auto}.pc-vis img{width:100%;height:100%;object-fit:cover}
.pc-b{padding:3mm 3.4mm 3.4mm;border-top:.8mm solid #1f86c9}
.pc-code{font:700 7.6pt 'Roboto Condensed';letter-spacing:.12em;color:#1f86c9}
.pc h3{font-size:10.6pt;margin:.8mm 0 .8mm}
.pc-al{font-size:7.8pt;color:#647182;margin-bottom:1.4mm}
.pc p:last-child{font-size:8.2pt;margin:0}
.pros{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin-top:4.5mm}
.pro{background:#f3f5f8;border-top:.8mm solid #1f86c9;padding:3mm}
.pro b{display:block;font-size:9pt;color:#141b24;margin-bottom:.8mm}.pro span{font-size:8pt;color:#647182}
.gp-brass .band{background:linear-gradient(160deg,#2a97d7,#1667a6)}
.plants{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.pl{border:.3mm solid #e2e7ee;border-top:.8mm solid #1f86c9;padding:4mm}
.pl h3{font-size:11pt;margin-bottom:1.6mm}.pl p{font-size:8.6pt}.addr{color:#647182;margin:0}
.mgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}
.mg{background:#f3f5f8;padding:3.4mm}
.mg h3{font-size:9.4pt;padding-bottom:1.4mm;border-bottom:.6mm solid #1f86c9;display:inline-block;margin-bottom:2mm}
.mg ul{margin:0;padding-left:3.6mm;font-size:8pt}.mg li{margin-bottom:1mm}
.gal{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:5mm}
.gal figure{margin:0;position:relative;height:40mm;overflow:hidden}
.gal img{width:100%;height:100%;object-fit:cover}
.gal figcaption{position:absolute;left:0;right:0;bottom:0;padding:5mm 2.4mm 1.8mm;background:linear-gradient(transparent,rgba(11,43,79,.9));color:#fff;font-size:7.8pt}
.steps{list-style:none;padding:0;margin:0}
.steps li{display:flex;gap:3.4mm;margin-bottom:3.4mm}
.steps b{flex:none;display:grid;place-items:center;width:10mm;height:10mm;border-radius:50%;background:#1f86c9;color:#fff;font:700 10pt 'Roboto Condensed'}
.steps h3{font-size:10pt;margin:.8mm 0 .6mm}.steps p{font-size:8.4pt;color:#647182;margin:0}
.xrf{background:linear-gradient(160deg,#2a97d7,#1667a6);color:#fff;padding:4.4mm}
.xrf .kick-s{color:#cdeeff}.xrf h3{color:#fff;font-size:12pt;margin-bottom:1.4mm}.xrf p:last-child{margin:0;font-size:8.6pt;color:#eaf7ff}
.need{margin:0;padding-left:5mm;font-size:8.6pt}.need li{margin-bottom:1.4mm}.need b{color:#141b24}
.policy{margin-top:4mm;background:#f3f5f8;padding:3.6mm}.policy p:last-child{margin:0;font-size:8.4pt}
/* kapak */
.cover{padding:0;background:#0b2b4f}
.cv-photo{position:absolute;inset:0;background-size:cover;background-position:62% center;filter:grayscale(1) brightness(.85)}
.cv-panel{position:absolute;left:0;top:0;width:142mm;height:206mm;background:linear-gradient(160deg,rgba(42,151,215,.97),rgba(22,103,166,.98));border-bottom-right-radius:70mm;padding:16mm 14mm;color:#fff}
.cv-logo{display:flex;align-items:center;gap:3mm;margin-bottom:22mm}
.cv-logo svg{width:16mm;height:16mm;background:#fff;border-radius:3mm;padding:1.4mm}
.cv-logo b{display:block;font:800 19pt/1 Rubik;letter-spacing:.06em;color:#fff}
.cv-logo span{font:700 7.4pt 'Roboto Condensed';letter-spacing:.22em;color:#cdeeff}
.cv-kick{font:500 14pt Rubik;color:#e6f5ff;margin-bottom:5mm}
.cover h1{color:#fff;font-size:33pt;line-height:1.1;letter-spacing:.01em}
.cv-sub{font:500 10pt 'Roboto Condensed';letter-spacing:.16em;text-transform:uppercase;color:#cfeeff;margin-top:5mm}
.cv-list{list-style:none;padding:0;margin:9mm 0 0;display:flex;gap:2.4mm;flex-wrap:wrap}
.cv-list li{border:.3mm solid rgba(255,255,255,.55);border-radius:20mm;padding:1.6mm 3.6mm;font-size:8.4pt}
.cv-parts{position:absolute;left:10mm;right:10mm;bottom:22mm;display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.cv-parts svg{width:100%;height:auto;background:rgba(255,255,255,.93);border-radius:2mm}
.cv-foot{position:absolute;left:0;right:0;bottom:0;height:13mm;background:#0b2b4f;color:#dce8f5;display:flex;justify-content:space-around;align-items:center;font-size:9pt}
/* arka kapak */
.backc{padding:0;background:#0b2b4f;color:#dce8f5}
.bc-top{background:linear-gradient(160deg,#2a97d7,#1667a6);padding:18mm 14mm 16mm;border-bottom-right-radius:60mm}
.bc-top h1{color:#fff;font-size:30pt;margin-bottom:3mm}
.bc-lead{color:#e6f5ff;font-size:11pt;max-width:140mm}
.bc-cta{display:flex;gap:4mm;margin-top:6mm}
.bc-cta span{background:#fff;color:#1667a6;font-weight:600;padding:2.6mm 5mm;border-radius:20mm;font-size:10pt}
.bc-grid{display:grid;grid-template-columns:1fr 1fr .8fr;gap:6mm;padding:14mm 14mm 0}
.bc-loc{border-top:.8mm solid #2aa5e2;padding-top:4mm}
.bc-loc .kick-s{color:#7cd0f7}.bc-loc h3{color:#fff;font-size:12pt;margin-bottom:2mm}.bc-loc p{font-size:9pt}
.bc-qr{text-align:center}.qr{background:#fff;padding:4mm;display:inline-block}.qr svg{width:32mm;height:32mm;display:block}
.bc-qr p{margin-top:2mm;font-size:8.6pt;color:#fff}
.bc-legal{position:absolute;left:14mm;right:14mm;bottom:10mm;font-size:7.4pt;color:#8ea3bb;border-top:.3mm solid rgba(255,255,255,.15);padding-top:3mm;margin:0}
.part-svg{display:block}
"""


def fonts_css():
    """Google Fonts'u indirip base64 gömer (yazdırma çevrimdışı ve tutarlı olsun)."""
    cache = os.path.join(OUT, "_fonts.css")
    if os.path.exists(cache):
        return open(cache, encoding="utf-8").read()
    import urllib.request
    ua = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
    url = "https://fonts.googleapis.com/css2?family=Rubik:wght@300..800&family=Roboto+Condensed:wght@500;700&display=block"
    css = urllib.request.urlopen(urllib.request.Request(url, headers=ua)).read().decode()
    # yalnız latin ve latin-ext alt kümeleri (Türkçe karakterler latin-ext'te)
    blocks = re.findall(r"/\* ([\w-]+) \*/\s*(@font-face\s*{[^}]*})", css)
    out = []
    for sub, b in blocks:
        if sub not in ("latin", "latin-ext"):
            continue
        fu = re.search(r"url\(([^)]+)\)", b).group(1)
        data = urllib.request.urlopen(urllib.request.Request(fu, headers=ua)).read()
        out.append(b.replace(fu, "data:font/woff2;base64," + base64.b64encode(data).decode()))
    res = "".join(out)
    with open(cache, "w", encoding="utf-8") as f:
        f.write(res)
    return res


def build_html():
    PAGE_NO[0] = 0
    pages = [cover(), about(), overview()] + [group_page(i, g) for i, g in enumerate(GROUPS)] + [plant(), quality(), back()]
    return ('<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Özen Metalurji Ürün Kataloğu %s</title>'
            '<style>%s%s</style></head><body>%s</body></html>') % (YEAR, fonts_css(), CSS, "".join(pages))


def main():
    os.makedirs(OUT, exist_ok=True)
    html = build_html()
    src = os.path.join(OUT, "_katalog.html")
    with open(src, "w", encoding="utf-8") as f:
        f.write(html)
    pdf = os.path.join(OUT, ui.CATALOG_FILE)
    js = r"""
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});
await p.goto('file://'+process.argv[2],{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:process.argv[3],format:'A4',printBackground:true,preferCSSPageSize:true,
  tagged:true,outline:true});
await p.screenshot({path:process.argv[4],clip:{x:0,y:0,width:794,height:1123}});
await b.close();})();"""
    jsf = os.path.join(OUT, "_render.js")
    with open(jsf, "w") as f:
        f.write(js)
    cover_png = os.path.join(OUT, "katalog-kapak-buyuk.png")
    rc = os.system('node "%s" "%s" "%s" "%s"' % (jsf, src, pdf, cover_png))
    if rc:
        raise SystemExit("PDF üretilemedi")
    try:
        from PIL import Image
        im = Image.open(cover_png).convert("RGB")
        im.thumbnail((840, 1188))
        im.save(os.path.join(OUT, "katalog-kapak.png"), optimize=True)
        os.remove(cover_png)
    except Exception:
        os.replace(cover_png, os.path.join(OUT, "katalog-kapak.png"))
    os.remove(jsf)
    print("PDF:", pdf, os.path.getsize(pdf) // 1024, "KB")


if __name__ == "__main__":
    main()

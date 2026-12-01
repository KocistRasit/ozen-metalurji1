# -*- coding: utf-8 -*-
"""Ürünler (ürün kataloğu) sayfası."""
from html import escape
from ui import icon, page_hero, answer_box, product_cards, catalog_url
from parts import GROUPS, PRODUCTS
import schema as S

PAGES = []

groups_html = []
for slug, code, name, mat, intro in GROUPS:
    groups_html.append("""
<section class="pgroup" id="%(slug)s">
  <div class="pgroup-head"><span class="pgroup-code">%(code)s</span>
    <div><h2>%(name)s</h2><p>%(intro)s</p></div>
    <a class="read-more" href="[[B]]hizmetler/%(slug)s/">Alaşımlar ve teknik bilgi <span aria-hidden="true"></span></a></div>
  <div class="prod-grid">%(cards)s</div>
</section>""" % {"slug": slug, "code": code, "name": escape(name), "intro": escape(intro), "cards": product_cards(group=slug)})

chips = "".join('<li><a href="#%s">%s</a></li>' % (s, escape(n)) for s, _, n, _, _ in GROUPS)

body = page_hero("Ürünler", "Ürün kataloğu",
    "Alüminyum, pirinç, bronz ve zamak döküm parçalar ile alüminyum anot; ürün gruplarımız, tipik alaşımları ve kullanım alanları. Kataloğun tamamını PDF olarak indirebilirsiniz.",
    [("Ürünler", "urunler/")],
    extra='<div class="hero-actions"><a class="btn btn-white" href="%s" download>%s Kataloğu indir (PDF)</a>'
          '<a class="btn btn-ghost-light" href="[[B]]iletisim/#teklif">Teklif iste %s</a></div>' % (
              catalog_url(), icon("download", "ic ic-sm"), icon("arrow", "ic ic-sm"))) + """
<section class="section"><div class="wrap">
  <div class="cat-dl">
    <div class="cat-cover" aria-hidden="true"><img src="[[B]]katalog/katalog-kapak.png" alt="" width="420" height="594" loading="lazy" decoding="async"></div>
    <div class="cat-copy">
      <p class="kicker">PDF Katalog</p>
      <h2 class="h-big">Özen Metalurji Ürün Kataloğu 2026</h2>
      <p>Firma tanıtımı, altı ürün grubu, alaşım tabloları (EN standart adları ve malzeme numaraları), makine parkuru, kalite ve laboratuvar bilgileri ile teklif için gerekenler tek dosyada.</p>
      <ul class="ticks">
        <li>%(c)s 18 örnek ürün, 6 ürün grubu</li>
        <li>%(c)s 19 alaşım: EN adı, malzeme no. ve kullanım alanı</li>
        <li>%(c)s Makine parkuru ve ergitme kapasiteleri</li>
        <li>%(c)s İletişim ve iki konum bilgisi</li>
      </ul>
      <a class="btn btn-blue btn-lg" href="%(cat)s" download>%(dl)s PDF kataloğu indir</a>
      <p class="muted small">A4, 12 sayfa · Türkçe</p>
    </div>
  </div>
  %(answer)s
  <ul class="chips chips-nav" aria-label="Ürün grupları">%(chips)s</ul>
  %(groups)s
  <p class="note-sm">Görseller ürün tiplerini temsil eden çizimlerdir; tüm parçalar müşterinin teknik resmine göre siparişe özel üretilir.</p>
</div></section>
""" % {"c": icon("check", "ic ic-sm"), "cat": catalog_url(), "dl": icon("download", "ic ic-sm"),
       "answer": answer_box("Özen Metalurji hangi ürünleri üretiyor?",
                            "Teknik resme göre siparişe özel döküm parçalar üretir: alüminyum kum ve kokil döküm gövde, kapak, flanş, kasnak ve braketler; pirinç vana gövdesi, rakor ve armatürler; bronz burç, sonsuz vida çarkı ve pompa çarkları; zamak kulp, menteşe ve kilit gövdeleri; %99,80 saf alüminyumdan anot blokları."),
       "chips": chips, "groups": "".join(groups_html)}

PAGES.append(dict(slug="urunler", nav="urunler",
    title="Ürün Kataloğu | Alüminyum, Pirinç, Bronz, Zamak Döküm Parçalar — Özen Metalurji",
    description="Özen Metalurji ürün kataloğu: alüminyum kum ve kokil döküm, pirinç, bronz, zamak döküm parçalar ve %99,80 saf alüminyum anot. PDF katalog indir.",
    body=body,
    schema=[S.webpage("urunler/", "Ürün Kataloğu", "Döküm ürün grupları ve PDF katalog.", "CollectionPage"),
            S.breadcrumb([("Ürünler", "urunler/")]),
            S.itemlist("Döküm ürünleri", [("%s (%s)" % (n, a), "hizmetler/%s/" % g) for g, _, n, a, _, _ in PRODUCTS])]))

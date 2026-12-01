/* Özen Metalurji — küçük, bağımlılıksız etkileşimler */
(function () {
  var d = document, b = d.body;

  // Mobil menü
  var burger = d.querySelector('.burger');
  if (burger) burger.addEventListener('click', function () {
    var open = b.classList.toggle('nav-open');
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    burger.setAttribute('aria-label', open ? 'Menüyü kapat' : 'Menüyü aç');
  });

  // Alt menüler (dokunmatik + klavye)
  d.querySelectorAll('.nav-btn').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      var li = btn.parentElement, was = li.classList.contains('open');
      d.querySelectorAll('.has-sub.open').forEach(function (x) { x.classList.remove('open'); x.querySelector('.nav-btn').setAttribute('aria-expanded', 'false'); });
      if (!was) { li.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); }
      e.stopPropagation();
    });
  });
  d.addEventListener('click', function (e) {
    if (!e.target.closest('.has-sub')) d.querySelectorAll('.has-sub.open').forEach(function (x) { x.classList.remove('open'); });
  });
  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { b.classList.remove('nav-open'); d.querySelectorAll('.has-sub.open').forEach(function (x) { x.classList.remove('open'); }); }
  });

  // Aktif menü öğesi
  var here = location.pathname.replace(/index\.html$/, '');
  d.querySelectorAll('.nav a, .f-links a').forEach(function (a) {
    var p = a.pathname.replace(/index\.html$/, '');
    if (p === here) a.setAttribute('aria-current', 'page');
  });

  // Yıl
  d.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // Görsel yüklenemezse zarif yer tutucu
  d.querySelectorAll('figure img').forEach(function (img) {
    function miss() { var f = img.closest('figure'); if (f) { f.classList.add('img-missing'); img.style.visibility = 'hidden'; } }
    if (img.complete && img.naturalWidth === 0) miss(); else img.addEventListener('error', miss);
  });

  // Görünür olunca belirme
  if ('IntersectionObserver' in window) {
    var els = d.querySelectorAll('.svc-card,.why,.steps li,.map-card,.vm,.sector,.post-card,.mgroup,.pstep,.plant,.ai-card,.prod-grid .prod-card,.how-item,.blog-card,.sector-row li,.fs-grid figure,.pgroup-head');
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) {
      if (el.getBoundingClientRect().top < innerHeight) return; // ilk ekrandakiler hemen görünür
      el.classList.add('reveal'); io.observe(el);
    });
    // güvenlik: bağlantıyla sayfa ortasına atlanırsa veya gözlemci tetiklenmezse
    var flush = function () { els.forEach(function (el) { if (el.getBoundingClientRect().top < innerHeight * 1.1) el.classList.add('in'); }); };
    window.addEventListener('scroll', function () { clearTimeout(flush.t); flush.t = setTimeout(flush, 120); }, { passive: true });
  }

  // Kaydırmalı listeler (hizmet ve ürün kartları)
  function slider(track, btns) {
    if (!track) return;
    btns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var card = track.firstElementChild, step = card ? card.getBoundingClientRect().width + 20 : 300;
        var dir = +btn.dataset.dir, max = track.scrollWidth - track.clientWidth - 4;
        if (dir > 0 && track.scrollLeft >= max) track.scrollTo({ left: 0, behavior: 'smooth' });
        else if (dir < 0 && track.scrollLeft <= 4) track.scrollTo({ left: max, behavior: 'smooth' });
        else track.scrollBy({ left: dir * step, behavior: 'smooth' });
      });
    });
  }
  slider(d.getElementById('sol-track'), d.querySelectorAll('.sol-btn'));
  slider(d.getElementById('prod-track'), d.querySelectorAll('.ps-btn'));

  // Sayaçlar
  var nums = d.querySelectorAll('[data-count]');
  if (nums.length && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var co = new IntersectionObserver(function (en) {
      en.forEach(function (x) {
        if (!x.isIntersecting) return; co.unobserve(x.target);
        var el = x.target, to = parseFloat(el.dataset.count), dec = +(el.dataset.dec || 0), t0 = performance.now(), from = to > 1000 && to < 2100 ? 1900 : 0;
        var final = el.textContent;
        (function tick(t) {
          var k = Math.min(1, (t - t0) / 1400), e = 1 - Math.pow(1 - k, 3), v = from + (to - from) * e;
          el.textContent = k < 1 ? (dec ? v.toFixed(dec).replace('.', ',') : (el.dataset.plain !== undefined ? String(Math.round(v)) : Math.round(v).toLocaleString('tr-TR'))) : final;
          if (k < 1) requestAnimationFrame(tick);
        })(t0);
      });
    }, { threshold: .6 });
    nums.forEach(function (n) { co.observe(n); });
  }

  // Yukarı dön + kaydırınca gölgeli başlık
  var top = d.querySelector('.totop'), hdr = d.querySelector('.site-header');
  var onScroll = function () { var y = window.scrollY; if (top) top.classList.toggle('show', y > 700); if (hdr) hdr.classList.toggle('scrolled', y > 10); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // Teklif formu
  var form = d.getElementById('teklif');
  if (form) {
    var st = form.querySelector('.form-status');
    var q = new URLSearchParams(location.search);
    if (q.get('gonderildi') === '1') { st.textContent = 'Teşekkürler! Talebiniz bize ulaştı, en kısa sürede dönüş yapacağız.'; st.className = 'form-status ok'; }
    if (q.get('gonderildi') === '0') { st.textContent = 'Gönderim sırasında bir sorun oluştu. Lütfen 0 212 567 71 26 numarasından bize ulaşın.'; st.className = 'form-status err'; }
    if (b.dataset.static === '1') {
      // Önizleme (statik) sürümde sunucu yok: talebi e-posta taslağına dönüştür.
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        if (!form.reportValidity()) return;
        var f = new FormData(form), lines = [];
        [['ad', 'Ad soyad'], ['firma', 'Firma'], ['telefon', 'Telefon'], ['eposta', 'E-posta'], ['hizmet', 'Döküm türü'], ['adet', 'Adet'], ['mesaj', 'Mesaj']]
          .forEach(function (k) { var v = f.get(k[0]); if (v) lines.push(k[1] + ': ' + v); });
        location.href = 'mailto:' + form.dataset.mailto + '?subject=' + encodeURIComponent('Teklif talebi - ' + (f.get('firma') || f.get('ad'))) + '&body=' + encodeURIComponent(lines.join('\n') + '\n\n(Teknik resmi bu e-postaya ek olarak ekleyiniz.)');
        st.textContent = 'E-posta uygulamanız açılıyor. Teknik resminizi e-postaya eklemeyi unutmayın.'; st.className = 'form-status ok';
      });
    }
  }
})();

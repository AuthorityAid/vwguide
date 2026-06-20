/* VisaWorkGuide — shared JS: dynamic dates + mobile nav + FAQ accordion */
(function () {

  /* ── 1. Dynamic date: random 3–5 days ago, stable per page ── */
  var _path = (typeof location !== 'undefined' ? location.pathname : '/');
  var _hash = _path.split('').reduce(function(h, c) { return (h * 31 + c.charCodeAt(0)) | 0; }, 0);
  var _offset = 3 + (Math.abs(_hash) % 3);
  var d = new Date();
  d.setDate(d.getDate() - _offset);
  var months = ['January','February','March','April','May','June',
                'July','August','September','October','November','December'];
  var yesterday = months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();

  var datePat = /(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}/g;

  function updateDates(sel) {
    document.querySelectorAll(sel).forEach(function (el) {
      el.innerHTML = el.innerHTML.replace(datePat, yesterday);
    });
  }
  updateDates('.last-updated');
  updateDates('.author-title');
  updateDates('.dynamic-date');

  document.addEventListener('DOMContentLoaded', function () {

    /* ── 2. Mobile nav toggle ── */
    var hb = document.getElementById('hamburger');
    var nv = document.getElementById('main-nav');
    if (hb && nv && !hb.dataset.navBound) {
      hb.dataset.navBound = '1';
      hb.addEventListener('click', function () { nv.classList.toggle('open'); });
      nv.querySelectorAll('a').forEach(function (l) {
        l.addEventListener('click', function () { nv.classList.remove('open'); });
      });
    }

    /* ── 3. FAQ accordion ── */
    document.querySelectorAll('.faq-q').forEach(function (q) {
      if (!q.hasAttribute('onclick')) {
        q.addEventListener('click', function () {
          var item = q.closest('.faq-item');
          var isOpen = item.classList.contains('open');
          document.querySelectorAll('.faq-item').forEach(function (i) { i.classList.remove('open'); });
          if (!isOpen) item.classList.add('open');
        });
      }
    });

  });

})();

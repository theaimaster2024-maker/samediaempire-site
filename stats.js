/* Visitor counter: records one anonymous page view in our own database.
   No cookies and no personal data: only the page, where the visitor came from (site name only)
   and a random id kept in this browser so a person is counted once a day.
   Open any page with ?notrack=1 to stop counting your own browser, ?notrack=0 to count it again. */
(function () {
  try {
    var q = new URLSearchParams(location.search), ls = window.localStorage;
    if (q.get('notrack') === '1') ls.setItem('sa_notrack', '1');
    if (q.get('notrack') === '0') ls.removeItem('sa_notrack');
    if (ls.getItem('sa_notrack') || navigator.webdriver) return;
    if (/bot|crawl|spider|slurp|headless|lighthouse|preview|facebookexternalhit/i.test(navigator.userAgent)) return;
    if (location.hostname !== 'samediaempire.com' && location.hostname !== 'www.samediaempire.com') return;
    var id = ls.getItem('sa_vid');
    if (!id) {
      id = (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2)).replace(/-/g, '').slice(0, 24);
      ls.setItem('sa_vid', id);
    }
    var ref = '';
    try { var h = new URL(document.referrer).hostname.replace(/^www\./, ''); if (h && h !== 'samediaempire.com') ref = h; } catch (e) {}
    var path = location.pathname.replace(/index\.html$/, '') || '/';
    fetch('https://uftyyfrnqbeoyteafhxj.supabase.co/rest/v1/rpc/log_site_visit', {
      method: 'POST', keepalive: true,
      headers: { apikey: 'sb_publishable_oCnXmkcILvq0b5mL48HBAA_dmdGObIa', 'Content-Type': 'application/json' },
      body: JSON.stringify({ p_path: path, p_ref: ref, p_visitor: id })
    }).catch(function () {});
  } catch (e) {}
})();

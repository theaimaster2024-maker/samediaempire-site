/* Blog comments: visitors write, the owner approves in the app, then they show here. */
(function () {
  const box = document.getElementById('comments');
  if (!box) return;
  const slug = box.dataset.slug;
  const API = 'https://uftyyfrnqbeoyteafhxj.supabase.co/rest/v1/blog_comments';
  const KEY = 'sb_publishable_oCnXmkcILvq0b5mL48HBAA_dmdGObIa';
  const H = { apikey: KEY, 'Content-Type': 'application/json' };
  const list = box.querySelector('.c-list');
  const form = box.querySelector('form');
  const note = box.querySelector('.c-note');
  const fmt = d => new Date(d).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });

  function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

  async function load() {
    try {
      const r = await fetch(`${API}?post_slug=eq.${encodeURIComponent(slug)}&status=eq.approved&select=name,body,reply,created_at&order=created_at.asc`, { headers: H });
      const rows = r.ok ? await r.json() : [];
      list.textContent = '';
      box.querySelector('.c-count').textContent = rows.length ? `${rows.length} comment${rows.length > 1 ? 's' : ''}` : 'No comments yet';
      rows.forEach(c => {
        const item = el('div', 'c-item');
        const head = el('div', 'c-head'); head.append(el('b', '', c.name), el('time', '', fmt(c.created_at)));
        item.append(head, el('p', '', c.body));
        if (c.reply) { const rep = el('div', 'c-reply'); rep.append(el('b', '', 'SA Media Empire'), el('p', '', c.reply)); item.append(rep); }
        list.append(item);
      });
    } catch { /* comments are optional */ }
  }

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const f = new FormData(form);
    if (f.get('website')) return; // bots fill the hidden field
    const name = String(f.get('name') || '').trim(), body = String(f.get('body') || '').trim();
    if (!name || body.length < 2) { note.textContent = 'Please add your name and a comment.'; return; }
    const btn = form.querySelector('button'); btn.disabled = true; note.textContent = 'Sending…';
    try {
      const r = await fetch(API, { method: 'POST', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ post_slug: slug, name: name.slice(0, 60), body: body.slice(0, 2000) }) });
      if (!r.ok) { const j = await r.json().catch(() => ({})); throw new Error(j.message || 'Could not send'); }
      form.reset(); note.textContent = 'Thanks! Your comment will appear here after we read it.'; note.classList.add('ok');
    } catch (err) { note.textContent = err.message; note.classList.remove('ok'); }
    finally { btn.disabled = false; }
  });
  load();
})();

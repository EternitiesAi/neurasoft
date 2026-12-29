// Reader controls stay local to this tab. The text and links work without scripting.
(() => {
  'use strict';
  const base = new URL('.', document.currentScript.src);
  const node = id => document.getElementById(id);
  const panel = document.querySelector('dialog');
  const size = node('size');
  const outline = document.querySelector('aside details');
  if (outline && matchMedia('(min-width:921px)').matches) outline.open = true;
  const find = node('find');
  const words = node('words');
  let search, sources, marks;
  const get = async name => {
    const res = await fetch(new URL(name, base));
    if (!res.ok) throw new Error('Unavailable');
    return res;
  };
  function show(title, searching) {
    node('panel-title').textContent = title;
    node('detail').hidden = searching;
    node('search').hidden = !searching;
    panel.showModal();
    panel.scrollTop = 0;
    if (searching) words.focus();
  }
  node('close').onclick = () => panel.close();
  size.hidden = find.hidden = false;
  size.onclick = () => {
    const on = document.body.classList.toggle('large');
    size.setAttribute('aria-pressed', String(on));
  };
  for (const el of document.querySelectorAll('.prose table')) {
    const wrap = document.createElement('div');
    wrap.className = 'scroll';
    wrap.tabIndex = 0;
    wrap.setAttribute('role', 'region');
    wrap.setAttribute('aria-label','Scrollable table');
    el.before(wrap);
    wrap.append(el);
  }
  document.addEventListener('click', async event => {
    const link = event.target.closest('a.ref, a.mark');
    if (!link || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || event.button !== 0) return;
    event.preventDefault();
    const citation = link.classList.contains('ref');
    const dom = async url => new DOMParser().parseFromString(await (await get(url)).text(), 'text/html');
    try {
      const source = citation ? await (sources ||= dom('sources/')) : await (marks ||= dom('./'));
      const target = source.getElementById(link.hash.slice(1));
      const more = document.createElement('a');
      more.href = link.href;
      more.textContent = citation ? 'Go to bibliography' : 'About this edition';
      const clone = target.cloneNode(true);
      clone.removeAttribute('id');
      node('detail').replaceChildren(clone,more);
      show(citation ? 'Source note' : 'Evidence',false);
    } catch {
      location.assign(link.href);
    }
  });
  find.onclick = () => show('Search the book',true);
  words.oninput = async () => {
    const q = words.value.trim().toLowerCase();
    node('hits').replaceChildren();
    node('status').textContent = q.length < 2 ? 'Enter at least two characters.' : 'Looking…';
    if (q.length < 2) return;
    try {
      const all = await (search ||= get('search.json').then(r => r.json()));
      if (words.value.trim().toLowerCase() !== q) return;
      let total = 0;
      const titles = new Set();
      for (const [url,title,text] of all) {
        let n = text.toLowerCase().indexOf(q);
        if (n < 0 && (titles.has(title) || !title.toLowerCase().includes(q))) continue;
        titles.add(title);
        if (++total > 40) continue;
        const li = document.createElement('li');
        const a = document.createElement('a');
        a.href = url;
        a.textContent = title;
        const p = document.createElement('p');
        p.textContent = (n > 70 ? '…' : '') + text.slice(Math.max(0,n-70),n+120) + '…';
        li.append(a,p);
        node('hits').append(li);
      }
      node('status').textContent = total > 40 ? 'First 40 of ' + total + ' matches' : total + (total === 1 ? ' match' : ' matches');
    } catch {
      search = null;
      node('status').textContent = 'The index could not load. Try again or browse Contents.';
    }
  };
  node('hits').onclick = e => { if (e.target.closest('a')) panel.close(); };
})();

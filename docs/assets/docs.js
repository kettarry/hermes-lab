'use strict';
(() => {
  const $ = s => document.querySelector(s);
  const menu = $('#menu'), toggle = $('.mast button');
  const wide = matchMedia('(min-width:1000px)');
  function expand(open) {
    toggle.hidden = wide.matches;
    menu.hidden = !wide.matches && !open;
    toggle.setAttribute('aria-expanded', String(!menu.hidden));
  }
  expand(false);
  wide.addEventListener('change', () => expand(false));
  toggle.onclick = () => expand(menu.hidden);
  menu.addEventListener('click', e => {
    if (e.target.closest('a') && !wide.matches) expand(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !wide.matches && !menu.hidden) {
      expand(false); toggle.focus();
    }
  });
  const links = [...document.querySelectorAll('.toc a[href^="#"]')].map(a => {
    let id = a.hash.slice(1);
    try { id = decodeURIComponent(id); } catch {}
    return [a, document.getElementById(id)];
  }).filter(([,target]) => target);
  let previous = -1;
  function mark() {
    if (!links.length) return;
    let i = 0;
    links.forEach(([,node], n) => { if (node.getBoundingClientRect().top <= 96) i = n; });
    if (scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 2) i = links.length - 1;
    if (i === previous) return;
    links.forEach(([a]) => a.removeAttribute('aria-current'));
    links[i][0].setAttribute('aria-current','location');
    $('#count').textContent = `${i+1} / ${links.length}`;
    previous = i;
  }
  for (const event of ['scroll','resize','load']) addEventListener(event,mark,{passive:true});
  document.querySelectorAll('article table,article pre').forEach(el => {
    const code = el.matches('pre');
    let region = el;
    if (!code && !el.closest('.table-wrap')) {
      region = document.createElement('div'); region.className = 'table-wrap';
      el.before(region); region.append(el);
    } else if (!code) region = el.closest('.table-wrap');
    region.tabIndex = 0; region.setAttribute('role','region');
    region.setAttribute('aria-label',code ? 'Блок кода' : 'Таблица данных');
    if (!code || !el.querySelector('code')) return;
    const sample = document.createElement('div'), bar = document.createElement('div');
    const status = document.createElement('span'), button = document.createElement('button');
    sample.className = 'sample'; bar.className = 'toolbar'; status.setAttribute('role','status');
    const label = el.querySelector('code').className.match(/language-([\w+-]+)/)?.[1] || 'Код';
    status.textContent = label; button.textContent = 'Копировать';
    el.before(sample); sample.append(bar,el); bar.append(status,button);
    let timer;
    button.onclick = async () => {
      clearTimeout(timer);
      try {
        await navigator.clipboard.writeText(el.textContent);
        status.textContent = 'Скопировано';
      } catch {
        el.focus(); window.getSelection().selectAllChildren(el);
        status.textContent = 'Код выделен. Нажми Ctrl+C или ⌘C';
      }
      timer = setTimeout(() => status.textContent = label,4000);
    };
  });
  document.querySelectorAll('figure img[src$=".svg"]').forEach(img => {
    if (img.closest('a')) return;
    const link = document.createElement('a'); link.href = img.src;
    link.title = 'Открыть схему отдельно'; img.before(link); link.append(img);
  });
  const viewer = document.createElement('dialog');
  viewer.setAttribute('aria-label','Увеличенная схема');
  const close = document.createElement('button'), frame = document.createElement('div');
  close.textContent = 'Закрыть'; close.onclick = () => viewer.close();
  frame.tabIndex = 0; frame.setAttribute('role','region'); frame.setAttribute('aria-label','Прокрутка схемы');
  viewer.append(close,frame); document.body.append(viewer);
  document.querySelectorAll('figure a > img[src$=".svg"]').forEach(img => {
    const link = img.parentElement;
    link.title = 'Увеличить схему';
    link.addEventListener('click', e => {
      if (!viewer.showModal || e.ctrlKey || e.metaKey || e.shiftKey || link.href !== img.src) return;
      e.preventDefault(); frame.replaceChildren(img.cloneNode()); viewer.showModal();
      frame.scrollTo(0,0); frame.focus();
    });
  });
  mark();
})();

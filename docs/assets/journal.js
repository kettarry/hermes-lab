'use strict';
(() => {
  const $ = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const root = document.documentElement;
  const languages = all('.langs a[data-lang]');
  const prefix = 'hermes-lab.journal.';
  const words = root.lang === 'ru' ? {
    count: 'Рецептов', light: 'Светлая', dark: 'Тёмная',
    toLight: 'Включить светлую тему', toDark: 'Включить тёмную тему',
    copy: 'Копировать', pair: 'Копировать с запиской', ok: 'Скопировано',
    manual: 'Скопируй выделенный текст ниже', field: 'Текст для копирования вручную'
  } : {
    count: 'Recipes', light: 'Light', dark: 'Dark',
    toLight: 'Switch to light theme', toDark: 'Switch to dark theme',
    copy: 'Copy', pair: 'Copy with note', ok: 'Copied',
    manual: 'Select and copy the text below', field: 'Text to copy manually'
  };

  function save(key, value) {
    try { localStorage.setItem(prefix + key, value); } catch {}
  }

  const russian = languages.find(link => link.dataset.lang === 'ru');
  if (root.lang === 'en' && russian && $('.search') && !document.referrer &&
      !location.search && !location.hash && /\/(index\.html)?$/.test(location.pathname)) {
    try {
      const navigation = window.performance?.getEntriesByType('navigation')[0];
      if ((!navigation || navigation.type === 'navigate') && localStorage.getItem(prefix + 'lang') === 'ru') {
        location.replace(russian.href);
        return;
      }
    } catch { /* Keep the English page if preferences are unavailable. */ }
  }
  for (const link of languages) {
    link.addEventListener('click', () => save('lang', link.dataset.lang));
  }

  const theme = $('button#theme');
  if (theme) {
    function paint() {
      const dark = root.dataset.theme === 'dark';
      theme.title = dark ? words.toLight : words.toDark;
      theme.setAttribute('aria-label', theme.title);
      theme.querySelector('span').textContent = dark ? words.light : words.dark;
    }
    theme.addEventListener('click', () => {
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      paint();
      save('theme', root.dataset.theme);
    });
    window.addEventListener('pageshow', event => {
      if (!event.persisted) return;
      try {
        const saved = localStorage.getItem(prefix + 'theme');
        if (saved === 'light' || saved === 'dark') root.dataset.theme = saved;
      } catch { /* Keep the cached theme when storage is unavailable. */ }
      paint();
    });
    paint();
    theme.hidden = false;
  }

  // Keep the original relative paths, including any recipe-specific fragments.
  const directory = new URL('.', location.href).href;
  const links = [];
  for (const link of all('a[href]')) {
    const href = link.getAttribute('href');
    if (!href || href.startsWith('#')) continue;
    const url = new URL(href, location.href);
    if (!url.href.startsWith(directory) || url.searchParams.has('q')) continue;
    const page = url.href.slice(directory.length).split(/[?#]/)[0];
    if (page && !/^[^/]+\.html$/.test(page)) continue;
    links.push({ link, path: href.split(/[?#]/)[0], url, language: languages.includes(link) });
  }

  function setQuery(params, value) {
    if (value) params.set('q', value);
    else params.delete('q');
  }

  function updateLinks(value) {
    for (const { link, path, url, language } of links) {
      const params = new URLSearchParams(language ? location.search : url.search);
      setQuery(params, value);
      const hash = language ? location.hash : url.hash;
      const showCatalog = language && input && value.trim();
      link.href = path + (params.size ? '?' + params : '') + (showCatalog ? '#catalog' : hash);
    }
  }

  const input = $('.search input#query[type="search"]');
  const entries = all('a.entry');
  const groups = all('.group');
  const normalize = text => text.toLowerCase().replaceAll('ё', 'е').replace(/[^а-яa-z0-9._-]+/g, ' ').trim();
  const index = entries.map(link => {
    const number = link.querySelector('.idx').textContent.trim();
    const name = link.querySelector('.name');
    const text = normalize(number + ' ' + link.dataset.find);
    return { link, number, name, title: name.textContent, text };
  });

  function filter() {
    const raw = input.value.trim().toLowerCase();
    const query = normalize(raw);
    const terms = query.split(' ').filter(Boolean);
    const exact = /^0*[1-9]\d*$/.test(raw) && index.find(item => Number(item.number) === Number(raw));
    let hits = 0;
    for (const { link, name, title, text } of index) {
      link.hidden = exact ? link !== exact.link : !terms.every(term => text.includes(term));
      if (!link.hidden) hits++;
      const start = title.toLowerCase().indexOf(raw);
      if (query && start >= 0) {
        const mark = document.createElement('mark');
        const end = start + raw.length;
        mark.textContent = title.slice(start, end);
        name.replaceChildren(title.slice(0, start), mark, title.slice(end));
      } else {
        name.textContent = title;
      }
    }
    for (const group of groups) group.hidden = !group.querySelector('a.entry:not([hidden])');
    $('.noitems').hidden = hits > 0;
    $('.clear').hidden = !input.value;
    $('#matches').textContent = String(hits);
    $('#matches').setAttribute('aria-label', words.count + ': ' + hits);
  }

  // Some file: documents cannot replace their history entry.
  let pending;
  function search() {
    filter();
    const url = new URL(location.href);
    setQuery(url.searchParams, input.value);
    try {
      history.replaceState(history.state, '', url.href);
      pending = undefined;
    } catch {
      pending = input.value;
    }
    updateLinks(input.value);
  }

  function restore() {
    const value = pending ?? new URLSearchParams(location.search).get('q') ?? '';
    if (input) {
      input.value = value;
      filter();
    }
    updateLinks(value);
  }

  if (input) {
    function clear() {
      input.value = '';
      search();
      input.focus();
    }
    $('.clear').addEventListener('click', clear);
    $('.restore').addEventListener('click', clear);
    input.addEventListener('input', search);
    input.addEventListener('keydown', event => {
      if (event.isComposing || !['Escape', 'Enter'].includes(event.key)) return;
      event.preventDefault();
      if (event.key === 'Escape') clear();
      else entries.find(link => !link.hidden)?.click();
    });
    $('.search').hidden = false;
  }
  restore();
  window.addEventListener('pageshow', restore);
  window.addEventListener('popstate', restore);
  window.addEventListener('hashchange', restore);

  function snippet(block) {
    return [...block.childNodes]
      .filter(node => !['B', 'BUTTON', 'TEXTAREA'].includes(node.nodeName))
      .map(node => node.textContent).join('').trim();
  }

  function addCopy(block, text, label) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy';
    button.textContent = label;
    button.setAttribute('aria-live', 'polite');
    let timer;
    button.addEventListener('click', async () => {
      clearTimeout(timer);
      block.querySelector('.manual')?.remove();
      button.disabled = true;
      try {
        await navigator.clipboard.writeText(text);
        button.textContent = words.ok;
        timer = setTimeout(() => { button.textContent = label; }, 2200);
      } catch {
        const area = document.createElement('textarea');
        area.className = 'manual';
        area.readOnly = true;
        area.value = text;
        area.setAttribute('aria-label', words.field);
        button.textContent = words.manual;
        block.append(area);
        area.focus();
        area.select();
      } finally {
        button.disabled = false;
      }
    });
    block.append(button);
  }

  for (const code of all('pre > code:not(.language-output)')) {
    addCopy(code.parentElement, code.textContent, words.copy);
  }
  const note = $('#note.say');
  for (const block of all('.say')) {
    const pair = block.dataset.with === 'note' && block !== note;
    if (pair && !note) continue;
    const text = (pair ? snippet(note) + '\n\n' : '') + snippet(block);
    addCopy(block, text, pair ? words.pair : words.copy);
  }
})();

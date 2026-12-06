/* Local search: no request or external service receives the reader's query. */
(() => {
  'use strict';
  const filter = document.querySelector('[data-archive-filter]');
  if (!filter) return;
  const input = filter.querySelector('input');
  const status = filter.querySelector('[data-search-results]');
  const items = [...document.querySelectorAll('#archive-list [data-search]')];
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase(document.documentElement.lang).trim();
  const searchable = items.map(item => normalize(item.dataset.search));
  function search() {
    const words = normalize(input.value).split(/\s+/).filter(Boolean);
    let count = 0;
    items.forEach((item, index) => {
      item.hidden = !words.every(word => searchable[index].includes(word));
      if (!item.hidden) count += 1;
    });
    status.textContent = `${status.dataset.resultLabel}: ${count}`;
  }
  input.addEventListener('input', search);
  filter.querySelector('[data-clear-search]').addEventListener('click', () => {
    input.value = '';
    search();
    input.focus();
  });
  filter.hidden = false;
})();

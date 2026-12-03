document.addEventListener('DOMContentLoaded', () => {
  const search = document.querySelector('#live-search');
  const rows = Array.from(document.querySelectorAll('[data-session-row]'));
  const count = document.querySelector('#live-count');
  const empty = document.querySelector('#js-empty-results');
  if (search && count && empty) {
    const update = () => {
      const term = search.value.trim().toLocaleLowerCase();
      let visible = 0;
      rows.forEach(row => {
        const matches = (row.dataset.search || '').includes(term);
        row.hidden = !matches;
        if (matches) visible += 1;
      });
      count.textContent = `${visible} session${visible === 1 ? '' : 's'} shown`;
      empty.hidden = visible !== 0 || rows.length === 0;
    };
    search.addEventListener('input', update);
    update();
  }
  document.querySelectorAll('form[action$="/manager/cancel/"]').forEach(form => {
    form.addEventListener('submit', event => {
      if (!window.confirm('Cancel this booking?')) event.preventDefault();
    });
  });
});

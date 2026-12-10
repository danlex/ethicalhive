(function () {
  'use strict';
  var section = document.getElementById('supporting-concepts');
  if (!section) return;
  var rows = Array.from(section.querySelectorAll('.context-record'));
  var search = section.querySelector('#context-search');
  var role = section.querySelector('#context-role');
  var count = section.querySelector('#context-count');
  var expand = section.querySelector('#context-expand');
  var groups = new Map(); var current;
  section.querySelectorAll('.context-grid > *').forEach(function (node) {
    if (node.classList.contains('context-group')) { current = node; groups.set(current, []); }
    else if (node.classList.contains('context-record') && current) groups.get(current).push(node);
  });
  var index = new Map(rows.map(function (row) { return [row, (row.dataset.key + ' ' + row.textContent).toLowerCase()]; }));
  function apply() {
    var query = search.value.trim().toLowerCase(); var shown = 0;
    rows.forEach(function (row) {
      row.hidden = !(role.value === 'all' || role.value === row.dataset.role) || (query && index.get(row).indexOf(query) === -1);
      if (!row.hidden) shown++;
    });
    groups.forEach(function (members, heading) { heading.hidden = !members.some(function (row) { return !row.hidden; }); });
    count.textContent = 'Showing ' + shown + ' of ' + rows.length + ' related records';
    expand.textContent = 'Expand all';
  }
  search.addEventListener('input', apply); role.addEventListener('change', apply);
  expand.addEventListener('click', function () {
    var visible = rows.filter(function (row) { return !row.hidden; });
    var open = visible.some(function (row) { return !row.open; });
    visible.forEach(function (row) { row.open = open; });
    expand.textContent = open ? 'Collapse all' : 'Expand all';
  });
  function openHash() {
    var id; try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    var row = document.getElementById(id);
    if (!row || !row.classList.contains('context-record')) return;
    search.value = ''; role.value = 'all'; apply(); row.open = true;
    row.scrollIntoView({block: 'center', behavior: 'instant'});
  }
  apply(); openHash(); window.addEventListener('hashchange', openHash);
}());

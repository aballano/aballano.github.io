const input = document.querySelector('#search-input');
const results = document.querySelector('#results-container');

function filterNotes() {
  const query = input.value.trim().toLowerCase();
  let matches = 0;
  for (const row of results.children) {
    row.hidden = !query || !row.dataset.search.includes(query);
    if (!row.hidden) matches++;
  }
  results.hidden = !matches;
  document.querySelector('#no-results').hidden = !query || matches > 0;
}

input.addEventListener('input', filterNotes);
window.addEventListener('pageshow', filterNotes);
filterNotes();

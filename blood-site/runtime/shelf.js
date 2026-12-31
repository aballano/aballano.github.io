const chips = document.querySelectorAll('.chip');
const cards = document.querySelectorAll('#grid .card');

for (const chip of chips) {
  chip.addEventListener('click', () => {
    const filter = chip.dataset.filter;
    for (const other of chips) other.setAttribute('aria-pressed', other === chip);
    let shown = 0;
    for (const card of cards) {
      card.hidden = filter !== 'all' && card.dataset.cat !== filter;
      if (!card.hidden) shown++;
    }
    document.getElementById('shelfCount').textContent = shown + ' / ' + cards.length + ' items';
    document.getElementById('empty').style.display = shown ? 'none' : 'block';
  });
}

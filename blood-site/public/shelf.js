  (function () {
    var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
    var cards = Array.prototype.slice.call(document.querySelectorAll('#grid .card'));
    var count = document.getElementById('shelfCount');
    var empty = document.getElementById('empty');
    if (!chips.length) return;

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var f = chip.getAttribute('data-filter');
        chips.forEach(function (c) {
          c.setAttribute('aria-pressed', c === chip ? 'true' : 'false');
        });
        var shown = 0;
        cards.forEach(function (card) {
          var on = f === 'all' || card.getAttribute('data-cat') === f;
          card.hidden = !on;
          if (on) shown++;
        });
        if (count) count.textContent = shown + ' / ' + cards.length + ' items';
        if (empty) empty.style.display = shown ? 'none' : 'block';
      });
    });
  })();

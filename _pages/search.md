---
layout: page
title: Search
kicker: notes // instant filter
permalink: /search/
---

<div class="search-box">
  <input type="search" id="search-input" class="search-input" placeholder="type to filter notes by title or category..." autocomplete="off">
</div>
<ul id="results-container" class="search-results"></ul>

<script src="{{ site.baseurl }}/assets/simple-jekyll-search.min.js" type="text/javascript"></script>
<script>
  SimpleJekyllSearch({
    searchInput: document.getElementById('search-input'),
    resultsContainer: document.getElementById('results-container'),
    searchResultTemplate: '<li><a href="{url}"><span>{title}</span><span class="sr-date">{date}</span></a></li>',
    noResultsText: '<li style="padding: 12px 14px; font-family: var(--mono); font-size: 12px; color: var(--faint);">no matching notes</li>',
    json: '{{ site.baseurl }}/search.json'
  });
  var searchInput = document.getElementById('search-input');
  var resultsContainer = document.getElementById('results-container');
  if (searchInput && resultsContainer) {
    searchInput.addEventListener('search', function () {
      if (!searchInput.value) resultsContainer.innerHTML = '';
    });
  }
</script>

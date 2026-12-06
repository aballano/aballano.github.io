---
layout: page
permalink: /archive/
title: Notes Archive
kicker: notes // chronological index
---

Browse by [categories]({{ site.baseurl }}/categories/) or [search]({{ site.baseurl }}/search/).

{% assign posts_by_year = site.posts | group_by_exp: "post", "post.date | date: '%Y'" %}
{% for year in posts_by_year %}
<div class="archive-year">
  <h2 class="archive-year-head">{{ year.name }} // {{ year.items.size }}</h2>
  <div class="track">
    <ul class="notes">
      {% for post in year.items %}
      <li>
        <a href="{{ site.baseurl }}{{ post.url }}">
          <span class="y">{{ post.date | date: "%m-%d" }}</span>
          <span>
            <span class="t">{{ post.title }}</span>
            {% if post.categories and post.categories.size > 0 %}
              <span class="k">{{ post.categories | join: " · " | downcase }}</span>
            {% endif %}
          </span>
        </a>
      </li>
      {% endfor %}
    </ul>
  </div>
</div>
{% endfor %}

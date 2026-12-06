---
layout: page
permalink: /categories/
title: Categories
kicker: notes // by topic
---

<div class="tags" style="margin-bottom: 20px;">
{% for category in site.categories %}
  {% assign category_name = category | first %}
  <a class="tag tag-link" href="#{{ category_name | slugify }}">{{ category_name | downcase }} ({{ category[1].size }})</a>
{% endfor %}
</div>

{% for category in site.categories %}
  {% assign category_name = category | first %}
  <div class="cat-group" id="{{ category_name | slugify }}">
    <div class="track">
      <div class="track-head">
        <span class="name">{{ category_name | downcase }}</span>
        <span>{{ category[1].size }} {% if category[1].size == 1 %}entry{% else %}entries{% endif %}</span>
      </div>
      <ul class="notes">
        {% for post in category[1] %}
        <li>
          <a href="{{ site.baseurl }}{{ post.url }}">
            <span class="y">{{ post.date | date: "%Y" }}</span>
            <span>
              <span class="t">{{ post.title }}</span>
            </span>
          </a>
        </li>
        {% endfor %}
      </ul>
    </div>
  </div>
{% endfor %}

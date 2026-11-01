---
layout: archive
title: "Curriculum Vitae"
permalink: /cv/
author_profile: true
redirect_from:
  - /resume
---

{% include base_path %}

<div class="cv" markdown="1">

## Education

* **PhD in Environmental Economics**, Paris School of Economics / Université Paris 1 Panthéon-Sorbonne *(Sep 2024 – present)*
  * Supervisors: Lucas Chancel, Katheline Schubert & Mouez Fodha
  * Fundación Ramón Areces doctoral fellowship (fully funded)
  * Research: Distributional effects of EU ETS2 · Heterogeneous effects of climate shocks on electricity consumption

* **M2 Analysis and Policy in Economics**, Paris School of Economics *(Sep 2023 – Sep 2024)*
  * Thesis: Energy Poverty in France. Tutor: Lucas Chancel (Harvard–PSE)
  * Fundación Ramón Areces postgraduate fellowship (fully funded)

* **Master in Economics**, Universidad Carlos III de Madrid *(Sep 2021 – Sep 2022)*&nbsp;· Top&nbsp;2&nbsp;· 8.74/10
  * Thesis: Effect of green taxation on environmental technological innovation in the EU

* **Bachelor in Business Administration**, Universidad de Córdoba *(Sep 2017 – Jul 2021)*&nbsp;· Top&nbsp;0.01%&nbsp;· 9.41/10
  * Erasmus, University of Wrocław (2019/20) · 9.95/10
  * National Excellence Award: Best Economics & Business graduate in Spain (SEDEA)

---

## Research & Professional Experience

* **Lecturer**, Sciences Po Paris *(Sep 2025 – present)*
  * Mathematics; Economics I; Microeconomics: Information, Design, and Institutions

* **PhD Fellow**, Ministère de la Transition Écologique, France *(Sep 2024 – present)*
  * Affiliated researcher at the General Commission for Sustainable Development (CGDD)

* **Junior Economist**, Banco de España *(Sep 2024 – Sep 2025)*
  * Simulations of international policy; VARx modelling for inflation forecasting; monetary policy advisory

* **Research Assistant**, Ministère de la Transition Écologique *(Jan 2024 – Aug 2024)*
  * Macrosimulations of climate and energy transition policies
  * CGE modelling with GTAP (99% of world economy, 65 sectors)

* **Teaching Assistant**, Université Paris 1 Panthéon-Sorbonne *(Spring 2024)*
  * Microeconomics II: advanced game theory, general equilibrium and imperfect competition

* **Predoctoral Fellow**, Universidad de Alcalá *(Sep 2022 – Sep 2023)*
  * Research on minimum wage, monopsony markets, poverty and inequality (with Olga Cantó, Mariña Fernández-Salgado & Sébastien Fontenay)
  * Teaching Assistant: Microeconomics I

* **External Associate**, Consejo Económico y Social de España (CES) *(Jan 2023 – Jun 2023)*
  * Labour market and employment policies for the CES annual report

* **Research Assistant**, Universidad de Córdoba *(Sep 2018 – Sep 2019)*
  * Macroeconomic determinants of tourism growth; regional and rural EU policy effects

---

## Research Interests

Climate policy & inequality · EU Emissions Trading System (ETS2) · Energy poverty · Urban climate vulnerability · CGE modelling · Distributional impact analysis · Labour economics · Minimum wage

---

## Technical Skills

* **Programming & Data**: R (primary), Shiny, Stata, Matlab & Dynare, GAMS, EuroMod, Python, LaTeX
* **Modelling**: Computable General Equilibrium (CGE/GTAP), VARx, Microsimulation
* **Languages**: Spanish (native), French (full professional), English (professional)

---

## Awards & Fellowships

* **PhD Fellowship**, Fundación Ramón Areces *(2024–2028)*
* **Postgraduate Fellowship Abroad**, Fundación Ramón Areces *(2023)*
* **Academic Excellence AM01-2021/22**, Universidad Carlos III de Madrid
* **National Excellence Award in Business & Economics**, SEDEA *(cohort 2017–2021)*
* **Extraordinary Degree Award**, Universidad de Córdoba *(2021)*
* **Best Bachelor's Thesis**, Facultad de Ciencias Económicas y Empresariales *(2021)*
* **UCO Global Summer Scholarship**, Paris School of Economics *(2021)*
* **Outstanding Bachelor Performance**, Government of Spain *(2021)*
* **Best Academic CV, Santander Erasmus Aid**, Santander Bank *(2019)*

---

## Civic Engagement

* **President & Founder**, Estrellas del Sur, NGO *(Jul 2020 – present)*
  * Erasmus+ KA1 & KA2 project management; international non-formal education for young people
* **Oratory & Debate**: OxIMUN, Andalusian Parliament & Spanish Congress simulations; multiple national debate awards

---

## Publications

<div class="cv-pubs">
{%- for category in site.publication_category -%}
  {%- assign cat_posts = site.publications | where: "category", category[0] -%}
  {%- if cat_posts.size > 0 %}
  <h3 class="eyebrow">{{ category[1].title }}</h3>
  <ul class="cv-list">
    {%- for post in site.publications reversed -%}
      {%- if post.category != category[0] -%}{%- continue -%}{%- endif -%}
      {% include archive-single-cv.html level=4 %}
    {%- endfor %}
  </ul>
  {%- endif -%}
{%- endfor %}
</div>

{% comment %}
## Talks & Presentations

  <ul>{% for post in site.talks reversed %}
    {% include archive-single-talk-cv.html  %}
  {% endfor %}</ul>
{% endcomment %}

---

## Teaching

{% comment %} one row per course and institution; a course taught in several years shows a year range {% endcomment %}
{% assign cv_courses = site.teaching | sort: "date" | reverse | group_by_exp: "c", "c.title | append: '|' | append: c.venue" %}
<div class="cv-teaching">
  <ul class="cv-list">
    {%- for g in cv_courses -%}
      {%- assign post = g.items.first -%}
      {%- assign y_last = g.items.first.date | date: "%Y" -%}
      {%- assign y_first = g.items.last.date | date: "%Y" -%}
      {%- if g.items.last.since -%}{%- assign y_first = g.items.last.since | append: "" -%}{%- endif -%}
      {%- if y_first != y_last -%}
        {%- assign cv_years = y_first | append: "–" | append: y_last -%}
      {%- else -%}
        {%- assign cv_years = y_last -%}
      {%- endif %}
      {% include archive-single-cv.html years=cv_years %}
    {%- endfor %}
  </ul>
</div>

</div>

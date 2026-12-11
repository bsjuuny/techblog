---
title: "카테고리별 글"
description: "시리즈, 프로젝트, 기술 글, 자동 생성 글을 묶어서 모아 봅니다."
permalink: /categories/
author_profile: false
sidebar_main: false
classes: wide portfolio-page
---

{% comment %}
글의 categories 값은 주소(/:categories/:title/)에 쓰이므로 바꾸지 않고, 이 화면에서만 묶어 보여 준다.
새 카테고리가 생겨 아래 조건에 안 걸리면 "기술 글"로 들어간다.
{% endcomment %}
{% assign series = "" %}{% assign project = "" %}{% assign tech = "" %}{% assign til = "" %}{% assign news = "" %}{% assign devlog = "" %}{% assign radar = "" %}{% assign culture = "" %}
{% assign series_n = 0 %}{% assign project_n = 0 %}{% assign tech_n = 0 %}{% assign til_n = 0 %}{% assign news_n = 0 %}{% assign devlog_n = 0 %}{% assign radar_n = 0 %}{% assign culture_n = 0 %}
{% for post in site.posts %}
{% capture item %}<li><span class="project-meta">{{ post.date | date: "%Y.%m.%d" }}</span> <a href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></li>{% endcapture %}
{% if post.categories contains "NULVERIQ" %}{% assign series = item | append: series %}{% assign series_n = series_n | plus: 1 %}
{% elsif post.categories contains "culture-hub" %}{% assign culture = culture | append: item %}{% assign culture_n = culture_n | plus: 1 %}
{% elsif post.categories contains "github-radar" %}{% assign radar = radar | append: item %}{% assign radar_n = radar_n | plus: 1 %}
{% elsif post.categories contains "devlog" %}{% assign til = til | append: item %}{% assign til_n = til_n | plus: 1 %}
{% elsif post.categories contains "news" %}{% assign news = news | append: item %}{% assign news_n = news_n | plus: 1 %}
{% elsif post.categories contains "project" %}{% assign project = project | append: item %}{% assign project_n = project_n | plus: 1 %}
{% elsif post.categories contains "engineering" and post.categories.first == "engineering" %}{% assign devlog = devlog | append: item %}{% assign devlog_n = devlog_n | plus: 1 %}
{% else %}{% assign tech = tech | append: item %}{% assign tech_n = tech_n | plus: 1 %}
{% endif %}
{% endfor %}

<nav class="inline-links" aria-label="카테고리 바로가기">
<a class="text-link" href="#nulveriq">NULVERIQ 시리즈 ({{ series_n }})</a>
<a class="text-link" href="#project">프로젝트 ({{ project_n }})</a>
<a class="text-link" href="#tech">기술 글 ({{ tech_n }})</a>
<a class="text-link" href="#devlog">TIL ({{ til_n }})</a>
<a class="text-link" href="#news">기술 뉴스 ({{ news_n }})</a>
<a class="text-link" href="#engineering">개발기 ({{ devlog_n }})</a>
<a class="text-link" href="#github-radar">GitHub Radar ({{ radar_n }})</a>
<a class="text-link" href="#culture-hub">Culture Hub ({{ culture_n }})</a>
</nav>

<span id="security"></span><span id="architecture"></span>

<h2 id="nulveriq">NULVERIQ 시리즈</h2>
<p>개인정보가 유출되어도 권한은 지킬 수 있는지 시험한 연재. 1편부터 순서대로입니다.</p>
<ol>{{ series }}</ol>

<h2 id="project">프로젝트</h2>
<p>직접 만든 서비스의 구조와 회고.</p>
<span id="automation"></span><span id="retrospective"></span>
<ul>{{ project }}</ul>

<h2 id="tech">기술 글</h2>
<p>프론트엔드, AI 코딩 도구, 기술 동향.</p>
<span id="frontend"></span><span id="ai-coding"></span><span id="tools"></span><span id="technology"></span><span id="trend"></span><span id="ui-engineering"></span><span id="development-workflow"></span><span id="ai-infrastructure"></span>
<ul>{{ tech }}</ul>

<h2 id="automated">자동 생성 글</h2>
<p>정해진 일정에 AI가 작성하고 검증을 통과해야 게시되는 글. 제목을 누르면 펼쳐집니다.</p>
<span id="generated"></span>

<details id="devlog"><summary><strong>TIL</strong> ({{ til_n }})</summary><ul>{{ til }}</ul></details>
<details id="news"><summary><strong>기술 뉴스</strong> ({{ news_n }})</summary><ul>{{ news }}</ul></details>
<details id="engineering"><summary><strong>개발기</strong> ({{ devlog_n }})</summary><ul>{{ devlog }}</ul></details>
<details id="github-radar"><summary><strong>GitHub Radar</strong> ({{ radar_n }})</summary><ul>{{ radar }}</ul></details>
<details id="culture-hub"><summary><strong>Culture Hub</strong> ({{ culture_n }})</summary><ul>{{ culture }}</ul></details>

<script>
// 접힌 묶음으로 바로 들어온 주소(#news 등)는 펼쳐 준다.
(function () {
function open() {
var target = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
if (target && target.tagName === 'DETAILS') target.open = true;
}
window.addEventListener('hashchange', open);
open();
})();
</script>

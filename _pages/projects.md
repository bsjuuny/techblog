---
permalink: /projects/
title: "Projects"
description: "AI 에이전트 협업, 독립 제품 개발, 공공데이터, 보안 연구 및 React·AEM 기반 주요 실무 프로젝트"
search: true
last_modified_at: 2026-12-26T00:00:00+09:00
toc: false
author_profile: false
classes: wide portfolio-page
---

독립적으로 개발한 제품과 엔터프라이즈 실무 프로젝트를 구분해 정리했습니다. 대표 프로젝트는 개발 단계와 검증 범위에 맞춰 소개하며, 상용 서비스나 외부 보안 감사를 받은 제품으로 과장하지 않습니다.

<nav class="inline-links brand-page-nav" aria-label="프로젝트 페이지 섹션">
  <a href="#featured-projects">대표 포트폴리오</a>
  <a href="#more-projects">추가 프로젝트</a>
  <a href="#live-projects">공개 서비스</a>
  <a href="#open-source-tools">오픈소스 도구</a>
  <a href="#selected-client-work">고객사 프로젝트</a>
</nav>

## Selected Case Studies
{: #featured-projects}

AI 엔지니어링, 개인정보 보호 연구, 데이터 파이프라인과 제품 설계 역량을 보여 주는 다섯 사례입니다. 상세 페이지에는 문제 정의, 구성도, 기술적 판단과 공개 저장소 근거, 확인하지 못한 사항을 함께 기록했습니다.

<div class="project-grid">
{% for project in site.data.featured_projects %}
  {% if project.case_study_url %}
  {% include featured-project-card.html project=project %}
  {% endif %}
{% endfor %}
</div>

## More Projects
{: #more-projects}

<div class="project-grid">
{% for project in site.data.featured_projects %}
  {% unless project.case_study_url %}
  {% include featured-project-card.html project=project %}
  {% endunless %}
{% endfor %}
</div>

공개 서비스 표기는 공개 URL이 있는 프로젝트를 뜻하며 현재 정상 동작까지 보증하지 않습니다.

<hr class="section-divider">

## Live Projects

기존에 공개한 웹 서비스와 봇 모음입니다. 2026년 8월 16일, 9월 19일, 10월 30일 당시 URL 응답과 화면을 확인한 기록이 있으며, 이번 개편에서는 현재 운영 상태를 재확인하지 않았습니다. 2026년 12월 26일에 추가한 FX Signal, Market Checker, 아이랑 서울 공공예약, 숲길 농장, 화투, TRACE 탐험은 배포 여부만 확인했습니다.

<div class="project-grid live-project-grid">
{% for project in site.data.live_projects %}
  <article class="project-card live-project-card">
    {% if project.image %}
    <img class="project-card__thumb" src="{{ project.image | relative_url }}" alt="{{ project.name }} 미리보기" loading="lazy">
    {% endif %}
    <p class="project-meta">{{ project.category }} · 공개 링크</p>
    <h3>{{ project.name }}</h3>
    <p>{{ project.summary }}</p>
    <ul class="tag-list" aria-label="{{ project.name }} 기술 스택">
    {% for tech in project.stack %}
      <li>{{ tech }}</li>
    {% endfor %}
    </ul>
    <p class="project-card__links">
      <a class="text-link" href="{{ project.url }}" target="_blank" rel="noopener noreferrer">서비스 보기 <span aria-hidden="true">↗</span></a>
      {% if project.case_study_url %}
      <a class="text-link" href="{{ project.case_study_url | relative_url }}">제작기 보기</a>
      {% endif %}
      {% if project.samples_url %}
      <a class="text-link" href="{{ project.samples_url | relative_url }}" target="_blank" rel="noopener noreferrer">생성물 보기 <span aria-hidden="true">↗</span></a>
      {% endif %}
      {% if project.archive_url %}
      <a class="text-link" href="{{ project.archive_url | relative_url }}">이전 게시물 보기</a>
      {% endif %}
    </p>
  </article>
{% endfor %}
</div>

<hr class="section-divider">

## Open Source Tools

GitHub에 공개한 추가 CLI 및 개발 도구입니다. 대표 AI Dispatcher와 아래 Portable AI Dispatcher는 서로 다른 저장소입니다.

<div class="project-grid">
{% for project in site.data.open_source %}
  <article class="project-card">
    <p class="project-meta">OPEN SOURCE</p>
    <h3>{{ project.name }}</h3>
    <p>{{ project.summary }}</p>
    <ul class="tag-list" aria-label="{{ project.name }} 기술 스택">
    {% for tech in project.stack %}
      <li>{{ tech }}</li>
    {% endfor %}
    </ul>
    <p class="project-card__links">
      <a class="text-link" href="{{ project.url }}" target="_blank" rel="noopener noreferrer">GitHub 보기 <span aria-hidden="true">↗</span></a>
    </p>
  </article>
{% endfor %}
</div>

<hr class="section-divider">

## Selected Client Work

고객사 프로젝트의 내부 정보나 확인되지 않은 성과 수치·리딩 범위는 포함하지 않았습니다.

{% for project in site.data.projects %}
### {{ project.name }}

<dl class="project-facts">
  <div><dt>Period</dt><dd>{{ project.period }}</dd></div>
  <div><dt>Client</dt><dd>{{ project.client }}</dd></div>
  <div><dt>Company</dt><dd>{{ project.company }}</dd></div>
  <div><dt>Industry</dt><dd>{{ project.industry }}</dd></div>
  <div><dt>Role</dt><dd>{{ project.role }}</dd></div>
  <div><dt>Tech Stack</dt><dd>{{ project.stack | join: ", " }}</dd></div>
</dl>

#### Overview

{{ project.summary }}

#### Key Work

{% for item in project.work %}
- {{ item }}
{% endfor %}

{% unless forloop.last %}<hr class="section-divider">{% endunless %}
{% endfor %}

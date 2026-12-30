---
name: short-editing-basics
description: >-
  Entry point for every video job - routes to studio-setup…
---

# Editing
## Назначение

Entry point for every video job - routes to the local video skills (short-editing, youtube-editing, broll-library, video-clips-cut, short-translate, vo-over) and continues the project already in progress. Use when the user says /editing, edit, montage, take, short, reel, video, script, audit, publish, or is not sure which video skill to use.

<!-- scope:begin -->
## Когда применять

- Нужно понять, какой видео-скилл применить, и передать ему аргументы — это входная точка монтажа.

## Когда НЕ применять

- Нужен сам монтаж → бери скилл, который выбрал этот роутер (`short-editing`, `reel-recut`, `pre-shoot-edit`).
<!-- scope:end -->
## Источник и проверка

- Источник: https://github.com/Melvynx/video-agent-skills (`editing`)
- Лицензия: MIT
- Звёзды на момент импорта: 266
- Статус: [проверено] содержимое прочитано вручную; скрипты из репозитория не запускались.

Route the request to the one skill that owns it, then do the work with that skill. Never edit with your own method: every rule lives in the target skill.

1. Continue before you start. If this conversation already works on a video (a `video-agent/edits/<slug>/` folder, a take just edited, a week of scripts just written), the request is the next step of that project with the skill already in use: apply the change, rerun the step, keep its files, never start it over.
2. Otherwise read the request and pick the skill:
   - No `video-agent/` folder yet, first time, tools, voice, permissions: set the engine up manually (Node, ffmpeg, yt-dlp) before editing.
   - Scripts, ideas for the week, hooks, rewrite, humanize a text, "sounds like AI", what goes viral in their niche: use `hook-writer` and `ig-reel-ru` (local).
   - Instagram reels that blew up for competitors ("outliers", "videos to remake"): use `instagram-audit`-style manual analysis plus `ig-reel-ru`.
   - A full YouTube video from a screen recording + a camera recording (two files: tutorial, demo, "montage YouTube", a Tella video), or a change to one already edited (a cut, a view, a visual: "put a logo at 2:10", "a board here"): `youtube-editing`. One file only for a YouTube video: `short-editing ... 16:9`.
   - A take or a local file, "my last take", a video URL to edit, an existing slug, short, reel: `short-editing`. "In the style of <name>" = `short-editing ... style <name>`.
   - Their B-roll ("add these clips", "my B-roll", "put my B-roll on this short", find a shot, drop a clip): `broll` (`setup`, `add`, `use`, `search`, `reject`).
   - Their own look (brand color, paper, font, captions, sound, CTA, logo, end card): use `brand-style` (local) plus `style.md` notes in the project folder.
   - Copy another creator's editing style ("edit like @x"): use `reel-style-clone` (local).
   - One long video (a podcast, a live, a long YouTube video) into several shorts: `clips`.
   - A version of a take in another language: `short-translate`.
   - Thumbnails, covers, stills: use `image_generate` (local tool).
   - A photo into a paper-collage animation: use `vo-over` (local).
   - Still ambiguous: ask one question only.
3. Load the target: invoke it with the Skill tool, else read `<skills folder>/<skill>/SKILL.md` (the skills installed next to this one) and follow it exactly as if the user had typed `/<skill> <args>`. Pass their words through as that skill's arguments.

Say in one line which skill you picked, then hand over to it. Its own end state is yours.

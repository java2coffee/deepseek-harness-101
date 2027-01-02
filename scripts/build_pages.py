#!/usr/bin/env python3
"""Build the GitHub Pages site under docs/ from the tutorial Markdown sources."""

from __future__ import annotations

import json
import posixpath
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

from doccheck_common import MODULE_COUNTS, PROJECT_ROOT, mask_code, parse_roadmap, read_text

SITE_URL = "https://java2coffee.github.io/deepseek-harness-101"
GITHUB_URL = "https://github.com/java2coffee/deepseek-harness-101"
GITHUB_BLOB = f"{GITHUB_URL}/blob/main/"
GITHUB_TREE = f"{GITHUB_URL}/tree/main/"

LINK_RE = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\n]+)\)")
MODULE_HEADING_RE = re.compile(r"^### (模块[一二三四五六]：.+)（\d+ 篇）$", re.MULTILINE)

CONFIG_YML = """title: DeepSeek Harness 101
description: 面向中文开发者的 DeepSeek Harness 零基础保姆级教程，包含六个模块、31 篇中文图文教程。
url: https://java2coffee.github.io
baseurl: /deepseek-harness-101
lang: zh-CN
markdown: kramdown
kramdown:
  input: GFM
  hard_wrap: false
"""

DEFAULT_LAYOUT = """<!doctype html>
<html lang="{{ site.lang | default: 'zh-CN' }}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% if page.title %}{{ page.title | escape }} | {% endif %}{{ site.title | escape }}</title>
  <meta name="description" content="{{ page.description | default: site.description | escape }}">
  <meta name="theme-color" content="#2563eb">
  <link rel="canonical" href="{{ page.url | absolute_url }}">
  <meta property="og:title" content="{{ page.title | default: site.title | escape }}">
  <meta property="og:description" content="{{ page.description | default: site.description | escape }}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{{ page.url | absolute_url }}">
  <meta property="og:site_name" content="{{ site.title | escape }}">
  <link rel="stylesheet" href="{{ '/assets/site.css' | relative_url }}">
</head>
<body>
  <a class="skip-link" href="#main-content">跳到正文</a>
  <header class="site-header">
    <div class="site-header-inner">
      <a class="site-brand" href="{{ '/' | relative_url }}">DeepSeek Harness 101</a>
      <nav class="site-nav" aria-label="站点导航">
        <a href="{{ '/' | relative_url }}">首页</a>
        <a href="{{ '/chapters/' | relative_url }}">章节目录</a>
        <a href="https://github.com/java2coffee/deepseek-harness-101" target="_blank" rel="noopener">GitHub</a>
      </nav>
    </div>
  </header>
  <main class="site-main" id="main-content">
    {{ content }}
  </main>
  <footer class="site-footer">
    <p>DeepSeek Harness 101 是非官方社区教程，与 DeepSeek 官方没有隶属、合作或背书关系。</p>
    <p>MIT License · <a href="https://github.com/java2coffee/deepseek-harness-101" target="_blank" rel="noopener">查看 GitHub 仓库</a></p>
  </footer>
</body>
</html>
"""

PAGE_LAYOUT = """---
layout: default
---
<div class="prose">
{{ content }}
</div>
"""

TUTORIAL_LAYOUT = """---
layout: default
---
<div class="tutorial-layout">
  <aside class="sidebar">
    {% include sidebar.html %}
  </aside>
  <article class="prose tutorial-content">
    {{ content }}
  </article>
</div>
"""

SIDEBAR = """<details class="chapter-details" open>
  <summary>教程章节</summary>
  <nav class="chapter-nav" aria-label="教程章节">
    <p class="nav-home"><a href="{{ '/chapters/' | relative_url }}">完整章节目录</a></p>
    {% for module in site.data.nav %}
    <section class="nav-module">
      <p class="nav-module-title"><a href="{{ module.url | relative_url }}">{{ module.title }}</a></p>
      <ol class="nav-chapters">
        {% for chapter in module.chapters %}
        <li>
          <a href="{{ chapter.url | relative_url }}"{% if page.url == chapter.url %} class="active" aria-current="page"{% endif %}>
            <span class="nav-id">{{ chapter.id }}</span>
            <span>{{ chapter.short | escape }}</span>
          </a>
        </li>
        {% endfor %}
      </ol>
    </section>
    {% endfor %}
  </nav>
</details>
"""

CSS = """:root {
  --blue: #2563eb;
  --blue-dark: #1d4ed8;
  --blue-soft: #eff6ff;
  --ink: #1f2937;
  --muted: #64748b;
  --line: #e2e8f0;
  --code-bg: #0f172a;
  --page: #ffffff;
  --wash: #f8fafc;
}

* { box-sizing: border-box; }

html { scroll-behavior: smooth; }

body {
  margin: 0;
  color: var(--ink);
  background: var(--page);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB",
    "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
  line-height: 1.75;
  -webkit-font-smoothing: antialiased;
}

a { color: var(--blue); text-decoration: none; }
a:hover { text-decoration: underline; }
a:focus-visible { outline: 3px solid #93c5fd; outline-offset: 2px; }

.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  z-index: 20;
  padding: 0.6rem 1rem;
  color: #fff;
  background: var(--blue-dark);
}
.skip-link:focus { left: 1rem; top: 1rem; }

.site-header {
  border-bottom: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.96);
}
.site-header-inner {
  max-width: 1180px;
  margin: 0 auto;
  padding: 0.85rem 1.25rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}
.site-brand {
  color: #0f172a;
  font-size: 1.08rem;
  font-weight: 750;
  letter-spacing: 0.01em;
}
.site-nav { display: flex; flex-wrap: wrap; gap: 0.35rem 1.1rem; }
.site-nav a { color: #334155; font-size: 0.95rem; }

.site-main {
  max-width: 1180px;
  margin: 0 auto;
  padding: 2rem 1.25rem 3.5rem;
}

.prose { max-width: 940px; margin: 0 auto; }
.prose h1 { line-height: 1.3; letter-spacing: -0.015em; }
.prose h2 { margin-top: 2.2rem; padding-bottom: 0.25rem; border-bottom: 1px solid var(--line); }
.prose h3 { margin-top: 1.6rem; }
.prose h1, .prose h2, .prose h3, .prose h4 { color: #0f172a; }
.prose p, .prose li { color: #263244; }
.prose blockquote {
  margin: 1.25rem 0;
  padding: 0.65rem 1rem;
  color: #334155;
  background: var(--blue-soft);
  border-left: 4px solid #93c5fd;
  border-radius: 0 0.5rem 0.5rem 0;
}
.prose blockquote p { margin: 0.35rem 0; }
.prose code {
  padding: 0.12em 0.35em;
  color: #1e3a8a;
  background: #eff6ff;
  border-radius: 0.3rem;
  font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
  font-size: 0.92em;
}
.prose pre {
  overflow-x: auto;
  padding: 1rem;
  color: #e2e8f0;
  background: var(--code-bg);
  border-radius: 0.65rem;
  line-height: 1.6;
}
.prose pre code { padding: 0; color: inherit; background: transparent; }
.prose table {
  display: block;
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  border-collapse: collapse;
  font-size: 0.95rem;
}
.prose table th, .prose table td { padding: 0.55rem 0.7rem; border: 1px solid var(--line); }
.prose table th { background: #f1f5f9; text-align: left; }
.prose img { max-width: 100%; height: auto; border: 1px solid var(--line); border-radius: 0.45rem; }
.prose hr { border: 0; border-top: 1px solid var(--line); margin: 2rem 0; }

.tutorial-layout {
  display: grid;
  grid-template-columns: minmax(220px, 280px) minmax(0, 1fr);
  gap: 2rem;
  align-items: start;
}
.tutorial-content { max-width: none; margin: 0; min-width: 0; }
.sidebar {
  position: sticky;
  top: 1rem;
  max-height: calc(100vh - 2rem);
  overflow: auto;
  padding: 0.85rem;
  border: 1px solid var(--line);
  border-radius: 0.75rem;
  background: var(--wash);
  font-size: 0.9rem;
}
.chapter-details summary { cursor: pointer; font-weight: 700; color: #0f172a; }
.chapter-nav { margin-top: 0.75rem; }
.nav-home { margin: 0 0 0.85rem; }
.nav-module { margin: 1.15rem 0 0; }
.nav-module-title { margin: 0 0 0.45rem; font-weight: 700; color: #334155; }
.nav-module-title a { color: #334155; }
.nav-chapters { margin: 0; padding-left: 1.25rem; }
.nav-chapters li { margin: 0.35rem 0; }
.nav-chapters a { display: inline-block; color: #475569; line-height: 1.45; }
.nav-chapters a.active { color: var(--blue-dark); font-weight: 700; }
.nav-id { display: inline-block; min-width: 3.6em; color: var(--muted); font-family: ui-monospace, monospace; font-size: 0.82em; }

.site-footer {
  max-width: 1180px;
  margin: 0 auto;
  padding: 1.25rem;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 0.86rem;
}
.site-footer p { margin: 0.35rem 0; }

.not-found { text-align: center; padding: 3rem 1rem; }

@media (max-width: 840px) {
  .site-main { padding-top: 1.4rem; }
  .tutorial-layout { grid-template-columns: 1fr; gap: 1.25rem; }
  .sidebar { position: static; max-height: none; }
  .prose { max-width: 100%; }
}
"""

NOT_FOUND_HTML = """---
layout: default
title: 页面未找到
permalink: /404.html
---
<div class="prose not-found">
<h1>页面未找到</h1>
<p>这个地址没有对应的教程页面。</p>
<p><a href="{{ '/' | relative_url }}">返回项目首页</a> 或 <a href="{{ '/chapters/' | relative_url }}">浏览完整章节目录</a>。</p>
</div>
"""


def github_url(path: str, is_dir: bool) -> str:
    base = GITHUB_TREE if is_dir else GITHUB_BLOB
    return base + quote(path, safe="/")


def relative_url(target: str, page_dir: str) -> str:
    rel = posixpath.relpath(target, page_dir or ".")
    return rel


def page_relative(target_dir: str, page_dir: str) -> str:
    rel = posixpath.relpath(target_dir or ".", page_dir or ".")
    if not rel.endswith("/"):
        rel += "/"
    return rel


def map_target(target: str, source_rel: str, page_dir: str, *, is_image: bool) -> str:
    if target.startswith(("http://", "https://", "mailto:", "tel:", "data:", "#", "//")):
        return target
    if target.startswith("/"):
        return target

    path_part, sep, fragment = target.partition("#")
    if not path_part:
        return target

    source_dir = posixpath.dirname(source_rel)
    resolved = posixpath.normpath(posixpath.join(source_dir, path_part))
    if resolved == ".":
        resolved = ""
    source_path = ROOT / resolved
    is_dir_target = path_part.endswith("/") or source_path.is_dir()

    site_path: str | None = None
    if resolved in {"", ".", "README.md"}:
        return page_relative("", page_dir) + (f"#{fragment}" if sep else "")
    elif resolved == "chapters":
        site_path = "chapters"
    elif resolved.startswith("assets/"):
        if not is_dir_target:
            site_path = resolved
    elif resolved.startswith("docs/evidence/") and not is_dir_target and resolved.endswith(".txt"):
        site_path = resolved[len("docs/"):]
    elif resolved.startswith("chapters/") and "/images/" in resolved and not is_dir_target:
        site_path = resolved
    else:
        chapter_match = re.fullmatch(r"chapters/([^/]+)/([^/]+)/README\.md", resolved)
        if chapter_match:
            site_path = f"chapters/{chapter_match.group(1)}/{chapter_match.group(2)}"
        elif re.fullmatch(r"chapters/[^/]+/[^/]+", resolved) and is_dir_target:
            site_path = resolved
        elif re.fullmatch(r"chapters/[^/]+", resolved) and is_dir_target:
            site_path = resolved

    if site_path is None:
        return github_url(resolved, is_dir_target) + (f"#{fragment}" if sep else "")

    if (ROOT / site_path).is_dir() or site_path == "chapters":
        url = page_relative(site_path, page_dir)
    else:
        url = relative_url(site_path, page_dir)
    if sep:
        url += f"#{fragment}"
    return url


def rewrite_links(text: str, source_rel: str, page_dir: str) -> str:
    masked, _ = mask_code(text)

    def replace(match: re.Match[str]) -> str:
        if all(char in " \n\r\t" for char in masked[match.start():match.end()]):
            return match.group(0)
        target = match.group(3)
        new_target = map_target(target, source_rel, page_dir, is_image=bool(match.group(1)))
        if new_target == target:
            return match.group(0)
        return f"{match.group(1)}[{match.group(2)}]({new_target})"

    return LINK_RE.sub(replace, text)


def front_matter(title: str, description: str, layout: str, canonical: str | None = None) -> str:
    lines = [
        "---",
        f"layout: {layout}",
        f"title: {json.dumps(title, ensure_ascii=False)}",
        f"description: {json.dumps(description, ensure_ascii=False)}",
    ]
    if canonical:
        lines.append(f"canonical: {json.dumps(canonical, ensure_ascii=False)}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def write_page(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def reset_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def build() -> None:
    root = PROJECT_ROOT
    docs = root / "docs"
    docs.mkdir(exist_ok=True)

    readme = read_text(root / "README.md")
    module_titles = MODULE_HEADING_RE.findall(readme)
    if len(module_titles) != 6:
        raise SystemExit(f"README 模块标题应为 6 个，实际为 {len(module_titles)} 个")
    rows, errors = parse_roadmap(root)
    if errors:
        raise SystemExit("无法构建站点：\n" + "\n".join(errors))
    expected_rows = sum(MODULE_COUNTS.values())
    if len(rows) != expected_rows:
        raise SystemExit(f"ROADMAP 章节应为 {expected_rows} 篇，实际为 {len(rows)} 篇")

    for row in rows:
        title_match = re.fullmatch(r"\[(.*?)\]\((.*?)\)", row["title"])
        row["display_title"] = title_match.group(1) if title_match else row["title"]

    module_dirs = sorted(path.name for path in (root / "chapters").iterdir() if path.is_dir())
    if len(module_dirs) != 6:
        raise SystemExit(f"chapters/ 模块目录应为 6 个，实际为 {len(module_dirs)} 个")

    by_module: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        by_module.setdefault(Path(row["path"]).parent.name, []).append(row)

    nav: list[dict[str, object]] = []
    for module_dir, module_title in zip(module_dirs, module_titles):
        chapters = by_module.get(module_dir, [])
        chapter_nav = []
        for row in chapters:
            short = row["display_title"].split("：", 1)[0]
            chapter_nav.append(
                {
                    "id": row["id"],
                    "short": short,
                    "title": row["display_title"],
                    "url": f"/{row['path']}/",
                }
            )
        nav.append(
            {
                "module": module_dir,
                "title": module_title,
                "url": f"/chapters/{module_dir}/",
                "chapters": chapter_nav,
            }
        )

    reset_dir(docs / "chapters")
    reset_dir(docs / "assets")
    (docs / "_layouts").mkdir(parents=True, exist_ok=True)
    (docs / "_includes").mkdir(parents=True, exist_ok=True)
    (docs / "_data").mkdir(parents=True, exist_ok=True)

    (docs / "_config.yml").write_text(CONFIG_YML, encoding="utf-8")
    (docs / "_layouts" / "default.html").write_text(DEFAULT_LAYOUT, encoding="utf-8")
    (docs / "_layouts" / "page.html").write_text(PAGE_LAYOUT, encoding="utf-8")
    (docs / "_layouts" / "tutorial.html").write_text(TUTORIAL_LAYOUT, encoding="utf-8")
    (docs / "_includes" / "sidebar.html").write_text(SIDEBAR, encoding="utf-8")
    (docs / "_data" / "nav.json").write_text(
        json.dumps(nav, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (docs / "assets" / "site.css").parent.mkdir(parents=True, exist_ok=True)
    (docs / "assets" / "site.css").write_text(CSS, encoding="utf-8")
    (docs / "404.html").write_text(NOT_FOUND_HTML, encoding="utf-8")

    # Copy project-level assets and chapter images; do not touch docs/evidence.
    shutil.copytree(root / "assets", docs / "assets", dirs_exist_ok=True)
    for row in rows:
        chapter = root / row["path"]
        source_images = chapter / "images"
        if source_images.is_dir():
            shutil.copytree(source_images, docs / row["path"] / "images", dirs_exist_ok=True)

    # Home page.
    home_title = "DeepSeek Harness 零基础保姆级教程"
    home_description = "面向中文开发者的 DeepSeek Harness 零基础保姆级教程，包含六个模块、31 篇中文图文教程。"
    home_content = rewrite_links(readme, "README.md", "")
    write_page(docs / "index.md", front_matter(home_title, home_description, "page") + home_content)

    # Chapter catalog.
    catalog_lines = [
        "# 完整章节目录",
        "",
        "本教程共六个模块、31 篇文章。章节正文与图片来自项目的 `chapters/` 目录。",
        "",
    ]
    for module in nav:
        catalog_lines.append(f"## {module['title']}")
        catalog_lines.append("")
        for chapter in module["chapters"]:
            relative_chapter = chapter["url"].lstrip("/").removeprefix("chapters/")
            catalog_lines.append(
                f"- [{chapter['id']} · {chapter['title']}]({relative_chapter})"
            )
        catalog_lines.append("")
    write_page(
        docs / "chapters" / "index.md",
        front_matter("完整章节目录", "DeepSeek Harness 101 的六个模块、31 篇教程目录。", "page")
        + "\n".join(catalog_lines),
    )

    # Module and chapter pages.
    for module in nav:
        module_dir = str(module["module"])
        module_lines = [f"# {module['title']}", ""]
        for chapter in module["chapters"]:
            rel = chapter["url"].lstrip("/").removeprefix(f"chapters/{module_dir}/")
            module_lines.append(f"- [{chapter['id']} · {chapter['title']}]({rel})")
        module_lines.extend(["", "[返回完整章节目录](../)", ""])
        write_page(
            docs / "chapters" / module_dir / "index.md",
            front_matter(str(module["title"]), f"{module['title']} 章节列表。", "tutorial")
            + "\n".join(module_lines),
        )

        for chapter in module["chapters"]:
            row = next(r for r in rows if r["id"] == chapter["id"])
            source_rel = f"{row['path']}/README.md"
            source_text = read_text(root / source_rel)
            first_line = source_text.splitlines()[0]
            if not first_line.startswith(f"# {row['id']} · "):
                raise SystemExit(f"{source_rel}: 首行不是章节标题")
            page_dir = row["path"]
            content = rewrite_links(source_text, source_rel, page_dir)
            write_page(
                docs / row["path"] / "index.md",
                front_matter(
                    first_line[2:],
                    f"DeepSeek Harness 101 教程：{row['display_title']}",
                    "tutorial",
                )
                + content,
            )

    # Static sitemap for Search Console and crawlers.
    urls = [f"{SITE_URL}/", f"{SITE_URL}/chapters/"]
    for module in nav:
        urls.append(f"{SITE_URL}{module['url']}")
        for chapter in module["chapters"]:
            urls.append(f"{SITE_URL}{chapter['url']}")
    sitemap = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in urls:
        sitemap.append(f"  <url><loc>{escape(url)}</loc></url>")
    sitemap.append("</urlset>")
    (docs / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")


ROOT = PROJECT_ROOT


def main() -> int:
    build()
    print(f"Built pages under {PROJECT_ROOT / 'docs'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

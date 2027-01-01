#!/usr/bin/env python3
"""Render the five documents in docs/ into the HTML the course site shows.

Run after editing anything in docs/:   python3 site/build_lessons.py
Output: site/lessons/p1.html ... p6.html (do not edit those by hand).
"""
import os, re, glob
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = "https://github.com/ayushcody/genai-basics/blob/main"
DOCS = [
    ("p1", "01-foundations.md"),
    ("p2", "02-going-further.md"),
    ("p3", "03-in-production.md"),
    ("p4", "04-evaluation-and-safety.md"),
    ("p5", "05-frontier-2026.md"),
    ("p6", "06-january-2027.md"),
]


def slug(text, seen):
    t = re.sub(r"<[^>]+>", "", text).lower()
    t = re.sub(r"[^\w\- ]", "", t).strip().replace(" ", "-")
    if t in seen:
        seen[t] += 1
        return "%s-%d" % (t, seen[t])
    seen[t] = 0
    return t


def headings(html):
    """Give every heading an id that matches GitHub's anchor for the same text."""
    seen = {}

    def repl(m):
        level, inner = m.group(1), m.group(2)
        return '<h%s id="%s">%s</h%s>' % (level, slug(inner, seen), inner, level)

    return re.sub(r"<h([1-6])>(.*?)</h\1>", repl, html)


def links(html):
    # a chapter's video plays in the site player rather than opening the file
    html = re.sub(r'href="\.\./videos/(ch\d+)/[^"]*"',
                  lambda m: 'href="#" data-video="%s"' % m.group(1), html)
    # code and other repo files open on GitHub
    html = re.sub(r'href="\.\./(examples|docs|videos)/([^"]*)"',
                  lambda m: 'href="%s/%s/%s" target="_blank" rel="noopener"' % (REPO, m.group(1), m.group(2)),
                  html)
    # the next-part link and the index link stay inside the site
    def part_link(m):
        n = int(m.group(1))
        return 'href="#/learn/p%d"' % n
    html = re.sub(r'href="0(\d)-[^"]*\.md"', part_link, html)
    html = html.replace('href="README.md"', 'href="#/"')
    return html


def main():
    out_dir = os.path.join(HERE, "lessons")
    os.makedirs(out_dir, exist_ok=True)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])
    for pid, doc in DOCS:
        text = open(os.path.join(ROOT, "docs", doc)).read()
        md.reset()
        html = md.convert(text)
        html = links(headings(html))
        path = os.path.join(out_dir, pid + ".html")
        with open(path, "w") as f:
            f.write("<!-- generated from docs/%s by site/build_lessons.py; do not edit -->\n" % doc)
            f.write(html + "\n")
        print("%s  %s  %d bytes" % (path, doc, len(html)))


if __name__ == "__main__":
    main()

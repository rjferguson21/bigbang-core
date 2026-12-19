"""MkDocs hook: publish the core and app package READMEs as reference pages.

The READMEs stay where they are (helm-docs and `task readme` own them); this
adds each one to the site under reference/<group>/<name>.md and appends it to
the Packages nav section. Relative links in them point at repo files, so they
are rewritten to GitHub URLs.
"""

import posixpath
import re
from pathlib import Path

from mkdocs.structure.files import File

REPO = "https://github.com/rjferguson21/bigbang-core"
GROUPS = {"core": "Core packages", "packages": "App packages"}
LINK = re.compile(r"(\]\()([^)\s#]+)([^)]*\))")

_pages = {}  # site path -> repo-relative README path


def _readmes(root):
    for group in GROUPS:
        for readme in sorted((root / group).glob("*/README.md")):
            yield group, readme.parent.name, readme.relative_to(root).as_posix()


def on_config(config):
    root = Path(config.config_file_path).parent
    _pages.clear()
    sections = {group: [] for group in GROUPS}
    for group, name, rel in _readmes(root):
        path = f"reference/{group}/{name}.md"
        _pages[path] = rel
        sections[group].append({name: path})
    for entry in config.nav:
        if isinstance(entry, dict) and "Packages" in entry:
            entry["Packages"] += [{GROUPS[g]: pages} for g, pages in sections.items() if pages]
    return config


def on_files(files, config):
    root = Path(config.config_file_path).parent
    for path, rel in _pages.items():
        files.append(File.generated(config, path, content=(root / rel).read_text()))
    return files


def on_page_markdown(markdown, page, config, files):
    rel = _pages.get(page.file.src_uri)
    if rel is None:
        return markdown
    base = posixpath.dirname(rel)

    def fix(m):
        target = m.group(2)
        if re.match(r"[a-z]+:", target) or target.startswith("/"):
            return m.group(0)
        resolved = posixpath.normpath(posixpath.join(base, target))
        return f"{m.group(1)}{REPO}/blob/main/{resolved}{m.group(3)}"

    return LINK.sub(fix, markdown)

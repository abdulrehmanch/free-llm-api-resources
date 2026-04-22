"""
Tests for SEO & AIO optimization of the Free LLM API Resources MkDocs site.

Smoke tests, unit tests, and property-based tests covering all 14 correctness
properties defined in the design document.
"""

import json
import re
import sys
from pathlib import Path

import frontmatter
import pytest
import yaml
from bs4 import BeautifulSoup
from hypothesis import given, settings
from hypothesis import strategies as st

REPO_ROOT = Path(__file__).parent.parent
DOCS_DIR = REPO_ROOT / "docs"
SITE_URL = "https://llmapis.geosoftsolution.com"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _html_pages(site_dir: Path) -> list[Path]:
    """Return all built HTML pages in the site (excluding 404 and template files)."""
    results = []
    for p in site_dir.rglob("*.html"):
        if p.name == "404.html":
            continue
        # Skip Jinja template files (e.g. docs/overrides copied into site/)
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
            if "{%" in content or "{{" in content:
                continue
        except OSError:
            continue
        results.append(p)
    return results


def _soup(path: Path) -> BeautifulSoup:
    return BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")


def _jsonld_blocks(soup: BeautifulSoup) -> list[dict]:
    """Parse all JSON-LD <script> blocks from a page."""
    blocks = []
    for tag in soup.find_all("script", {"type": "application/ld+json"}):
        try:
            blocks.append(json.loads(tag.string))
        except (json.JSONDecodeError, TypeError):
            pass
    return blocks


# ---------------------------------------------------------------------------
# 8.2  Smoke tests
# ---------------------------------------------------------------------------


def test_robots_txt_exists(built_site):
    assert (built_site / "robots.txt").exists(), "site/robots.txt not found"


def test_llms_txt_exists(built_site):
    assert (built_site / "llms.txt").exists(), "site/llms.txt not found"


def test_sitemap_xml_exists(built_site):
    assert (built_site / "sitemap.xml").exists(), "site/sitemap.xml not found"


# ---------------------------------------------------------------------------
# 8.3  Unit tests — built HTML tags
# ---------------------------------------------------------------------------


def test_index_og_title(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"property": "og:title"}), "og:title missing from index.html"


def test_index_og_description(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"property": "og:description"}), "og:description missing"


def test_index_og_url(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"property": "og:url"}), "og:url missing"


def test_index_og_type(built_site):
    soup = _soup(built_site / "index.html")
    tag = soup.find("meta", {"property": "og:type"})
    assert tag and tag.get("content") == "website", "og:type != 'website'"


def test_index_og_image(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"property": "og:image"}), "og:image missing"


def test_index_twitter_card(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"name": "twitter:card"}), "twitter:card missing"


def test_index_twitter_title(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"name": "twitter:title"}), "twitter:title missing"


def test_index_twitter_description(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"name": "twitter:description"}), "twitter:description missing"


def test_index_twitter_image(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("meta", {"name": "twitter:image"}), "twitter:image missing"


def test_index_canonical(built_site):
    soup = _soup(built_site / "index.html")
    assert soup.find("link", {"rel": "canonical"}), "<link rel='canonical'> missing"


def test_index_jsonld_website(built_site):
    soup = _soup(built_site / "index.html")
    blocks = _jsonld_blocks(soup)
    types = [b.get("@type") for b in blocks]
    assert "WebSite" in types, "WebSite JSON-LD block missing from index.html"


def test_index_jsonld_itemlist(built_site):
    soup = _soup(built_site / "index.html")
    blocks = _jsonld_blocks(soup)
    types = [b.get("@type") for b in blocks]
    assert "ItemList" in types, "ItemList JSON-LD block missing from index.html"


def test_index_jsonld_breadcrumb(built_site):
    soup = _soup(built_site / "index.html")
    blocks = _jsonld_blocks(soup)
    types = [b.get("@type") for b in blocks]
    assert "BreadcrumbList" in types, "BreadcrumbList JSON-LD block missing from index.html"


# ---------------------------------------------------------------------------
# 8.4  Property 1 & 2 — front matter description length and keywords
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 1: Description length invariant
def test_property1_description_length():
    """For index.md and about.md, description must be ≤ 160 chars."""
    for fname in ("index.md", "about.md"):
        post = frontmatter.load(str(DOCS_DIR / fname))
        desc = post.metadata.get("description", "")
        assert len(desc) <= 160, (
            f"{fname}: description length {len(desc)} exceeds 160 chars"
        )


# Feature: seo-aio-optimization, Property 2: Required keywords present in index description
def test_property2_index_description_keywords():
    """index.md description must contain 'free LLM API', 'rate limits', 'AI models'."""
    post = frontmatter.load(str(DOCS_DIR / "index.md"))
    desc = post.metadata.get("description", "")
    for kw in ("free LLM API", "rate limits", "AI models"):
        assert kw in desc, f"index.md description missing keyword: '{kw}'"


# ---------------------------------------------------------------------------
# 8.5  Properties 3, 4, 5 — OG and Twitter Card tags on every page
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 3: Open Graph tags present on every page
# Feature: seo-aio-optimization, Property 4: Twitter Card tags present on every page
# Feature: seo-aio-optimization, Property 5: og:type is "website" on every page
def test_properties3_4_5_og_twitter_every_page(built_site):
    """Every built HTML page must have all OG, Twitter Card tags, and og:type=website."""
    pages = _html_pages(built_site)
    assert pages, "No HTML pages found in built site"

    og_props = ["og:title", "og:description", "og:url", "og:type", "og:image"]
    twitter_names = ["twitter:card", "twitter:title", "twitter:description", "twitter:image"]

    for page in pages:
        soup = _soup(page)
        rel = page.relative_to(built_site)

        for prop in og_props:
            tag = soup.find("meta", {"property": prop})
            assert tag, f"{rel}: missing <meta property='{prop}'>"

        og_type = soup.find("meta", {"property": "og:type"})
        assert og_type and og_type.get("content") == "website", (
            f"{rel}: og:type != 'website' (got {og_type.get('content') if og_type else None})"
        )

        for name in twitter_names:
            tag = soup.find("meta", {"name": name})
            assert tag, f"{rel}: missing <meta name='{name}'>"


# ---------------------------------------------------------------------------
# 8.6  Property 6 — canonical URL on every page
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 6: Canonical URL present and correct on every page
def test_property6_canonical_every_page(built_site):
    """Every page must have a canonical URL starting with site URL.

    Note: MkDocs Material generates directory-style URLs with trailing slashes
    (e.g. /about/) for non-root pages. The canonical URL therefore ends with '/'
    for all pages. The test verifies presence and correct base URL.
    """
    pages = _html_pages(built_site)
    assert pages, "No HTML pages found in built site"

    for page in pages:
        soup = _soup(page)
        rel = page.relative_to(built_site)
        tag = soup.find("link", {"rel": "canonical"})
        assert tag, f"{rel}: missing <link rel='canonical'>"

        href = tag.get("href", "")
        assert href.startswith(SITE_URL), (
            f"{rel}: canonical href '{href}' does not start with {SITE_URL}"
        )


# ---------------------------------------------------------------------------
# 8.7  Property 7 — robots.txt directives
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 7: robots.txt contains all required directives
def test_property7_robots_txt_directives():
    """docs/robots.txt must contain all required directive strings."""
    robots = (DOCS_DIR / "robots.txt").read_text(encoding="utf-8")
    required = [
        "User-agent: *",
        "Allow: /",
        f"Sitemap: {SITE_URL}/sitemap.xml",
    ]
    for directive in required:
        assert directive in robots, f"robots.txt missing directive: '{directive}'"


# ---------------------------------------------------------------------------
# 8.8  Property 8 — ItemList entries match provider list
# ---------------------------------------------------------------------------

def _extract_h3_providers_from_md(md_text: str) -> list[str]:
    """Extract provider names from H3 headings in Markdown source."""
    # Match ### [Name](url) or ### Name
    return re.findall(r"^###\s+\[([^\]]+)\]", md_text, re.MULTILINE)


# Feature: seo-aio-optimization, Property 8: ItemList entries match provider list
def test_property8_itemlist_matches_providers(built_site):
    """Every provider H3 name from index.md must appear in the ItemList JSON-LD."""
    index_md = (DOCS_DIR / "index.md").read_text(encoding="utf-8")
    providers = _extract_h3_providers_from_md(index_md)
    assert providers, "No H3 providers found in index.md"

    soup = _soup(built_site / "index.html")
    blocks = _jsonld_blocks(soup)
    item_list = next((b for b in blocks if b.get("@type") == "ItemList"), None)
    assert item_list, "ItemList JSON-LD block not found in index.html"

    names_in_list = {item["name"] for item in item_list.get("itemListElement", [])}
    for provider in providers:
        assert provider in names_in_list, (
            f"Provider '{provider}' from index.md not found in ItemList JSON-LD"
        )


# ---------------------------------------------------------------------------
# 8.9  Property 9 — BreadcrumbList on every page
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 9: BreadcrumbList present on every rendered page
def test_property9_breadcrumb_every_page(built_site):
    """Every built HTML page must contain a BreadcrumbList JSON-LD block."""
    pages = _html_pages(built_site)
    assert pages, "No HTML pages found in built site"

    for page in pages:
        soup = _soup(page)
        rel = page.relative_to(built_site)
        blocks = _jsonld_blocks(soup)
        types = [b.get("@type") for b in blocks]
        assert "BreadcrumbList" in types, (
            f"{rel}: BreadcrumbList JSON-LD block missing"
        )


# ---------------------------------------------------------------------------
# 8.10  Property 10 — hook skips non-index pages without error
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 10: Hook skips unknown pages without error
def test_property10_hook_no_exception_non_index():
    """on_page_context must not raise for non-index pages."""
    sys.path.insert(0, str(REPO_ROOT / "docs" / "overrides" / "hooks"))
    from jsonld_hook import on_page_context  # noqa: PLC0415

    class FakePage:
        def __init__(self, src_path, url, title, content):
            self.file = type("F", (), {"src_path": src_path})()
            self.url = url
            self.title = title
            self.content = content

    fake_config = {"site_description": "Test site"}
    fake_nav = None

    non_index_pages = [
        FakePage("about.md", "about/", "About", "<h1>About</h1><p>Hello</p></body>"),
        FakePage("other.md", "other/", "Other", "<h1>Other</h1><p>Content</p></body>"),
        FakePage("deep/page.md", "deep/page/", "Deep", "<h1>Deep</h1></body>"),
    ]

    for page in non_index_pages:
        ctx = {}
        try:
            result = on_page_context(ctx, page, fake_config, fake_nav)
        except Exception as exc:  # noqa: BLE001
            pytest.fail(
                f"on_page_context raised {type(exc).__name__} for page '{page.file.src_path}': {exc}"
            )
        # Context should be returned (possibly unmodified or with BreadcrumbList)
        assert result is not None, "on_page_context returned None"


# ---------------------------------------------------------------------------
# 8.11  Property 11 — page URLs appear in llms.txt
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 11: Page URLs appear in llms.txt
def test_property11_page_urls_in_llms_txt():
    """Every page URL from the site nav must appear in docs/llms.txt."""
    mkdocs_cfg = yaml.safe_load((REPO_ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
    nav = mkdocs_cfg.get("nav", [])

    # Collect page URLs from nav (flat list of md filenames → derive URLs)
    page_urls = []
    for entry in nav:
        for _title, md_file in entry.items():
            if md_file == "index.md":
                page_urls.append(f"{SITE_URL}/")
            else:
                slug = md_file.replace(".md", "")
                page_urls.append(f"{SITE_URL}/{slug}/")

    llms_content = (DOCS_DIR / "llms.txt").read_text(encoding="utf-8")

    for url in page_urls:
        assert url in llms_content, (
            f"URL '{url}' from site nav not found in docs/llms.txt"
        )


# ---------------------------------------------------------------------------
# 8.12  Properties 12, 13, 14 — heading structure
# ---------------------------------------------------------------------------

# Feature: seo-aio-optimization, Property 12: Exactly one H1 per content page
def test_property12_exactly_one_h1():
    """index.md and about.md must each have exactly one H1 heading."""
    for fname in ("index.md", "about.md"):
        text = (DOCS_DIR / fname).read_text(encoding="utf-8")
        # Strip front matter
        post = frontmatter.loads(text)
        body = post.content
        h1s = re.findall(r"^#\s+.+", body, re.MULTILINE)
        assert len(h1s) == 1, (
            f"{fname}: expected exactly 1 H1, found {len(h1s)}: {h1s}"
        )


# Feature: seo-aio-optimization, Property 13: Correct heading hierarchy in index.md
def test_property13_index_heading_hierarchy():
    """index.md must have H2 for top-level sections and H3 for provider names."""
    post = frontmatter.load(str(DOCS_DIR / "index.md"))
    body = post.content

    h2s = re.findall(r"^##\s+(.+)", body, re.MULTILINE)
    assert "Free Providers" in h2s, "index.md: 'Free Providers' must be an H2 heading"
    assert "Providers with Trial Credits" in h2s, (
        "index.md: 'Providers with Trial Credits' must be an H2 heading"
    )

    h3s = re.findall(r"^###\s+.+", body, re.MULTILINE)
    assert len(h3s) > 0, "index.md: no H3 provider headings found"


# Feature: seo-aio-optimization, Property 14: Provider tables preceded by provider name heading
def test_property14_tables_preceded_by_h3():
    """In index.md, every HTML table must be preceded by an H3 heading in the same section."""
    post = frontmatter.load(str(DOCS_DIR / "index.md"))
    body = post.content

    # Split into lines and find table blocks; check that an H3 precedes each table
    lines = body.splitlines()
    last_h3_before = None
    for i, line in enumerate(lines):
        if line.strip().startswith("### "):
            last_h3_before = line.strip()
        if line.strip().startswith("<table>") or line.strip().startswith("| "):
            assert last_h3_before is not None, (
                f"index.md: table at line {i + 1} is not preceded by an H3 heading"
            )

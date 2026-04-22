"""
MkDocs hook: inject JSON-LD structured data into page HTML.

- All pages: BreadcrumbList
- Home page (index.md): WebSite + ItemList (providers extracted from H3 headings)
"""

import json
import re

SITE_URL = "https://llmapis.geosoftsolution.com"


def _slug(name: str) -> str:
    """Convert a provider name to a URL-friendly anchor slug."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _extract_providers(html: str) -> list[str]:
    """Extract provider names from H3 headings in rendered HTML."""
    return re.findall(r"<h3[^>]*>.*?<a[^>]*>([^<]+)</a>.*?</h3>", html, re.DOTALL)


def _script_tag(data: dict) -> str:
    return (
        '<script type="application/ld+json">\n'
        + json.dumps(data, ensure_ascii=False, indent=2)
        + "\n</script>"
    )


def _inject(content: str, scripts: str) -> str:
    """Inject script tags before </body> if present, otherwise append."""
    if "</body>" in content:
        return content.replace("</body>", scripts + "\n</body>", 1)
    return content + "\n" + scripts


def on_page_context(context, page, config, nav):
    """Inject JSON-LD structured data into page HTML."""
    try:
        if not page.content:
            return context

        scripts = []

        # BreadcrumbList — all pages
        breadcrumb_items = [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": SITE_URL + "/",
            }
        ]
        if page.url and page.url not in ("", ".", "./", "index.html"):
            breadcrumb_items.append(
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": page.title or page.url,
                    "item": SITE_URL + "/" + page.url.lstrip("/"),
                }
            )

        scripts.append(
            _script_tag(
                {
                    "@context": "https://schema.org",
                    "@type": "BreadcrumbList",
                    "itemListElement": breadcrumb_items,
                }
            )
        )

        # Home page extras: WebSite + ItemList
        if page.file.src_path in ("index.md",):
            site_description = config.get("site_description", "")

            scripts.append(
                _script_tag(
                    {
                        "@context": "https://schema.org",
                        "@type": "WebSite",
                        "name": "Free LLM API Resources",
                        "url": SITE_URL,
                        "description": site_description,
                    }
                )
            )

            providers = _extract_providers(page.content)
            item_list_elements = [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "name": name,
                    "url": f"{SITE_URL}/#{_slug(name)}",
                }
                for i, name in enumerate(providers)
            ]

            scripts.append(
                _script_tag(
                    {
                        "@context": "https://schema.org",
                        "@type": "ItemList",
                        "name": "Free LLM API Providers",
                        "itemListElement": item_list_elements,
                    }
                )
            )

        page.content = _inject(page.content, "\n".join(scripts))

    except Exception:
        # Silently skip — never raise a build error
        pass

    return context

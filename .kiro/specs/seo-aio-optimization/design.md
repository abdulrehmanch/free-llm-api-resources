# Design Document: SEO & AIO Optimization

## Overview

This design covers the implementation of SEO (Search Engine Optimization) and AIO (AI Optimization) improvements for the Free LLM API Resources MkDocs Material site at `https://llmapis.geosoftsolution.com`.

The site is a static MkDocs Material site with two content pages (`index.md`, `about.md`). All changes are purely configuration, content, and lightweight Python hook scripts — no build pipeline changes or external services are required.

The implementation touches five areas:

1. **MkDocs configuration** — enabling plugins (`meta`, `social`, `sitemap`) and declaring `hooks`
2. **Page front matter** — adding `description` and `keywords` to Markdown files
3. **Theme overrides** — injecting Open Graph, Twitter Card, and canonical URL tags via a custom `main.html` partial
4. **Hook scripts** — injecting JSON-LD structured data at build time via a MkDocs hook
5. **Static files** — authoring `docs/robots.txt` and `docs/llms.txt` and copying them to the built site root

---

## Architecture

```mermaid
graph TD
    A[mkdocs.yml] -->|enables| B[meta plugin]
    A -->|enables| C[social plugin]
    A -->|enables| D[sitemap plugin]
    A -->|declares| E[hooks: jsonld_hook.py]
    A -->|extra_files| F[docs/robots.txt → /robots.txt]
    A -->|extra_files| G[docs/llms.txt → /llms.txt]

    B -->|reads front matter| H[docs/index.md]
    B -->|reads front matter| I[docs/about.md]

    C -->|generates| J[og:image cards]

    E -->|on_page_context| K[injects JSON-LD script tags]

    L[docs/overrides/main.html] -->|extends base| M[og: / twitter: / canonical tags]
```

All SEO/AIO artefacts are produced at `mkdocs build` time. There is no runtime server-side logic.

---

## Components and Interfaces

### 1. MkDocs Configuration (`mkdocs.yml`)

Adds or updates the following keys:

- `site_url: https://llmapis.geosoftsolution.com` (already present — verify)
- `plugins:` list: `search`, `meta`, `social`, `sitemap`
- `hooks:` list pointing to `docs/overrides/hooks/jsonld_hook.py`
- `extra_files:` list: `docs/robots.txt`, `docs/llms.txt`
- `custom_dir: docs/overrides` under `theme:`

### 2. Page Front Matter

Each Markdown page gains a YAML front matter block:

```yaml
---
description: "..."   # ≤160 chars, contains target keywords
keywords: "free LLM API, rate limits, AI models, ..."
---
```

The `meta` plugin reads these keys and emits the corresponding `<meta>` tags automatically.

### 3. Theme Override — `docs/overrides/main.html`

Extends the MkDocs Material base template to inject:

- Open Graph tags (`og:title`, `og:description`, `og:url`, `og:type`, `og:image`)
- Twitter Card tags (`twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`)
- Canonical URL tag (`<link rel="canonical">`)

MkDocs Material exposes the `extrahead` block for this purpose.

```html
{% extends "base.html" %}
{% block extrahead %}
  <!-- Open Graph -->
  <meta property="og:title" content="{{ page.title | e }}" />
  <meta property="og:description" content="{{ page.meta.description | default(config.site_description) | e }}" />
  <meta property="og:url" content="{{ page.canonical_url }}" />
  <meta property="og:type" content="website" />
  <meta property="og:image" content="{{ config.extra.og_image }}" />
  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{{ page.title | e }}" />
  <meta name="twitter:description" content="{{ page.meta.description | default(config.site_description) | e }}" />
  <meta name="twitter:image" content="{{ config.extra.og_image }}" />
  <!-- Canonical -->
  <link rel="canonical" href="{{ page.canonical_url }}" />
{% endblock %}
```

`page.canonical_url` is provided by MkDocs Material and already strips trailing slashes for non-root pages.

### 4. JSON-LD Hook — `docs/overrides/hooks/jsonld_hook.py`

A MkDocs hook that fires on the `on_page_context` event. It injects a `<script type="application/ld+json">` block into `page.content` (appended before `</body>`) for:

- **All pages**: `BreadcrumbList` schema
- **Home page (`index.md`)**: `WebSite` schema + `ItemList` schema listing providers

The hook reads provider names from the rendered page content (or a static list) to build the `ItemList`.

Interface:

```python
def on_page_context(context, page, config, nav):
    """Inject JSON-LD structured data into page HTML."""
    ...
    return context
```

The hook MUST silently skip pages it has no template for (no exception raised).

### 5. Static Files

| Source | Destination | Mechanism |
|---|---|---|
| `docs/robots.txt` | `/robots.txt` | MkDocs `extra_files` or placed directly in `docs/` |
| `docs/llms.txt` | `/llms.txt` | MkDocs `extra_files` or placed directly in `docs/` |

MkDocs copies files from `docs/` that are not `.md` to the built site root automatically, so placing them directly in `docs/` is sufficient without needing `extra_files`.

---

## Data Models

### Front Matter Schema (per page)

```yaml
description: string   # required, ≤160 chars
keywords: string      # comma-separated keyword list
```

### JSON-LD: WebSite

```json
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "Free LLM API Resources",
  "url": "https://llmapis.geosoftsolution.com",
  "description": "<site_description from mkdocs.yml>"
}
```

### JSON-LD: ItemList (home page)

```json
{
  "@context": "https://schema.org",
  "@type": "ItemList",
  "name": "Free LLM API Providers",
  "itemListElement": [
    {
      "@type": "ListItem",
      "position": 1,
      "name": "OpenRouter",
      "url": "https://llmapis.geosoftsolution.com/#openrouter"
    }
    // ... one entry per provider
  ]
}
```

### JSON-LD: BreadcrumbList

```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {
      "@type": "ListItem",
      "position": 1,
      "name": "Home",
      "item": "https://llmapis.geosoftsolution.com/"
    }
  ]
}
```

### llms.txt Structure

```
# Free LLM API Resources

> A curated list of services providing free access or trial credits for API-based LLM usage, including rate limits and available models.

## Pages

- [Home](https://llmapis.geosoftsolution.com/) — Full provider list with rate limits and models
- [About](https://llmapis.geosoftsolution.com/about/) — Project background and contributing guide

## Provider Categories

- [Free Providers](https://llmapis.geosoftsolution.com/#free-providers) — Providers with no-cost API access
- [Providers with Trial Credits](https://llmapis.geosoftsolution.com/#providers-with-trial-credits) — Providers offering sign-up credits
```

### robots.txt Structure

```
User-agent: *
Allow: /

Sitemap: https://llmapis.geosoftsolution.com/sitemap.xml
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Description length invariant

*For any* Markdown page (`index.md`, `about.md`) with a `description` front matter value, the length of that value SHALL be at most 160 characters.

**Validates: Requirements 1.4, 1.5**

### Property 2: Required keywords present in index description

*For any* build of the site, the `description` value in `docs/index.md` front matter SHALL contain the substrings "free LLM API", "rate limits", and "AI models".

**Validates: Requirements 1.4**

### Property 3: Open Graph tags present on every page

*For any* page rendered by the site, the output HTML SHALL contain `<meta property="og:title">`, `<meta property="og:description">`, `<meta property="og:url">`, `<meta property="og:type">`, and `<meta property="og:image">` tags in the `<head>`.

**Validates: Requirements 2.3**

### Property 4: Twitter Card tags present on every page

*For any* page rendered by the site, the output HTML SHALL contain `<meta name="twitter:card">`, `<meta name="twitter:title">`, `<meta name="twitter:description">`, and `<meta name="twitter:image">` tags in the `<head>`.

**Validates: Requirements 2.4**

### Property 5: og:type is "website" on every page

*For any* page rendered by the site, the `content` attribute of the `<meta property="og:type">` tag SHALL equal `website`.

**Validates: Requirements 2.5**

### Property 6: Canonical URL present and correct on every page

*For any* page rendered by the site, the output HTML SHALL contain a `<link rel="canonical">` tag whose `href` starts with `https://llmapis.geosoftsolution.com`, and for any non-root page, the `href` SHALL NOT end with `/`.

**Validates: Requirements 3.1, 3.2**

### Property 7: robots.txt contains all required directives

*For any* build of the site, the content of `robots.txt` SHALL contain `User-agent: *`, `Allow: /`, and `Sitemap: https://llmapis.geosoftsolution.com/sitemap.xml`.

**Validates: Requirements 4.3, 4.4, 8.3**

### Property 8: ItemList entries match provider list

*For any* set of provider names present in `index.md`, every provider name SHALL appear as a `name` field in the `ItemList` JSON-LD block injected on the home page.

**Validates: Requirements 5.2**

### Property 9: BreadcrumbList present on every rendered page

*For any* page processed by the JSON-LD hook, the output HTML SHALL contain at least one `<script type="application/ld+json">` block whose parsed JSON has `@type` equal to `BreadcrumbList`.

**Validates: Requirements 5.3**

### Property 10: Hook skips unknown pages without error

*For any* page path that is not `index.md`, the JSON-LD hook function SHALL complete without raising an exception and SHALL return the page context unmodified (except for BreadcrumbList injection).

**Validates: Requirements 5.5**

### Property 11: Page URLs appear in llms.txt

*For any* page URL in the site navigation, that URL SHALL appear in the content of `llms.txt`.

**Validates: Requirements 6.4**

### Property 12: Exactly one H1 per content page

*For any* content page (`index.md`, `about.md`), the Markdown source SHALL contain exactly one H1 heading (`# ...`).

**Validates: Requirements 7.1, 7.3**

### Property 13: Correct heading hierarchy in index.md

*For any* build of `index.md`, the top-level section headings "Free Providers" and "Providers with Trial Credits" SHALL be H2 headings, and individual provider names SHALL be H3 headings nested within those sections.

**Validates: Requirements 7.2**

### Property 14: Provider tables preceded by provider name heading

*For any* rate-limits table in `index.md`, there SHALL be an H3 heading identifying the provider name immediately preceding that table within the same section.

**Validates: Requirements 7.4**

---

## Error Handling

| Scenario | Handling |
|---|---|
| `meta` plugin not installed | MkDocs build fails with a clear plugin-not-found error; fix by installing `mkdocs-material` |
| `social` plugin missing Pillow/CairoSVG | Build warning; fallback `og:image` from `extra.og_image` is used |
| JSON-LD hook encounters unknown page | Hook silently skips; no exception; build continues |
| `robots.txt` / `llms.txt` missing from `docs/` | MkDocs build completes but files absent from site; detected by smoke test |
| Front matter `description` > 160 chars | Validation is a content authoring concern; no runtime error; caught by property test |

---

## Testing Strategy

This feature is primarily configuration and static content. The bulk of correctness is verified by:

1. **Smoke tests** — run `mkdocs build --strict` and assert exit code 0; verify presence of `site/robots.txt`, `site/llms.txt`, `site/sitemap.xml`
2. **Unit tests** — parse built HTML files and assert presence of required `<meta>`, `<link>`, and `<script>` tags
3. **Property-based tests** — verify invariants that must hold across all pages and all inputs (see Correctness Properties above)

### Property-Based Testing

Property-based testing applies to the JSON-LD hook logic and front matter validation because:
- The hook processes every page (variable input)
- Front matter values are author-supplied strings (variable input)
- Universal invariants must hold regardless of page content

**Library**: `hypothesis` (Python)
**Minimum iterations**: 100 per property

Each property test is tagged:
```python
# Feature: seo-aio-optimization, Property N: <property_text>
```

### Unit Test Coverage

- `mkdocs.yml` has `plugins:` containing `search`, `meta`, `social`, `sitemap`
- `mkdocs.yml` has `hooks:` pointing to the hook script
- Built `index.html` contains `<meta property="og:title">`
- Built `index.html` contains `<link rel="canonical">`
- Built `index.html` contains `<script type="application/ld+json">` with `WebSite` type
- Built `index.html` contains `<script type="application/ld+json">` with `ItemList` type
- Built `index.html` contains `<script type="application/ld+json">` with `BreadcrumbList` type
- `site/robots.txt` exists and contains required directives
- `site/llms.txt` exists and contains required sections
- `site/sitemap.xml` exists and contains entries for both pages

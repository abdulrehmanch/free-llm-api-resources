# Requirements Document

## Introduction

This feature adds comprehensive SEO (Search Engine Optimization) and AIO (AI Optimization) capabilities to the Free LLM API Resources MkDocs website at https://llmapis.geosoftsolution.com. The site lists free and trial-credit LLM API providers with rate limits and model details.

SEO improvements ensure search engines can discover, index, and rank the site effectively. AIO improvements ensure AI crawlers and large language models can accurately understand, cite, and surface the site's content in AI-generated responses.

## Glossary

- **Site**: The MkDocs Material website at https://llmapis.geosoftsolution.com
- **MkDocs_Config**: The `mkdocs.yml` configuration file at the project root
- **Meta_Plugin**: The MkDocs Material built-in `meta` plugin that injects per-page front matter into HTML `<head>`
- **Social_Plugin**: The MkDocs Material built-in `social` plugin that generates Open Graph preview cards
- **Sitemap_Plugin**: The MkDocs `sitemap` plugin (built-in) that generates `sitemap.xml`
- **JSON_LD**: JSON-Linked Data structured data embedded in a `<script type="application/ld+json">` tag
- **Open_Graph**: A protocol for embedding rich link previews via `<meta property="og:*">` tags
- **Twitter_Card**: Twitter/X rich link preview via `<meta name="twitter:*">` tags
- **llms_txt**: A plain-text file at `/llms.txt` following the llms.txt standard that describes the site for AI crawlers
- **robots_txt**: A plain-text file at `/robots.txt` that instructs web crawlers on allowed/disallowed paths
- **Canonical_URL**: A `<link rel="canonical">` tag that declares the authoritative URL for a page
- **Schema_Org**: Vocabulary from schema.org used in JSON-LD structured data
- **Hooks_Dir**: The `docs/overrides/hooks/` directory containing MkDocs hook Python scripts
- **Overrides_Dir**: The `docs/overrides/` directory containing MkDocs theme override templates

---

## Requirements

### Requirement 1: Page-Level Meta Tags

**User Story:** As a site owner, I want each page to have accurate `<title>`, `<meta name="description">`, and `<meta name="keywords">` tags, so that search engines display relevant snippets in results.

#### Acceptance Criteria

1. THE MkDocs_Config SHALL enable the built-in `meta` plugin so that front matter in Markdown files is injected into the HTML `<head>`.
2. WHEN a Markdown page defines a `description` key in its front matter, THE Meta_Plugin SHALL render that value as `<meta name="description" content="...">` in the page's HTML.
3. WHEN a Markdown page defines a `keywords` key in its front matter, THE Meta_Plugin SHALL render that value as `<meta name="keywords" content="...">` in the page's HTML.
4. THE `docs/index.md` page SHALL include front matter with a `description` value of no more than 160 characters that contains the keywords "free LLM API", "rate limits", and "AI models".
5. THE `docs/about.md` page SHALL include front matter with a `description` value of no more than 160 characters.

---

### Requirement 2: Open Graph and Twitter Card Tags

**User Story:** As a site owner, I want pages to include Open Graph and Twitter Card meta tags, so that links shared on social platforms and messaging apps render rich previews.

#### Acceptance Criteria

1. THE MkDocs_Config SHALL enable the built-in `social` plugin to auto-generate Open Graph preview images for each page.
2. THE MkDocs_Config SHALL define `extra.social_image` or equivalent so that a fallback `og:image` URL is available for pages without generated images.
3. WHEN a page is rendered, THE Site SHALL include `<meta property="og:title">`, `<meta property="og:description">`, `<meta property="og:url">`, `<meta property="og:type">`, and `<meta property="og:image">` tags in the HTML `<head>`.
4. WHEN a page is rendered, THE Site SHALL include `<meta name="twitter:card">`, `<meta name="twitter:title">`, `<meta name="twitter:description">`, and `<meta name="twitter:image">` tags in the HTML `<head>`.
5. THE `og:type` value SHALL be `website` for all pages on the Site.

---

### Requirement 3: Canonical URL Tags

**User Story:** As a site owner, I want each page to declare its canonical URL, so that search engines consolidate link equity and avoid indexing duplicate content.

#### Acceptance Criteria

1. WHEN a page is rendered, THE Site SHALL include a `<link rel="canonical" href="...">` tag whose `href` value equals the page's absolute URL under `https://llmapis.geosoftsolution.com`.
2. THE canonical URL SHALL NOT include a trailing slash for non-root pages.
3. THE canonical URL for the home page SHALL be `https://llmapis.geosoftsolution.com/`.

---

### Requirement 4: XML Sitemap

**User Story:** As a site owner, I want an XML sitemap to be generated and linked in `robots.txt`, so that search engine crawlers can discover all pages efficiently.

#### Acceptance Criteria

1. THE MkDocs_Config SHALL enable the built-in `sitemap` plugin so that `sitemap.xml` is generated at build time.
2. WHEN the site is built, THE Sitemap_Plugin SHALL produce a `sitemap.xml` file at the root of the built site containing an entry for every navigable page.
3. THE `robots.txt` file SHALL include a `Sitemap:` directive pointing to `https://llmapis.geosoftsolution.com/sitemap.xml`.
4. THE `robots.txt` file SHALL allow all crawlers to access all paths via `User-agent: *` and `Allow: /`.

---

### Requirement 5: JSON-LD Structured Data

**User Story:** As a site owner, I want pages to include JSON-LD structured data, so that search engines can display rich results and AI systems can understand the site's content type and authorship.

#### Acceptance Criteria

1. WHEN the home page (`index.md`) is rendered, THE Site SHALL inject a `<script type="application/ld+json">` block containing a `WebSite` Schema_Org type with `name`, `url`, and `description` properties.
2. WHEN the home page is rendered, THE Site SHALL inject a `<script type="application/ld+json">` block containing an `ItemList` Schema_Org type listing each provider as a `ListItem` with `name` and `url` properties.
3. WHEN any page is rendered, THE Site SHALL inject a `<script type="application/ld+json">` block containing a `BreadcrumbList` Schema_Org type reflecting the page's position in the site hierarchy.
4. THE JSON-LD data SHALL be injected via a MkDocs hook script in Hooks_Dir so that it does not require manual editing of theme templates.
5. IF the JSON-LD hook script encounters a page with no matching structured data template, THEN THE hook SHALL skip injection for that page without raising a build error.

---

### Requirement 6: llms.txt File for AI Optimization

**User Story:** As a site owner, I want an `llms.txt` file at the site root, so that AI crawlers and LLM training pipelines can quickly understand the site's purpose, structure, and key content.

#### Acceptance Criteria

1. THE Site SHALL serve a plain-text file at `/llms.txt` following the llms.txt specification (H1 title, optional blockquote summary, sections with Markdown links).
2. THE `llms.txt` file SHALL include an H1 heading with the site name "Free LLM API Resources".
3. THE `llms.txt` file SHALL include a blockquote paragraph summarising the site's purpose in 1–3 sentences.
4. THE `llms.txt` file SHALL include a section listing each documented page with its absolute URL and a one-line description.
5. THE `llms.txt` file SHALL include a section listing the top-level provider categories ("Free Providers", "Providers with Trial Credits") with their anchor URLs.
6. WHEN the site is built, THE `llms.txt` file SHALL be copied from `docs/llms.txt` into the built site root by MkDocs.

---

### Requirement 7: Semantic Heading Structure

**User Story:** As a site owner, I want all content pages to use a single H1 and a logical heading hierarchy, so that search engines and AI crawlers can parse the document outline correctly.

#### Acceptance Criteria

1. THE `docs/index.md` page SHALL contain exactly one H1 heading at the top of the document.
2. THE `docs/index.md` page SHALL use H2 headings for top-level sections ("Free Providers", "Providers with Trial Credits") and H3 headings for individual provider names.
3. THE `docs/about.md` page SHALL contain exactly one H1 heading at the top of the document.
4. WHEN a provider section contains a rate-limits table, THE table SHALL include a `<caption>` or a preceding paragraph that identifies the provider name, so that the table is self-describing when extracted by AI crawlers.

---

### Requirement 8: robots.txt Customization

**User Story:** As a site owner, I want a `robots.txt` file served at the site root, so that I can control crawler access and point crawlers to the sitemap.

#### Acceptance Criteria

1. THE Site SHALL serve a `robots.txt` file at `/robots.txt`.
2. THE `robots.txt` file SHALL be authored as `docs/robots.txt` and copied to the built site root by MkDocs via the `extra_files` or equivalent mechanism.
3. THE `robots.txt` file SHALL contain `User-agent: *`, `Allow: /`, and `Sitemap: https://llmapis.geosoftsolution.com/sitemap.xml`.
4. IF a future requirement restricts specific paths, THEN THE `robots.txt` file SHALL be updated to add `Disallow:` directives for those paths without removing the existing `Allow: /` directive.

---

### Requirement 9: MkDocs Configuration Consolidation

**User Story:** As a developer, I want all SEO and AIO settings to be declared in `mkdocs.yml`, so that the configuration is maintainable in a single file.

#### Acceptance Criteria

1. THE MkDocs_Config SHALL declare `site_url: https://llmapis.geosoftsolution.com` so that the sitemap and canonical URL generation use the correct base URL.
2. THE MkDocs_Config SHALL declare `extra.analytics` or equivalent only if an analytics provider is configured; otherwise THE MkDocs_Config SHALL omit the key entirely.
3. THE MkDocs_Config SHALL list all enabled plugins explicitly under the `plugins:` key, including `search`, `meta`, `social`, and `sitemap`.
4. THE MkDocs_Config SHALL declare `hooks:` pointing to any hook scripts in Hooks_Dir that inject structured data.
5. WHEN the site is built with `mkdocs build`, THE build SHALL complete without warnings related to missing plugins or unresolved hooks.

# Tasks

## Task List

- [x] 1. Update mkdocs.yml configuration
  - [x] 1.1 Add `meta`, `social`, and `sitemap` to the `plugins:` list (keep `search`)
  - [x] 1.2 Add `custom_dir: docs/overrides` under `theme:`
  - [x] 1.3 Add `hooks:` key pointing to `docs/overrides/hooks/jsonld_hook.py`
  - [x] 1.4 Add `extra.og_image` fallback URL under `extra:`

- [x] 2. Add front matter to content pages
  - [x] 2.1 Add `description` (≤160 chars, containing "free LLM API", "rate limits", "AI models") and `keywords` front matter to `docs/index.md`
  - [x] 2.2 Add `description` (≤160 chars) and `keywords` front matter to `docs/about.md`

- [x] 3. Fix heading structure in docs/index.md
  - [x] 3.1 Ensure exactly one H1 at the top of `docs/index.md`
  - [x] 3.2 Ensure "Free Providers" and "Providers with Trial Credits" are H2 headings
  - [x] 3.3 Ensure all individual provider names are H3 headings

- [x] 4. Create theme override for OG, Twitter Card, and canonical tags
  - [x] 4.1 Create `docs/overrides/` directory structure
  - [x] 4.2 Create `docs/overrides/main.html` extending `base.html` with `extrahead` block injecting all `og:*`, `twitter:*`, and `<link rel="canonical">` tags

- [x] 5. Create JSON-LD hook script
  - [x] 5.1 Create `docs/overrides/hooks/` directory
  - [x] 5.2 Create `docs/overrides/hooks/jsonld_hook.py` implementing `on_page_context` that injects `WebSite` and `ItemList` JSON-LD on the home page and `BreadcrumbList` on all pages; silently skips pages with no matching template

- [x] 6. Create robots.txt
  - [x] 6.1 Create `docs/robots.txt` with `User-agent: *`, `Allow: /`, and `Sitemap: https://llmapis.geosoftsolution.com/sitemap.xml`

- [x] 7. Create llms.txt
  - [x] 7.1 Create `docs/llms.txt` with H1 heading, blockquote summary, `## Pages` section with absolute URLs, and `## Provider Categories` section with anchor URLs

- [x] 8. Write tests
  - [x] 8.1 Create `tests/` directory and `tests/test_seo_aio.py`
  - [x] 8.2 Write smoke tests: assert `site/robots.txt`, `site/llms.txt`, `site/sitemap.xml` exist after build
  - [x] 8.3 Write unit tests: parse built HTML and assert presence of `og:*`, `twitter:*`, `<link rel="canonical">`, and JSON-LD `<script>` tags
  - [x] 8.4 Write property test for Property 1 & 2: read front matter from `index.md` and `about.md`, assert description length ≤ 160 and required keywords present
  - [x] 8.5 Write property test for Properties 3, 4, 5: for each built HTML page, assert all OG and Twitter Card tags present and `og:type` equals "website"
  - [x] 8.6 Write property test for Property 6: for each built HTML page, assert canonical URL is present, starts with site URL, and non-root pages have no trailing slash
  - [x] 8.7 Write property test for Property 7: read `docs/robots.txt`, assert all required directive strings present
  - [x] 8.8 Write property test for Property 8: extract provider names from `index.md`, build site, parse ItemList JSON-LD, assert all names present
  - [x] 8.9 Write property test for Property 9: for each built HTML page, assert a BreadcrumbList JSON-LD block is present
  - [x] 8.10 Write property test for Property 10: call hook function with generated non-index page objects, assert no exception raised
  - [x] 8.11 Write property test for Property 11: for each page URL in site nav, assert URL appears in `docs/llms.txt`
  - [x] 8.12 Write property test for Properties 12, 13, 14: parse `index.md` and `about.md`, assert exactly one H1, correct H2/H3 hierarchy, and provider tables preceded by H3 headings

- [x] 9. Verify build
  - [x] 9.1 Run `mkdocs build --strict` and confirm exit code 0 with no plugin or hook warnings

# T03-A — International SEO foundation

This change contains infrastructure only. It preserves all existing post files, the T01 baseline and the translation-debt registry. No unapproved translation content or manifest is committed. The 60 pending translations remain in the private review archive.

- A single language resolver covers published, reviewed, indexable article siblings and nine equivalent institutional page groups (27 routes). Missing article translations link to a labelled language home, not a purported equivalent article.
- Canonical URLs remain self-referencing. Hreflang and Open Graph alternate locales use the same resolver. The default home remains x-default; article clusters do not invent a default.
- Article JSON-LD now includes the existing stable article_id as identifier. The SEO gate compares the rendered sitemap and every article cluster with the approved inventory, rather than only testing reciprocity. An approved noindex article is a release-gate failure under this project's all-editions-indexable policy.
- Sitemap excludes unreviewed, unpublished and noindex posts, and is empty in prelaunch mode. Build reports and local review directories are explicitly excluded. The host-root robots.txt is not controlled by this GitHub Pages project; a subdirectory robots.txt is not a replacement.
- Both PR and deployment workflows enforce the inventory-aware gate. No change to public hosting before merge.

Outstanding: private full-site Jekyll preview for 60 drafts, publication date/translation provenance policy, localized graphics and interactive functionality, performance optimization and human linguistic/documentary review. No indexing or search visibility outcomes claimed. No approval inferred from draft text or from passing automated checks.

# Agency site branding and route maintenance

All pages use the same local `docs/style.css`, favicon `docs/brand.svg`, and social card `docs/social-card.png`. The current name is Adtivio. Before adopting a new brand, use the helper below (dry run by default) and replace both image assets, verify all titles, metadata, canonicals, sitemap/robots, breadcrumbs, and current GitHub Pages route. Domain/hosting changes require separate DNS approval.

`node scripts/rename-brand.cjs "New Name"` lists affected HTML files and does not write. Add `--apply` only after choosing a name. The helper replaces the current displayed brand text without changing URLs or the route name. It does not generate a new logo.

Home retains the old fragment IDs as short navigation summaries. The actual interactive mockup and calculator now have dedicated pages. Enquiries remain disabled; see bridge/README.md. Changes to pages or routes must update sitemap.xml, test coverage and navigation consistently.

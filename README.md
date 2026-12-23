# AWS Certified Generative AI Developer (AIP-C01) Study Notes

Japanese study notes for the AWS Certified Generative AI Developer – Professional (AIP-C01) exam,
organized by topic, with Mermaid diagrams, tables and slide images.

**Site:** https://minhng3087.github.io/aip-c01/

## Contents

| # | Chapter | Folder |
|---|---|---|
| 1 | Generative AI Fundamentals and Bedrock | [01_generative_ai_fundamentals_and_bedrock](01_generative_ai_fundamentals_and_bedrock/) |
| 2 | Managing Data for Generative AI | [02_managing_data_for_generative_ai](02_managing_data_for_generative_ai/) |
| 3 | Agentic AI | [03_agentic_ai](03_agentic_ai/) |
| 4 | Operational Efficiency and Optimization | [04_operational_efficiency_and_optimization](04_operational_efficiency_and_optimization/) |
| 5 | Managing Models with SageMaker AI | [05_managing_models_with_sagemaker_ai](05_managing_models_with_sagemaker_ai/) |

## Repository layout

```
NN_<chapter>/        one folder per chapter, numbered in study order
  00_index.md        chapter metadata (source page range); not shown on the site
  01_<topic>.md ...  one page per topic
  images/            images used by the pages
scripts/
  build_index.py     builds index.html (a single page that embeds every .md)
  package_zip.py     builds index.html, converts images to WebP and zips the site
.github/workflows/
  pages.yml          deploys the site to GitHub Pages on every push to main
```

`index.html` is a build output and is not committed.

## Updating the site

1. Edit or add `.md` files (and images) in a chapter folder.
2. Commit and push to `main`.
3. GitHub Actions rebuilds and deploys the site (about 3–5 minutes). Progress is shown in the **Actions** tab.

One-time setup: **Settings → Pages → Build and deployment → Source = GitHub Actions**.

## Local preview

```bash
python scripts/build_index.py   # writes index.html at the project root
```

Open `index.html` in a browser. An internet connection is required (marked and mermaid are loaded from a CDN).

To build the same package that is deployed:

```bash
pip install pillow
python scripts/package_zip.py --lossless   # -> dist/study_notes_YYYYMMDD.zip (lossless WebP)
```

## Writing rules

- Use `##` / `###` ATX headings only (no setext headings, no HTML headings): heading numbers and the
  table of contents are generated from them.
- Put images in the chapter's `images/` folder and link them as `images/<name>.png`.

## Note

The original course slides are for personal use only and are not included in this repository.

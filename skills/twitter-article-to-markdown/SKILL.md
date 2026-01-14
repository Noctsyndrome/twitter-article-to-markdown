---
name: twitter-article-to-markdown
description: Save Twitter (X) Articles and Threads as formatted Markdown files. Use when the user wants to download, archive, or convert a Twitter/X article or thread URL to a local Markdown file. Triggers on requests like "save this tweet", "download this article to markdown", "convert X article to md", or when a Twitter/X URL is provided with intent to save content locally.
---

# Twitter Article to Markdown

Save Twitter (X) Articles and Threads as clean, formatted Markdown files using browser automation.

## Requirements

- Python 3.7+
- `playwright` and `beautifulsoup4`

Install dependencies:
```bash
pip install playwright beautifulsoup4
playwright install chromium
```

## Usage

Run the script with a Twitter/X URL:

```bash
python scripts/save-article.py <url>
```

### Example

```bash
python scripts/save-article.py https://x.com/thedankoe/article/2010042119121957316
```

## Output Format

The script creates an organized folder structure:

```
YYYY-MM-DD_username_Title-Slug/
├── YYYY-MM-DD_username_Title-Slug.md
```

### Markdown Structure

```markdown
# Article Title

**Author:** Display Name (@username)
**Date:** YYYY-MM-DD HH:MM:SS
**Source:** https://x.com/...

[Article content with preserved formatting]
```

## Features

- **No API Key**: Uses Playwright browser automation
- **Rich Formatting**: Preserves headings, bold, italic, lists, blockquotes
- **Metadata Extraction**: Author (name + @username), publish date
- **Organized Output**: Date-based folder naming with username

## Supported Content

- **X Articles**: Full rich text with styling
- **Standard Threads**: Basic tweet extraction with images

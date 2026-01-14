# Twitter Article to Markdown

A Python script to scrape Twitter (X) Articles and Threads and save them as clean, formatted Markdown files.

## Features

- **No API Key Required**: Uses [Playwright](https://playwright.dev/) for browser automation.
- **Support for X Articles**: Preserves rich formatting including:
  - Headings (H1, H2)
  - Bold, Italic, Strikethrough
  - Ordered and Unordered Lists
  - Blockquotes
  - Images (saved as links)
- **Smart Metadata Extraction**:
  - **Author**: Extracts display name and @username (e.g., `DAN KOE (@thedankoe)`).
  - **Date**: Extracts precise publish time (e.g., `2026-01-10 17:32:40`).
- **Organized Output**:
  - Automatically creates a folder for each article.
  - Naming Convention: `YYYY-MM-DD_username_Title-Slug`.
  - Example: `2026-01-10_thedankoe_If-you-have-multiple-interests`

## Requirements

- Python 3.7+
- Playwright
- BeautifulSoup4

## Installation

1. Clone or download this repository.
2. Install the required Python packages:

```bash
pip install playwright beautifulsoup4
```

3. Install the Playwright browser binaries (Chromium):

```bash
playwright install chromium
```

## Usage

Run the script from the command line, providing the Twitter/X URL:

```bash
python save-article.py <url>
```

### Example

```bash
python save-article.py https://x.com/thedankoe/article/2010042119121957316
```

## Output

The script will create a new directory in the current location.

**Directory Structure:**
```
/2026-01-10_thedankoe_If-you-have-multiple-interests/
  ├── 2026-01-10_thedankoe_If-you-have-multiple-interests.md
```

**Markdown Content Preview:**
```markdown
# Article Title

**Author:** DAN KOE (@thedankoe)
**Date:** 2026-01-10 17:32:40
**Source:** https://x.com/thedankoe/article/...

Article content goes here...
```

## Notes
- The script uses a headless browser, so it may take a few seconds to load the page.
- Ensure you have a stable internet connection.

## Gemini Skill

This project includes a pre-packaged skill for AI coding assistants (Gemini/Antigravity). The skill is located at `skills/twitter-article-to-markdown/`.

### Installation

Copy the `skills/twitter-article-to-markdown` folder to your Gemini skills directory:
- **Windows**: `C:\Users\<user>\.gemini\antigravity\skills\`
- **macOS/Linux**: `~/.gemini/antigravity/skills/`

### Usage with AI Assistant

Once installed, simply ask your AI assistant:
- "请帮我下载这篇 Twitter 文章：[URL]"
- "Save this tweet to markdown: [URL]"
- "Download this X article: [URL]"

The AI will automatically use the skill to fetch and save the article.

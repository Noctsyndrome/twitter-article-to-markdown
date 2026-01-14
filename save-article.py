import sys
import os
import re
from playwright.sync_api import sync_playwright
try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Please run: pip install beautifulsoup4")
    sys.exit(1)

def clean_filename(title):
    return re.sub(r'[\\/*?:"<>|]', "", title)[:50].strip()

def tweet_to_markdown(tweet_element):
    """
    Simpler extractor for a standard tweet (timeline feed item).
    """
    try:
        user_name_el = tweet_element.query_selector('[data-testid="User-Name"]')
        user_name = user_name_el.inner_text().split('\n')[0] if user_name_el else "Unknown"
        
        text_el = tweet_element.query_selector('[data-testid="tweetText"]')
        text = text_el.inner_text() if text_el else ""
        
        image_els = tweet_element.query_selector_all('[data-testid="tweetPhoto"] img')
        images = [img.get_attribute("src") for img in image_els]
        
        md = f"**{user_name}**:\n\n{text}\n"
        for img in images:
            md += f"\n![]({img})\n"
        
        md += "\n---\n"
        return md
    except Exception as e:
        print(f"Error parsing tweet: {e}")
        return ""

def process_node(node):
    """
    Recursively process a BeautifulSoup node to Markdown text.
    Handles bold, italic, and images.
    """
    if node.name == 'br':
        return "\n"
    if node.name == 'img':
        return f"![Image]({node.get('src', '')})"
    
    # Handle bold/italic
    prefix = ""
    suffix = ""
    style = node.get('style', '')
    
    if node.name in ['b', 'strong'] or 'font-weight: bold' in style or 'font-weight: 700' in style:
        prefix += "**"
        suffix = "**" + suffix
    if node.name in ['i', 'em'] or 'font-style: italic' in style:
        prefix += "*"
        suffix = "*" + suffix
        
    # Process children
    content = ""
    if hasattr(node, 'children'):
        for child in node.children:
            if child.name is None: # NavigableString
                 content += child.string if child.string else ""
            else:
                 content += process_node(child)
    else:
        content = node.string if node.string else ""
        
    return f"{prefix}{content}{suffix}"

def parse_x_article(html_content):
    """
    Parse the innerHTML of a Twitter Article using BeautifulSoup.
    Maps 'longform-*' classes to Markdown.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    md_output = ""
    
    # Twitter Articles usually have a flat list of block divs inside the container
    # We iterate over the direct children or the blocks that seem to be paragraphs.
    
    # Based on observation, blocks often have 'longform-*' classes directly,
    # OR they are wrappers. Let's find all divs with 'longform' classes or photos.
    # Note: Structure is nested. We need to be careful not to duplicate text.
    
    # Strategy: Find the top-level blocks.
    # The structure saw in subagent:
    # <div data-contents="true">
    #   <div class="longform-unstyled" data-block="true">...</div>
    #   <div class="longform-header-two" data-block="true">...</div>
    # </div>
    
    # Let's find that `data-contents="true"` container if possible, or just all blocks.
    content_root = soup.find('div', attrs={'data-contents': 'true'})
    if not content_root:
        # Fallback: search for any longform element's parent?
        # Or just use the soup itself if we passed the container innerHTML
        content_root = soup
        
    # We want to iterate ONLY over the "blocks" to avoid processing children twice.
    # Blocks usually have `data-block="true"`.
    blocks = content_root.find_all(attrs={'data-block': 'true'})
    
    # If no blocks found (maybe different structure), try finding usage of classes directly
    if not blocks:
         blocks = content_root.find_all(True, class_=lambda c: c and 'longform' in c)

    for block in blocks:
        # Determine type
        classes = block.get('class', [])
        current_text = process_node(block).strip()
        
        # Explicitly find images in this block (recursive)
        # This covers cases where process_node misses them or they are deep in structure
        block_images = []
        imgs = block.find_all('img')
        for img in imgs:
            src = img.get('src')
            if src and "emoji" not in src: # Filter out emojis if any
                block_images.append(src)
        
        # Add images to output
        for src in block_images:
             # Avoid duplication if process_node already added it
             if f"({src})" not in current_text:
                 md_output += f"\n![]({src})\n"

        # Add text content based on type
        if 'longform-header-one' in classes:
            md_output += f"# {current_text}\n\n"
        elif 'longform-header-two' in classes:
            md_output += f"## {current_text}\n\n"
        elif 'longform-blockquote' in classes:
            md_output += f"> {current_text}\n\n"
        elif 'longform-unordered-list-item' in classes:
            md_output += f"- {current_text}\n"
        elif 'longform-ordered-list-item' in classes:
            md_output += f"1. {current_text}\n"
        else:
            # Standard paragraph
            if current_text:
                md_output += f"{current_text}\n\n"
             
    return md_output

def main():
    if len(sys.argv) < 2:
        print("Usage: python save_thread.py <twitter_url>")
        sys.exit(1)

    url = sys.argv[1]
    
    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print(f"Navigating to {url}...")
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('article', timeout=30000)
        except Exception as e:
             print(f"Navigation warning: {e}")

        print("Loading content...")
        
        # Check for X Article
        article_container = page.query_selector('[data-testid="twitterArticleRichTextView"]')
        
        if article_container:
            print("Detected X Article format. Parsing with BeautifulSoup...")
            
            # Get the TITLE
            title = "X Article"
            try:
                # Use the specific selector provided by user
                title_el = page.query_selector('[data-testid="twitter-article-title"]')
                if title_el:
                    title = title_el.inner_text()
                else:
                    # Fallback: Look for the first h1/h2 in the main role/article tag
                    main_el = page.query_selector('article') or page.query_selector('[role="main"]')
                    if main_el:
                         heading = main_el.query_selector('span[style*="font-weight: 700"], span[style*="font-weight: bold"]')
                         if heading:
                             title = heading.inner_text()
            except Exception as e:
                print(f"Title extraction warning: {e}")
                
            # Get AUTHOR (display name and @username)
            author_display = "Unknown"
            author_username = "unknown"
            try:
                # Get display name from meta tag
                name_el = page.query_selector('[itemprop="author"] [itemprop="name"]')
                if name_el:
                    tag_name = name_el.evaluate("el => el.tagName").upper()
                    if tag_name == "META":
                        author_display = name_el.get_attribute("content")
                    else:
                        author_display = name_el.inner_text().split('\n')[0].strip()
                
                # Get @username from additionalName meta or URL
                username_el = page.query_selector('[itemprop="author"] [itemprop="additionalName"]')
                if username_el:
                    tag_name = username_el.evaluate("el => el.tagName").upper()
                    if tag_name == "META":
                        author_username = username_el.get_attribute("content")
                    else:
                        author_username = username_el.inner_text().strip()
                
                if not author_username or author_username == "unknown":
                    # Fallback: extract from URL
                    import re as re_module
                    match = re_module.search(r'x\.com/([^/]+)/', url)
                    if match:
                        author_username = match.group(1)
                         
            except Exception as e:
                print(f"Author extraction warning: {e}")

            # Get DATE (full datetime for markdown, YYYY-MM-DD for filename)
            date_full = "Unknown"
            date_short = "UnknownDate"
            try:
                time_el = page.query_selector('time')
                if time_el:
                    dt = time_el.get_attribute('datetime') # e.g. 2026-01-10T17:32:40.000Z
                    if dt:
                        # Format: YYYY-MM-DD HH:MM:SS (remove T and Z)
                        date_full = dt.replace('T', ' ').replace('.000Z', '').replace('Z', '')
                        date_short = dt.split('T')[0]
            except Exception as e:
                print(f"Date extraction warning: {e}")

            # Format author for markdown
            author_markdown = f"{author_display} (@{author_username})"

            markdown_content = f"# {title}\n\n**Author:** {author_markdown}\n**Date:** {date_full}\n**Source:** {url}\n\n"
            
            # Get HTML content
            html_content = article_container.inner_html()
            
            # Parse
            markdown_content += parse_x_article(html_content)
            
            # Determine filename and folder
            # Structure: YYYY-MM-DD_username_title-words
            # Title: first 5 words, hyphen-separated, no spaces
            title_words = re.sub(r'[^\w\s]', '', title).split()[:5]
            title_slug = '-'.join(title_words)
            
            base_name = f"{date_short}_{author_username}_{title_slug}"
            
            # Create folder
            output_dir = os.path.join(os.getcwd(), base_name)
            os.makedirs(output_dir, exist_ok=True)
            
            filename = f"{base_name}.md"
            output_path = os.path.join(output_dir, filename)
            
        else:
            # Fallback to Thread
            print("Detected Standard Thread. Scrolling...")
            for _ in range(5):
                page.mouse.wheel(0, 500)
                page.wait_for_timeout(500)
                
            tweets = page.query_selector_all('article')
            print(f"Found {len(tweets)} items.")
            
            markdown_content = f"# Twitter Thread\n\nSource: {url}\n\n"
            for tweet in tweets:
                markdown_content += tweet_to_markdown(tweet)
            
            # For threads, we might not have a clear date/author for the whole thing easily without more logic,
            # but we can try to use the first tweet's info if available, or just stick to current behavior for now
            # to be safe. User specifically asked about "Articles" context.
            filename = "twitter_thread.md"
            output_path = os.path.join(os.getcwd(), filename)
            
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(markdown_content)
            
        print(f"Successfully saved to: {output_path}")
        browser.close()

if __name__ == "__main__":
    main()

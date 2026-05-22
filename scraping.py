import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import re

async def scrape_website_text(url: str) -> str:
    """Scrapes a given URL and returns the cleaned text content."""
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()

            # Navigate to URL, wait for it to load
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            html = await page.content()
            await browser.close()

            # Clean HTML using BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")

            # Remove scripts, styles, and empty elements
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()

            text = soup.get_text(separator=' ')
            # Clean up whitespace
            text = re.sub(r'\s+', ' ', text).strip()

            # Return max 2000 chars to avoid overwhelming the LLM
            return text[:2000]
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return f"Could not scrape {url}: {str(e)}"

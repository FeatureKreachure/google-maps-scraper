import os
import random
import asyncio
import logging
from playwright.async_api import async_playwright

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0"
]

async def try_navigate(page, url, retries=5, wait_time=5):  # retries and wait time were 3
    for attempt in range(1, retries + 1):
        try:
            await page.goto(url, wait_until='load', timeout=100000)  # was 30000
            return True
        except Exception as e:
            print(f"[Attempt {attempt}] Failed to navigate to {url}: {e}")
            logging.warning(f"[Attempt {attempt}] Failed to navigate to {url}: {e}")
            await asyncio.sleep(wait_time)
    return False

async def try_wait_for_selector(page, selector, retries=3, wait_time=2):
    for attempt in range(1, retries + 1):
        try:
            await page.wait_for_selector(selector, timeout=30000) # was 15000
            return True
        except Exception as e:
            print(f"[Attempt {attempt}] Failed to wait for selector {selector}: {e}")
            logging.warning(f"[Attempt {attempt}] Failed to wait for selector {selector}: {e}")
            await asyncio.sleep(wait_time)
    return False

async def scrape_maps(search_query, output_path, headless=True):
    """
    Step 1: Search Google Maps and save the search results feed to maps.html
    """
    base_url = 'https://maps.google.com'
    os.makedirs(output_path, exist_ok=True)

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        context = await browser.new_context(
            java_script_enabled=True,
            user_agent=random.choice(USER_AGENTS)
        )
        page = await context.new_page()

        if not await try_navigate(page, base_url):
            print("❌ Failed to load Google Maps")
            logging.error("Failed to load Google Maps homepage")
            return

        # Find search box
        input_box = page.locator('//input[@name="q"]')
        await input_box.fill(search_query)
        await input_box.press('Enter')

        # Wait for search results feed
        xpath_search_result_element = '//div[@role="feed"]'
        if not await try_wait_for_selector(page, xpath_search_result_element):
            print(f"❌ Failed to load search results for: {search_query}")
            logging.error(f"Failed to load search results feed for: {search_query}")
            return

        results_container = await page.query_selector(xpath_search_result_element)
        await results_container.scroll_into_view_if_needed()

        # Scroll to bottom
        keep_scrolling = True
        while keep_scrolling:
            await results_container.press('Space')
            await asyncio.sleep(random.uniform(1.2, 2.3))
            if await results_container.query_selector('//span[text()="You\'ve reached the end of the list."]'):
                await results_container.press('Space')
                keep_scrolling = False

        html = await results_container.inner_html()
        with open(os.path.join(output_path, 'maps.html'), 'w', encoding='utf-8') as f:
            f.write(html)

        await context.close()
        await browser.close()

    print(f"Saved maps.html to {output_path}")
    logging.info(f"Saved maps.html to {output_path}")

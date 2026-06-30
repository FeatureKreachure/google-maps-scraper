# tummydough/pull_places.py

import os
import asyncio
import logging
import random
from playwright.async_api import async_playwright

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0"
]

async def try_navigate(page, url, retries=3, wait_time=3):
    for attempt in range(1, retries + 1):
        try:
            await page.goto(url, timeout=30000)
            return True
        except Exception as e:
            print(f"[Attempt {attempt}] Failed to navigate to {url}: {e}")
            logging.warning(f"[Attempt {attempt}] Failed to navigate to {url}: {e}")
            await asyncio.sleep(wait_time)
    return False

async def try_wait_for_selector(page, selector, retries=3, wait_time=2):
    for attempt in range(1, retries + 1):
        try:
            await page.wait_for_selector(selector, timeout=10000)
            return True
        except Exception as e:
            print(f"[Attempt {attempt}] Failed to wait for {selector}: {e}")
            logging.warning(f"[Attempt {attempt}] Failed to wait for {selector}: {e}")
            await asyncio.sleep(wait_time)
    return False

async def pull_places(place_urls_path, output_path, headless=True):
    """
    Step 3: Visit each place URL and save the business page content to HTML files.
    """
    with open(place_urls_path, "r", encoding="utf-8") as f:
        urls = [line.strip().replace("&amp;", "&") for line in f if line.strip()]

    places_folder = os.path.join(output_path, "places")
    os.makedirs(places_folder, exist_ok=True)

    failed_file_path = os.path.join(output_path, "failed_place_urls.txt")

    logging.info(f"Starting Step 3: pull_places with {len(urls)} URLs")

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        context = await browser.new_context(
            java_script_enabled=True,
            user_agent=random.choice(USER_AGENTS)
        )
        page = await context.new_page()

        for i, url in enumerate(urls):
            print(f"[{i+1}/{len(urls)}] Visiting: {url}")
            logging.info(f"[{i+1}/{len(urls)}] Visiting: {url}")

            try:
                xpath_main_info = '//div[@role="main"]'
                success_nav = await try_navigate(page, url)
                success_wait = await try_wait_for_selector(page, xpath_main_info) if success_nav else False

                if success_nav and success_wait:
                    main_content = await (await page.query_selector(xpath_main_info)).inner_html()
                    output_file = os.path.join(places_folder, f"business_{i+1}.html")
                    with open(output_file, "w", encoding="utf-8") as f:
                        f.write(main_content)
                    print(f"    Saved to {output_file}")
                    logging.info(f"Saved to {output_file}")
                else:
                    print(f"    Skipped due to repeated failures: {url}")
                    logging.error(f"Skipped due to repeated failures: {url}")
                    with open(failed_file_path, "a", encoding="utf-8") as f:
                        f.write(url + "\n")

            except Exception as e:
                print(f"    Failed to scrape: {e}")
                logging.error(f"Failed to scrape {url}: {e}")
                with open(failed_file_path, "a", encoding="utf-8") as f:
                    f.write(url + "\n")
                continue

        await context.close()
        await browser.close()

    print(f"Finished pulling {len(urls)} places into {places_folder}")
    logging.info(f"Finished Step 3: {len(urls)} places written to {places_folder}")

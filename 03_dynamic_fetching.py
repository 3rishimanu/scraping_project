"""
Demo 3: Dynamic & Stealthy Fetching
=====================================
Covers: DynamicFetcher (Playwright-based), page_action callbacks,
        wait_selector, network_idle, StealthyFetcher with anti-bot bypass,
        DynamicSession and StealthySession for persistent browser contexts,
        and domain blocking.
"""

from __future__ import annotations

from scrapling.fetchers import DynamicFetcher, StealthyFetcher


def demo_dynamic_basic():
    """DynamicFetcher — load a JS-rendered page."""
    print("\n--- DynamicFetcher basic ---")
    page = DynamicFetcher.fetch(
        "https://quotes.toscrape.com/js/",
        headless=True,
        network_idle=True,
    )
    print(f"Status: {page.status}")
    quotes = page.css("div.quote")
    print(f"JS-rendered quotes found: {quotes.length}")
    if quotes.first:
        text = quotes.first.css("span.text::text").get("")
        author = quotes.first.css("small.author::text").get("")
        print(f"  First quote: {str(text)[:60]}... — {author}")


def demo_dynamic_wait_selector():
    """Wait for a specific element to appear before extracting."""
    print("\n--- DynamicFetcher wait_selector ---")
    page = DynamicFetcher.fetch(
        "https://quotes.toscrape.com/js/",
        headless=True,
        wait_selector="div.quote",
        wait_selector_state="visible",
    )
    quotes = page.css("div.quote span.text::text").getall()
    print(f"Quotes loaded after wait: {len(quotes)}")


def demo_dynamic_page_action():
    """Execute custom actions on the page before extraction."""
    print("\n--- DynamicFetcher page_action ---")

    def scroll_and_click(page):
        """Scroll down and interact with the page."""
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(500)

    page = DynamicFetcher.fetch(
        "https://quotes.toscrape.com/js/",
        headless=True,
        page_action=scroll_and_click,
        network_idle=True,
    )
    all_text = page.get_all_text(separator=" ", strip=True)
    print(f"Page text length after interaction: {len(str(all_text))} chars")


def demo_dynamic_disable_resources():
    """Fetch faster by blocking fonts, images, and media."""
    print("\n--- DynamicFetcher disable_resources ---")
    page = DynamicFetcher.fetch(
        "https://books.toscrape.com/",
        headless=True,
        disable_resources=True,
        network_idle=True,
    )
    title = page.css("title::text").get()
    books = page.css("article.product_pod h3 a::attr(title)").getall()
    print(f"Title: {title}")
    print(f"Books loaded (no images/fonts): {len(books)}")


def demo_dynamic_blocked_domains():
    """Block specific domains (e.g., analytics, ads)."""
    print("\n--- DynamicFetcher blocked_domains ---")
    page = DynamicFetcher.fetch(
        "https://books.toscrape.com/",
        headless=True,
        blocked_domains={"google-analytics.com", "facebook.com", "doubleclick.net"},
        network_idle=True,
    )
    title = page.css("title::text").get()
    print(f"Page loaded with blocked domains: {title}")


def demo_stealthy_basic():
    """StealthyFetcher — bypass anti-bot protections."""
    print("\n--- StealthyFetcher basic ---")
    page = StealthyFetcher.fetch(
        "https://www.browserscan.net/bot-detection",
        headless=True,
        network_idle=True,
        block_webrtc=True,
        hide_canvas=True,
    )
    print(f"Status: {page.status}")
    title = page.css("title::text").get("")
    print(f"Title: {title}")
    body_text = page.get_all_text(strip=True)
    print(f"Body text length: {len(str(body_text))} chars")


def demo_stealthy_cloudflare():
    """StealthyFetcher with Cloudflare challenge solving."""
    print("\n--- StealthyFetcher Cloudflare bypass ---")
    page = StealthyFetcher.fetch(
        "https://www.nowsecure.nl/",
        headless=True,
        solve_cloudflare=True,
        network_idle=True,
    )
    print(f"Status: {page.status}")
    title = page.css("title::text").get("")
    print(f"Title: {title}")
    # Check if we got past Cloudflare
    body = page.get_all_text(strip=True)
    passed = "passed" in str(body).lower() or page.status == 200
    print(f"Cloudflare bypass: {'Success' if passed else 'Challenge page'}")


def demo_stealthy_real_chrome():
    """Use the real installed Google Chrome instead of Chromium."""
    print("\n--- StealthyFetcher real_chrome ---")
    try:
        page = StealthyFetcher.fetch(
            "https://httpbin.org/headers",
            headless=True,
            real_chrome=True,
            network_idle=True,
        )
        data = page.json()
        ua = data.get("headers", {}).get("User-Agent", "N/A")
        print(f"Real Chrome User-Agent: {ua[:80]}...")
    except Exception as e:
        print(f"Real Chrome not available: {e}")


def run():
    print("=" * 60)
    print("DEMO 3: Dynamic & Stealthy Fetching")
    print("=" * 60)

    demo_dynamic_basic()
    demo_dynamic_wait_selector()
    demo_dynamic_page_action()
    demo_dynamic_disable_resources()
    demo_dynamic_blocked_domains()
    demo_stealthy_basic()
    demo_stealthy_cloudflare()
    demo_stealthy_real_chrome()

    print("\n✓ Demo 3 complete.\n")


if __name__ == "__main__":
    run()

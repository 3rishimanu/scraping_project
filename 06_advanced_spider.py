"""
Demo 6: Advanced Spider Features
==================================
Covers: Multi-session routing (Fetcher + Stealthy), SessionManager,
        proxy rotation, streaming mode, custom start_requests,
        is_blocked detection, retry_blocked_request, pause/resume,
        dont_filter, and CrawlStats deep dive.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from scrapling.fetchers import (
    FetcherSession,
    ProxyRotator,
)
from scrapling.spiders import Spider, Response, Request


OUTPUT_DIR = Path(__file__).parent.parent / "output"


# ──────────────────────────────────────────────────────────────────────────
# Proxy Rotation Demo (standalone)
# ──────────────────────────────────────────────────────────────────────────

def demo_proxy_rotator():
    """Demonstrate ProxyRotator with cyclic strategy."""
    print("\n--- ProxyRotator ---")

    # Create a rotator (these are example proxies — they won't actually connect)
    proxies = [
        "http://proxy1.example.com:8080",
        "http://proxy2.example.com:8080",
        "http://user:pass@proxy3.example.com:8080",
    ]
    rotator = ProxyRotator(proxies)

    print(f"Total proxies: {len(rotator)}")
    print("Cyclic rotation order:")
    for i in range(6):
        p = rotator.get_proxy()
        print(f"  Request {i + 1}: {p}")

    # Custom random strategy
    import random

    def random_strategy(proxy_list, current_index):
        idx = random.randint(0, len(proxy_list) - 1)
        return proxy_list[idx], idx

    random_rotator = ProxyRotator(proxies, strategy=random_strategy)
    print("\nRandom rotation:")
    for i in range(4):
        print(f"  Request {i + 1}: {random_rotator.get_proxy()}")


# ──────────────────────────────────────────────────────────────────────────
# Multi-Session Spider
# ──────────────────────────────────────────────────────────────────────────

class MultiSessionSpider(Spider):
    """
    Demonstrates multi-session routing: uses a fast HTTP session by default
    and can route specific requests to different sessions.
    """

    name = "multi_session_spider"
    start_urls = ["https://quotes.toscrape.com/"]
    allowed_domains = {"quotes.toscrape.com"}
    concurrent_requests = 3
    download_delay = 0.5

    def configure_sessions(self, manager):
        """Set up multiple sessions with different configurations."""
        # Default session — fast HTTP fetcher
        manager.add(
            "http",
            FetcherSession(impersonate="chrome", timeout=20),
            default=True,
        )
        # Secondary session with different impersonation
        manager.add(
            "firefox",
            FetcherSession(impersonate="firefox", timeout=20),
        )

    async def parse(self, response: Response):
        for quote in response.css("div.quote"):
            text = quote.css("span.text::text").get("")
            author = quote.css("small.author::text").get("")
            tags = quote.css("a.tag::text").getall()

            yield {
                "text": str(text),
                "author": str(author),
                "tags": [str(t) for t in tags],
                "source_url": response.url,
            }

            # Route author pages through the "firefox" session
            author_link = quote.css("a[href*='/author/']::attr(href)").get()
            if author_link:
                yield response.follow(
                    author_link,
                    sid="firefox",  # Route to firefox session
                    callback=self.parse_author,
                    meta={"author_name": str(author)},
                )

        # Pagination stays on default session
        next_link = response.css("li.next a::attr(href)").get()
        if next_link:
            yield response.follow(next_link, callback=self.parse)

    async def parse_author(self, response: Response):
        born_date = response.css(".author-born-date::text").get("")
        yield {
            "type": "author_profile",
            "name": response.meta.get("author_name", ""),
            "born_date": str(born_date),
            "url": response.url,
        }


# ──────────────────────────────────────────────────────────────────────────
# Spider with Block Detection & Custom Start Requests
# ──────────────────────────────────────────────────────────────────────────

class ResilientSpider(Spider):
    """
    Demonstrates custom start_requests, is_blocked detection,
    retry_blocked_request, dont_filter, and error handling.
    """

    name = "resilient_spider"
    allowed_domains = {"quotes.toscrape.com"}
    concurrent_requests = 2
    max_blocked_retries = 2

    async def start_requests(self):
        """Generate start requests programmatically instead of using start_urls."""
        urls = [
            f"https://quotes.toscrape.com/page/{i}/"
            for i in range(1, 4)  # Pages 1-3
        ]
        for url in urls:
            yield Request(url, callback=self.parse, meta={"attempt": 1})

    async def is_blocked(self, response: Response) -> bool:
        """Custom block detection logic."""
        # Default checks status codes (401, 403, 429, etc.)
        if response.status in (401, 403, 429, 500, 502, 503):
            return True
        # Custom: check for CAPTCHA or empty content
        body_text = response.get_all_text(strip=True)
        if "captcha" in str(body_text).lower():
            return True
        return False

    async def retry_blocked_request(
        self, request: Request, response: Response
    ) -> Request:
        """Modify the request before retrying after being blocked."""
        self.logger.warning(
            f"Blocked on {request.url} (status={response.status}), retrying..."
        )
        # Could switch session, add delay, change proxy, etc.
        return request

    async def on_error(self, request: Request, error: Exception):
        self.logger.error(f"Error on {request.url}: {error}")

    async def parse(self, response: Response):
        for quote in response.css("div.quote"):
            yield {
                "text": str(quote.css("span.text::text").get("")),
                "author": str(quote.css("small.author::text").get("")),
                "page": response.url,
            }

        # Use dont_filter to allow revisiting a URL (e.g., polling)
        # yield Request(response.url, dont_filter=True, callback=self.parse)


# ──────────────────────────────────────────────────────────────────────────
# Streaming Spider
# ──────────────────────────────────────────────────────────────────────────

class StreamingSpider(Spider):
    """Process items in real-time as they're scraped using stream()."""

    name = "streaming_spider"
    start_urls = ["https://quotes.toscrape.com/"]
    allowed_domains = {"quotes.toscrape.com"}
    concurrent_requests = 2

    async def parse(self, response: Response):
        for quote in response.css("div.quote"):
            yield {
                "text": str(quote.css("span.text::text").get("")),
                "author": str(quote.css("small.author::text").get("")),
            }

        next_link = response.css("li.next a::attr(href)").get()
        if next_link:
            yield response.follow(next_link, callback=self.parse)


async def demo_streaming():
    """Stream items as they arrive instead of waiting for the full crawl."""
    print("\n--- Streaming mode ---")
    spider = StreamingSpider()
    count = 0
    async for item in spider.stream():
        count += 1
        if count <= 5:
            print(f"  [{count}] {item['author']}: {item['text'][:50]}...")
        if count >= 20:
            spider.pause()  # Stop after 20 items
            break

    print(f"  ... streamed {count} items total")
    print(f"  Items scraped: {spider.stats.items_scraped}")


def run():
    print("=" * 60)
    print("DEMO 6: Advanced Spider Features")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Proxy rotator demo
    demo_proxy_rotator()

    # Multi-session spider
    print("\n--- MultiSessionSpider ---")
    spider = MultiSessionSpider()
    result = spider.start()
    print(f"Items scraped: {result.stats.items_scraped}")
    print(f"Session request counts: {result.stats.sessions_requests_count}")
    result.items.to_json(str(OUTPUT_DIR / "multi_session.json"), indent=True)

    # Resilient spider with custom start_requests
    print("\n--- ResilientSpider ---")
    spider = ResilientSpider()
    result = spider.start()
    print(f"Items scraped: {result.stats.items_scraped}")
    print(f"Blocked retries: {result.stats.blocked_requests_count}")
    print(f"Failed requests: {result.stats.failed_requests_count}")

    # Deep stats dive
    print("\n--- CrawlStats breakdown ---")
    stats = result.stats
    print(f"  Requests/sec       : {stats.requests_per_second:.2f}")
    print(f"  Response bytes     : {stats.response_bytes:,}")
    print(f"  Status distribution: {stats.response_status_count}")
    print(f"  Domain bytes       : {stats.domains_response_bytes}")

    # Streaming demo
    asyncio.run(demo_streaming())

    print("\n✓ Demo 6 complete.\n")


if __name__ == "__main__":
    run()

"""
Demo 5: Spider Framework — Full Crawl
=======================================
Covers: Spider class, start_urls, parse callbacks, response.follow,
        pagination, meta passing, priority, allowed_domains,
        on_start/on_close hooks, on_scraped_item filtering,
        CrawlResult, stats, and JSON/JSONL export.
"""

from __future__ import annotations

import json
from pathlib import Path

from scrapling.spiders import Spider, Response, Request


OUTPUT_DIR = Path(__file__).parent.parent / "output"


class BookSpider(Spider):
    """
    Crawls books.toscrape.com — scrapes all books across paginated pages,
    follows each book link to extract detailed info, and exports results.
    """

    name = "book_spider"
    start_urls = ["https://books.toscrape.com/"]
    allowed_domains = {"books.toscrape.com"}

    # Throttle settings
    concurrent_requests = 4
    concurrent_requests_per_domain = 2
    download_delay = 0.5

    async def on_start(self, resuming: bool = False):
        if resuming:
            self.logger.info("Resuming previous crawl...")
        else:
            self.logger.info("Starting fresh crawl of books.toscrape.com")

    async def on_close(self):
        self.logger.info(
            f"Crawl finished — {self.stats.items_scraped} items scraped"
        )

    async def on_scraped_item(self, item: dict) -> dict | None:
        """Filter out books without a price."""
        if not item.get("price"):
            self.logger.warning(f"Dropping item without price: {item.get('title')}")
            return None  # Drop the item
        return item

    async def parse(self, response: Response):
        """Parse the listing page — extract book links and follow pagination."""
        self.logger.info(f"Parsing listing: {response.url}")

        for book in response.css("article.product_pod"):
            title = book.css("h3 a::attr(title)").get("")
            link = book.css("h3 a::attr(href)").get("")
            price = book.css(".price_color::text").re_first(r"[\d\.]+")
            rating = book.css("p.star-rating::attr(class)").get("").replace(
                "star-rating ", ""
            )

            if link:
                yield response.follow(
                    link,
                    callback=self.parse_book_detail,
                    priority=10,  # Detail pages have higher priority
                    meta={
                        "listing_title": str(title),
                        "listing_price": str(price),
                        "rating": str(rating),
                    },
                )

        # Follow pagination — lower priority so detail pages process first
        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(
                next_page,
                callback=self.parse,
                priority=0,
            )

    async def parse_book_detail(self, response: Response):
        """Parse individual book detail page."""
        title = response.css("h1::text").get("")
        price = response.css("p.price_color::text").re_first(r"[\d\.]+")
        stock_text = response.css("p.instock.availability::text").getall()
        stock = " ".join(str(s).strip() for s in stock_text if str(s).strip())
        description = response.css("#product_description ~ p::text").get("")
        upc = response.css("td::text").get("")
        category = response.css("ul.breadcrumb li:nth-child(3) a::text").get("")

        # Table data
        table_data = {}
        for row in response.css("table.table-striped tr"):
            key = row.css("th::text").get("")
            val = row.css("td::text").get("")
            if key and val:
                table_data[str(key)] = str(val)

        yield {
            "title": str(title),
            "price": str(price),
            "rating": response.meta.get("rating", ""),
            "stock": stock,
            "category": str(category),
            "upc": table_data.get("UPC", ""),
            "description": str(description)[:200],
            "url": response.url,
            "product_type": table_data.get("Product Type", ""),
            "tax": table_data.get("Tax", ""),
            "num_reviews": table_data.get("Number of reviews", "0"),
        }


class QuoteSpider(Spider):
    """Simpler spider — scrapes quotes.toscrape.com with tag extraction."""

    name = "quote_spider"
    start_urls = ["https://quotes.toscrape.com/"]
    allowed_domains = {"quotes.toscrape.com"}
    concurrent_requests = 2
    download_delay = 0.3

    async def parse(self, response: Response):
        for quote in response.css("div.quote"):
            text = quote.css("span.text::text").get("")
            author = quote.css("small.author::text").get("")
            tags = quote.css("a.tag::text").getall()

            yield {
                "text": str(text),
                "author": str(author),
                "tags": [str(t) for t in tags],
            }

            # Follow author page
            author_link = quote.css("a[href*='/author/']::attr(href)").get()
            if author_link:
                yield response.follow(
                    author_link,
                    callback=self.parse_author,
                    meta={"author_name": str(author)},
                    priority=5,
                )

        # Pagination
        next_link = response.css("li.next a::attr(href)").get()
        if next_link:
            yield response.follow(next_link, callback=self.parse)

    async def parse_author(self, response: Response):
        born_date = response.css(".author-born-date::text").get("")
        born_location = response.css(".author-born-location::text").get("")
        bio = response.css(".author-description::text").get("")

        yield {
            "type": "author",
            "name": response.meta.get("author_name", ""),
            "born_date": str(born_date),
            "born_location": str(born_location),
            "bio": str(bio).strip()[:200],
        }


def run():
    print("=" * 60)
    print("DEMO 5: Spider Framework — Full Crawl")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ── Run the Quote Spider (smaller, faster) ──
    print("\n--- QuoteSpider ---")
    quote_spider = QuoteSpider()
    result = quote_spider.start()

    print(f"\nCrawl completed: {result.completed}")
    print(f"Total requests   : {result.stats.requests_count}")
    print(f"Failed requests  : {result.stats.failed_requests_count}")
    print(f"Items scraped    : {result.stats.items_scraped}")
    print(f"Items dropped    : {result.stats.items_dropped}")
    print(f"Elapsed seconds  : {result.stats.elapsed_seconds:.1f}")
    print(f"Requests/second  : {result.stats.requests_per_second:.2f}")
    print(f"Response bytes   : {result.stats.response_bytes:,}")
    print(f"Status codes     : {result.stats.response_status_count}")

    # Export
    quotes_json = OUTPUT_DIR / "quotes.json"
    quotes_jsonl = OUTPUT_DIR / "quotes.jsonl"
    result.items.to_json(str(quotes_json), indent=True)
    result.items.to_jsonl(str(quotes_jsonl))
    print(f"\nExported to: {quotes_json}")
    print(f"Exported to: {quotes_jsonl}")

    # Show sample items
    quotes_only = [i for i in result.items if "text" in i and "author" in i and "type" not in i]
    authors_only = [i for i in result.items if i.get("type") == "author"]
    print(f"\nQuotes: {len(quotes_only)}, Authors: {len(authors_only)}")

    if quotes_only:
        sample = quotes_only[0]
        print(f"\nSample quote:")
        print(f"  Text  : {sample['text'][:70]}...")
        print(f"  Author: {sample['author']}")
        print(f"  Tags  : {sample['tags']}")

    if authors_only:
        sample = authors_only[0]
        print(f"\nSample author:")
        print(f"  Name    : {sample['name']}")
        print(f"  Born    : {sample['born_date']} {sample['born_location']}")

    # ── Run the Book Spider (limited to first 2 pages for demo) ──
    print("\n\n--- BookSpider (limited run) ---")
    # We'll use a smaller version for the demo
    BookSpider.start_urls = [
        "https://books.toscrape.com/catalogue/page-1.html"
    ]
    book_spider = BookSpider()
    result = book_spider.start()

    print(f"\nBooks scraped: {result.stats.items_scraped}")
    books_json = OUTPUT_DIR / "books.json"
    result.items.to_json(str(books_json), indent=True)
    print(f"Exported to: {books_json}")

    if result.items:
        sample = result.items[0]
        print(f"\nSample book:")
        print(f"  Title   : {sample.get('title')}")
        print(f"  Price   : £{sample.get('price')}")
        print(f"  Rating  : {sample.get('rating')}")
        print(f"  Category: {sample.get('category')}")
        print(f"  UPC     : {sample.get('upc')}")

    print("\n✓ Demo 5 complete.\n")


if __name__ == "__main__":
    run()

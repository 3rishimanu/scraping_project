"""
Demo 2: Parsing & Selectors
============================
Covers: CSS selectors (::text, ::attr), XPath, find_all (tag, attrs, regex,
        lambda filters), find_by_text, find_by_regex, find_similar,
        DOM navigation (parent, children, siblings, next, previous),
        TextHandler, regex extraction, selector generation, and prettify.
"""

from __future__ import annotations

import re

from scrapling.fetchers import Fetcher


def demo_css_selectors():
    """CSS selectors with pseudo-elements."""
    print("\n--- CSS selectors ---")
    page = Fetcher.get("https://books.toscrape.com/")

    # Text extraction with ::text
    title = page.css("title::text").get()
    print(f"Page title: {title}")

    # Multiple results
    book_titles = page.css("article.product_pod h3 a::attr(title)").getall()
    print(f"Found {len(book_titles)} books, first 5:")
    for t in book_titles[:5]:
        print(f"  - {t}")

    # Attribute extraction with ::attr()
    first_link = page.css("article.product_pod h3 a::attr(href)").get()
    print(f"First book link: {first_link}")

    # Chained CSS on sub-elements
    products = page.css("article.product_pod")
    print(f"\nFirst product breakdown:")
    first = products[0]
    print(f"  Title: {first.css('h3 a::attr(title)').get()}")
    print(f"  Price: {first.css('.price_color::text').get()}")
    stock_texts = first.css(".instock.availability::text").getall()
    stock = " ".join(str(s).strip() for s in stock_texts).strip()
    print(f"  Stock: {stock}")


def demo_xpath_selectors():
    """XPath selectors with variables."""
    print("\n--- XPath selectors ---")
    page = Fetcher.get("https://quotes.toscrape.com/")

    # Basic XPath
    first_quote = page.xpath('//span[@class="text"]//text()').get()
    print(f"First quote: {first_quote[:60]}...")

    # All authors
    authors = page.xpath('//small[@class="author"]//text()').getall()
    unique_authors = list(dict.fromkeys(str(a) for a in authors))
    print(f"Authors on page: {', '.join(unique_authors)}")

    # XPath with attribute contains
    tag_links = page.xpath('//a[contains(@class, "tag")]/@href').getall()
    print(f"Tag links found: {len(tag_links)}")


def demo_find_all():
    """BeautifulSoup-style find_all with various filter types."""
    print("\n--- find_all ---")
    page = Fetcher.get("https://quotes.toscrape.com/")

    # By tag name
    all_spans = page.find_all("span")
    print(f"All <span> elements: {all_spans.length}")

    # By tag + class attribute
    quotes = page.find_all("div", class_="quote")
    print(f"Quote divs: {quotes.length}")

    # By dict attribute filter
    text_spans = page.find_all("span", {"class": "text"})
    print(f"Text spans: {text_spans.length}")

    # Attribute contains (*=)
    author_links = page.find_all({"href*": "/author/"})
    print(f"Author links (href contains /author/): {author_links.length}")

    # Multiple tag names
    mixed = page.find_all(["span", "small"], {"class": "author"})
    print(f"Author <span>/<small> elements: {mixed.length}")

    # Lambda filter — elements with more than 2 children
    complex_els = page.find_all(
        lambda el: len(el.children) > 2
    )
    print(f"Elements with >2 children: {complex_els.length}")

    # Regex filter on content
    numbered = page.find_all("span", re.compile(r"\d+"))
    print(f"Spans matching digits regex: {numbered.length}")

    # Combined: tag + attrs + lambda
    filtered = page.find_all(
        "div",
        {"class": "quote"},
        lambda el: "world" in el.css(".text::text").get("").lower(),
    )
    print(f"Quotes containing 'world': {filtered.length}")


def demo_find_by_text():
    """Text-based element searching."""
    print("\n--- find_by_text ---")
    page = Fetcher.get("https://books.toscrape.com/")

    # Exact text match
    el = page.find_by_text("Books to Scrape", first_match=True)
    if el:
        print(f"Found element by exact text: <{el.tag}> → {el.text.strip()[:50]}")

    # Partial match
    results = page.find_by_text("price", partial=True, first_match=False)
    print(f"Elements containing 'price': {results.length if hasattr(results, 'length') else 1}")

    # Case-sensitive partial match
    results_cs = page.find_by_text("Books", partial=True, case_sensitive=True, first_match=False)
    print(f"Case-sensitive 'Books' matches: {results_cs.length if hasattr(results_cs, 'length') else 1}")


def demo_find_by_regex():
    """Regex-based element searching."""
    print("\n--- find_by_regex ---")
    page = Fetcher.get("https://books.toscrape.com/")

    # Find elements with price patterns
    price_el = page.find_by_regex(r"£[\d\.]+", first_match=True)
    if price_el:
        print(f"First price element: {price_el.text.strip()}")

    # All numeric content
    all_numeric = page.find_by_regex(r"[\d\.]+", first_match=False)
    print(f"Elements with numeric content: {all_numeric.length if hasattr(all_numeric, 'length') else 1}")


def demo_find_similar():
    """Finding structurally similar elements."""
    print("\n--- find_similar ---")
    page = Fetcher.get("https://books.toscrape.com/")

    # Get the first product, then find all similar products
    first_product = page.css("article.product_pod").first
    if first_product:
        similar = first_product.find_similar(ignore_attributes=["href", "src", "title"])
        print(f"First product tag: <{first_product.tag}>")
        print(f"Similar elements found: {similar.length}")


def demo_dom_navigation():
    """Navigating the DOM tree — parent, children, siblings, etc."""
    print("\n--- DOM navigation ---")
    page = Fetcher.get("https://quotes.toscrape.com/")

    quote = page.css("div.quote").first

    # Parent
    parent = quote.parent
    print(f"Quote parent tag: <{parent.tag}>")

    # Children
    children = quote.children
    print(f"Quote direct children: {children.length}")
    for ch in children:
        print(f"  <{ch.tag}> class={ch.attrib.get('class', 'N/A')}")

    # Siblings
    siblings = quote.siblings
    print(f"Quote siblings: {siblings.length}")

    # Next / Previous
    nxt = quote.next
    if nxt:
        print(f"Next sibling tag: <{nxt.tag}>")
    prev = quote.previous
    if prev:
        print(f"Previous sibling tag: <{prev.tag}>")

    # Path from root
    path_tags = [el.tag for el in quote.path]
    print(f"Path from root: {' > '.join(path_tags)}")

    # All descendants
    descendants = quote.below_elements
    print(f"Total descendant elements: {descendants.length}")


def demo_regex_extraction():
    """Regex extraction from elements and TextHandler."""
    print("\n--- Regex extraction ---")
    page = Fetcher.get("https://books.toscrape.com/")

    # Extract prices using re_first on a Selectors list
    price = page.css(".price_color::text").re_first(r"[\d\.]+")
    print(f"First price (regex): £{price}")

    # Extract all prices
    all_prices = page.css(".price_color::text").re(r"[\d\.]+")
    print(f"All prices: {[str(p) for p in all_prices[:5]]}...")

    # Extract from href attributes
    book_ids = page.css("article.product_pod h3 a::attr(href)").re(
        r"catalogue/(.*)/index\.html"
    )
    print(f"Book slugs: {[str(b) for b in book_ids[:3]]}...")


def demo_text_handler():
    """TextHandler string methods."""
    print("\n--- TextHandler ---")
    page = Fetcher.get("https://books.toscrape.com/")

    raw_text = page.css(".instock.availability::text").get()
    print(f"Raw text: '{raw_text}'")
    print(f"Stripped:  '{raw_text.strip()}'")
    print(f"Upper:     '{raw_text.strip().upper()}'")
    print(f"Clean:     '{raw_text.clean()}'")

    # TextHandler.json() — if the element contains JSON
    # (demonstration with httpbin)
    json_page = Fetcher.get("https://httpbin.org/json")
    parsed = json_page.json()
    print(f"JSON parse: slideshow title = {parsed.get('slideshow', {}).get('title')}")


def demo_selector_generation():
    """Auto-generating CSS and XPath selectors for elements."""
    print("\n--- Selector generation ---")
    page = Fetcher.get("https://quotes.toscrape.com/")

    author_el = page.find_all({"href*": "/author/"}).first
    if author_el:
        print(f"Element: <{author_el.tag}> → {author_el.text.strip()}")
        print(f"CSS selector      : {author_el.generate_css_selector}")
        print(f"Full CSS selector  : {author_el.generate_full_css_selector}")
        print(f"XPath selector     : {author_el.generate_xpath_selector}")
        print(f"Full XPath selector: {author_el.generate_full_xpath_selector}")


def demo_attributes_handler():
    """Working with element attributes."""
    print("\n--- AttributesHandler ---")
    page = Fetcher.get("https://books.toscrape.com/")

    img = page.css("article.product_pod img").first
    if img:
        print(f"All attributes: {dict(img.attrib)}")
        print(f"src  : {img.attrib.get('src')}")
        print(f"alt  : {img.attrib.get('alt')}")
        print(f"class: {img.attrib.get('class')}")

        # Bracket access
        print(f"img['src']: {img['src']}")

        # Contains check
        print(f"'src' in attrib: {'src' in img.attrib}")
        print(f"'data-id' in attrib: {'data-id' in img.attrib}")


def demo_get_all_text():
    """Extracting all text content from an element tree."""
    print("\n--- get_all_text ---")
    page = Fetcher.get("https://quotes.toscrape.com/")

    quote = page.css("div.quote").first
    full_text = quote.get_all_text(separator=" | ", strip=True)
    print(f"Quote full text: {str(full_text)[:120]}...")


def demo_prettify():
    """Pretty-printing HTML."""
    print("\n--- prettify ---")
    page = Fetcher.get("https://quotes.toscrape.com/")

    tag_el = page.css("div.tags").first
    if tag_el:
        pretty = tag_el.prettify()
        print(f"Prettified HTML (first 300 chars):\n{str(pretty)[:300]}")


def run():
    print("=" * 60)
    print("DEMO 2: Parsing & Selectors")
    print("=" * 60)

    demo_css_selectors()
    demo_xpath_selectors()
    demo_find_all()
    demo_find_by_text()
    demo_find_by_regex()
    demo_find_similar()
    demo_dom_navigation()
    demo_regex_extraction()
    demo_text_handler()
    demo_selector_generation()
    demo_attributes_handler()
    demo_get_all_text()
    demo_prettify()

    print("\n✓ Demo 2 complete.\n")


if __name__ == "__main__":
    run()

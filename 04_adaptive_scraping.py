"""
Demo 4: Adaptive Scraping (Smart Element Tracking)
====================================================
Covers: Saving element fingerprints, retrieving them after page changes,
        relocating elements using similarity matching, auto_save / adaptive
        flags on CSS/XPath, and the Selector class standalone usage.
"""

from __future__ import annotations

from scrapling import Selector
from scrapling.fetchers import Fetcher


# ── Simulated HTML snapshots to demonstrate adaptation ──────────────────
HTML_V1 = """
<html><body>
  <div class="product-list">
    <div id="p1" class="product" data-sku="A001">
      <h3 class="title">Wireless Mouse</h3>
      <span class="price">$29.99</span>
      <p class="desc">Ergonomic wireless mouse with USB receiver</p>
    </div>
    <div id="p2" class="product" data-sku="A002">
      <h3 class="title">Mechanical Keyboard</h3>
      <span class="price">$89.99</span>
      <p class="desc">Cherry MX Blue switches, RGB backlit</p>
    </div>
    <div id="p3" class="product" data-sku="A003">
      <h3 class="title">USB-C Hub</h3>
      <span class="price">$45.00</span>
      <p class="desc">7-in-1 hub with HDMI, SD card reader</p>
    </div>
  </div>
</body></html>
"""

# Simulated redesign: IDs removed, classes renamed, structure changed
HTML_V2 = """
<html><body>
  <section class="items-grid">
    <article class="item-card" data-product="A001">
      <h2 class="item-name">Wireless Mouse</h2>
      <div class="pricing"><strong>$29.99</strong></div>
      <p class="item-description">Ergonomic wireless mouse with USB receiver</p>
    </article>
    <article class="item-card" data-product="A002">
      <h2 class="item-name">Mechanical Keyboard</h2>
      <div class="pricing"><strong>$89.99</strong></div>
      <p class="item-description">Cherry MX Blue switches, RGB backlit</p>
    </article>
    <article class="item-card" data-product="A003">
      <h2 class="item-name">USB-C Hub</h2>
      <div class="pricing"><strong>$49.00</strong></div>
      <p class="item-description">7-in-1 hub with HDMI and SD card reader</p>
    </article>
    <article class="item-card" data-product="A004">
      <h2 class="item-name">Webcam HD</h2>
      <div class="pricing"><strong>$59.99</strong></div>
      <p class="item-description">1080p webcam with built-in microphone</p>
    </article>
  </section>
</body></html>
"""


def demo_selector_standalone():
    """Using the Selector class directly with raw HTML."""
    print("\n--- Selector standalone ---")
    page = Selector(HTML_V1, url="https://fake-shop.example.com")

    products = page.css("div.product")
    print(f"Products found: {products.length}")

    for p in products:
        title = p.css("h3.title::text").get()
        price = p.css("span.price::text").get()
        sku = p["data-sku"]
        print(f"  {sku}: {title} — {price}")


def demo_adaptive_auto_save():
    """auto_save=True — automatically fingerprint elements for later retrieval."""
    print("\n--- Adaptive auto_save ---")

    # Step 1: Parse the original page and save element fingerprints
    page_v1 = Selector(HTML_V1, url="https://fake-shop.example.com", adaptive=True)

    # auto_save stores the first matched element's fingerprint
    products_v1 = page_v1.css("#p1", auto_save=True)
    print(f"V1 — Saved element '#p1': {products_v1.first.css('h3::text').get()}")

    # Also save by XPath
    price_v1 = page_v1.xpath('//span[@class="price"]', auto_save=True)
    print(f"V1 — Saved price element: {price_v1.first.text}")

    # Step 2: The website redesigns — parse the new HTML
    page_v2 = Selector(HTML_V2, url="https://fake-shop.example.com", adaptive=True)

    # adaptive=True — relocate the element using its fingerprint
    relocated = page_v2.css("#p1", adaptive=True)
    if relocated.length > 0:
        print(f"V2 — Relocated '#p1' → <{relocated.first.tag}> : "
              f"{relocated.first.css('h2::text, h3::text').get()}")
    else:
        print("V2 — Element not found via adaptive (structure too different)")


def demo_manual_save_retrieve_relocate():
    """Manual three-step process: save → retrieve → relocate."""
    print("\n--- Manual save/retrieve/relocate ---")

    # Step 1: Save
    page_v1 = Selector(HTML_V1, url="https://fake-shop.example.com", adaptive=True)
    keyboard_el = page_v1.find_by_text("Mechanical Keyboard", first_match=True)
    if keyboard_el:
        page_v1.save(keyboard_el, "keyboard_element")
        print(f"Saved 'keyboard_element': <{keyboard_el.tag}> → {keyboard_el.text}")

    # Step 2: Retrieve stored fingerprint
    stored = page_v1.retrieve("keyboard_element")
    if stored:
        print(f"Retrieved fingerprint keys: {list(stored.keys())}")

    # Step 3: Relocate on the redesigned page
    page_v2 = Selector(HTML_V2, url="https://fake-shop.example.com", adaptive=True)
    if stored:
        relocated = page_v2.relocate(stored, selector_type=True)
        if relocated.length > 0:
            found = relocated.first
            print(f"Relocated on V2: <{found.tag}> → {found.text.strip()}")
        else:
            print("Could not relocate element on V2")


def demo_adaptive_with_identifier():
    """Using custom identifiers for adaptive tracking."""
    print("\n--- Adaptive with custom identifiers ---")

    page = Selector(HTML_V1, url="https://fake-shop.example.com", adaptive=True)

    # Save with custom identifier
    page.css(".product .price", auto_save=True, identifier="all_prices")
    print("Saved with identifier 'all_prices'")

    # Later retrieval
    page_v2 = Selector(HTML_V2, url="https://fake-shop.example.com", adaptive=True)
    relocated = page_v2.css(".product .price", adaptive=True, identifier="all_prices")
    if relocated.length > 0:
        print(f"Relocated price: {relocated.first.text}")
    else:
        print("Relocated via similarity (structure changed significantly)")


def demo_adaptive_live():
    """Adaptive scraping on a real website using Fetcher with selector_config."""
    print("\n--- Adaptive on live site ---")

    # Enable adaptive via selector_config on the request
    adaptive_cfg = {"adaptive": True}

    page = Fetcher.get(
        "https://quotes.toscrape.com/",
        selector_config=adaptive_cfg,
    )

    # Save the first quote element
    first_quote = page.css("div.quote", auto_save=True, identifier="quote_block")
    if first_quote.first:
        text = first_quote.first.css("span.text::text").get("")
        print(f"Saved quote: {str(text)[:60]}...")

    # Retrieve the stored fingerprint
    stored = page.retrieve("quote_block")
    if stored:
        print(f"Stored fingerprint has {len(stored)} properties")

    # Re-fetch and use adaptive mode
    page2 = Fetcher.get(
        "https://quotes.toscrape.com/page/2/",
        selector_config=adaptive_cfg,
    )
    relocated = page2.css("div.quote", adaptive=True, identifier="quote_block")
    print(f"Adaptive match on page 2: {relocated.length} elements")


def demo_selector_generation_comparison():
    """Compare auto-generated selectors between page versions."""
    print("\n--- Auto-generated selectors ---")

    page_v1 = Selector(HTML_V1)
    el_v1 = page_v1.css("#p1").first
    if el_v1:
        print(f"V1 element CSS : {el_v1.generate_css_selector}")
        print(f"V1 element XPath: {el_v1.generate_xpath_selector}")

    page_v2 = Selector(HTML_V2)
    el_v2 = page_v2.css("article.item-card").first
    if el_v2:
        print(f"V2 element CSS : {el_v2.generate_css_selector}")
        print(f"V2 element XPath: {el_v2.generate_xpath_selector}")


def run():
    print("=" * 60)
    print("DEMO 4: Adaptive Scraping")
    print("=" * 60)

    demo_selector_standalone()
    demo_adaptive_auto_save()
    demo_manual_save_retrieve_relocate()
    demo_adaptive_with_identifier()
    demo_adaptive_live()
    demo_selector_generation_comparison()

    print("\n✓ Demo 4 complete.\n")


if __name__ == "__main__":
    run()

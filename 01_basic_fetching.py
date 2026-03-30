"""
Demo 1: Basic Fetching with Scrapling
======================================
Covers: Fetcher.get, Fetcher.post, HTTP methods, browser impersonation,
        response object, headers, cookies, and FetcherSession.
"""

from __future__ import annotations

from scrapling.fetchers import Fetcher, FetcherSession


def demo_simple_get():
    """Simplest possible fetch — grab a page and read its title."""
    print("\n--- Simple GET ---")
    page = Fetcher.get("https://books.toscrape.com/")
    print(f"Status : {page.status}")
    print(f"Title  : {page.css('title::text').get()}")
    print(f"URL    : {page.url}")
    print(f"Encoding: {page.encoding}")


def demo_get_with_params():
    """GET with query parameters and custom impersonation."""
    print("\n--- GET with params & impersonation ---")
    page = Fetcher.get(
        "https://httpbin.org/get",
        params={"q": "scrapling", "page": "1"},
        impersonate="firefox",
        timeout=15,
    )
    data = page.json()
    print(f"Requested URL: {data.get('url')}")
    print(f"User-Agent   : {data.get('headers', {}).get('User-Agent', '')[:80]}...")


def demo_post_form():
    """POST with form-encoded data."""
    print("\n--- POST (form data) ---")
    page = Fetcher.post(
        "https://httpbin.org/post",
        data={"username": "demo_user", "action": "login"},
        impersonate="chrome",
    )
    data = page.json()
    print(f"Form data received: {data.get('form')}")


def demo_post_json():
    """POST with JSON body."""
    print("\n--- POST (JSON body) ---")
    page = Fetcher.post(
        "https://httpbin.org/post",
        json={"items": ["book1", "book2"], "count": 2},
    )
    data = page.json()
    print(f"JSON data received: {data.get('json')}")


def demo_put_and_delete():
    """PUT and DELETE methods."""
    print("\n--- PUT ---")
    page = Fetcher.put(
        "https://httpbin.org/put",
        data={"status": "updated", "version": "2"},
    )
    print(f"PUT form: {page.json().get('form')}")

    print("\n--- DELETE ---")
    page = Fetcher.delete("https://httpbin.org/delete")
    print(f"DELETE origin: {page.json().get('origin')}")


def demo_custom_headers_and_cookies():
    """Custom headers and cookies."""
    print("\n--- Custom headers + cookies ---")
    page = Fetcher.get(
        "https://httpbin.org/headers",
        headers={"X-Custom-Header": "ScrapX-Demo"},
        cookies={"session_id": "abc123", "theme": "dark"},
    )
    headers = page.json().get("headers", {})
    print(f"Custom header: {headers.get('X-Custom-Header')}")
    print(f"Cookie header: {headers.get('Cookie')}")


def demo_session():
    """FetcherSession — persistent cookies & connection pooling across requests."""
    print("\n--- FetcherSession ---")
    with FetcherSession(impersonate="chrome", timeout=20) as session:
        # First request sets cookies
        page1 = session.get(
            "https://httpbin.org/cookies/set/session_token/xyz789"
        )

        # Second request should carry the cookie forward
        page2 = session.get("https://httpbin.org/cookies")
        cookies = page2.json().get("cookies", {})
        print(f"Persisted cookies: {cookies}")

        # POST within same session
        page3 = session.post(
            "https://httpbin.org/post",
            json={"from_session": True},
        )
        print(f"Session POST result: {page3.json().get('json')}")


def demo_response_metadata():
    """Inspecting the full Response object."""
    print("\n--- Response metadata ---")
    page = Fetcher.get("https://books.toscrape.com/")
    print(f"Status      : {page.status}")
    print(f"Reason      : {page.reason}")
    print(f"Content-Type: {page.headers.get('Content-Type', 'N/A')}")
    print(f"Body length : {len(page.body)} bytes")
    print(f"History     : {page.history}")


def run():
    print("=" * 60)
    print("DEMO 1: Basic Fetching")
    print("=" * 60)

    demo_simple_get()
    demo_get_with_params()
    demo_post_form()
    demo_post_json()
    demo_put_and_delete()
    demo_custom_headers_and_cookies()
    demo_session()
    demo_response_metadata()

    print("\n✓ Demo 1 complete.\n")


if __name__ == "__main__":
    run()

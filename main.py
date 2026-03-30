"""
ScrapX — End-to-End Scrapling Demo Suite
==========================================

Run all demos or pick specific ones:

    python -m scrapx.main                  # Run all demos
    python -m scrapx.main 1               # Basic fetching
    python -m scrapx.main 2               # Parsing & selectors
    python -m scrapx.main 3               # Dynamic & stealthy fetching
    python -m scrapx.main 4               # Adaptive scraping
    python -m scrapx.main 5               # Spider crawl
    python -m scrapx.main 6               # Advanced spider features
    python -m scrapx.main 1 2 4           # Run specific demos
"""

from __future__ import annotations

import sys
import time
import traceback


DEMOS = {
    "1": ("Basic Fetching", "scrapx.01_basic_fetching"),
    "2": ("Parsing & Selectors", "scrapx.02_parsing_selectors"),
    "3": ("Dynamic & Stealthy Fetching", "scrapx.03_dynamic_fetching"),
    "4": ("Adaptive Scraping", "scrapx.04_adaptive_scraping"),
    "5": ("Spider Crawl", "scrapx.05_spider_crawl"),
    "6": ("Advanced Spider Features", "scrapx.06_advanced_spider"),
}


def run_demo(number: str) -> bool:
    """Import and run a single demo module. Returns True on success."""
    if number not in DEMOS:
        print(f"Unknown demo: {number}. Choose from: {', '.join(DEMOS.keys())}")
        return False

    title, module_path = DEMOS[number]
    print(f"\n{'#' * 64}")
    print(f"# RUNNING DEMO {number}: {title}")
    print(f"{'#' * 64}")

    try:
        import importlib
        mod = importlib.import_module(module_path)
        start = time.perf_counter()
        mod.run()
        elapsed = time.perf_counter() - start
        print(f"[Demo {number} completed in {elapsed:.1f}s]")
        return True
    except Exception:
        traceback.print_exc()
        print(f"\n✗ Demo {number} failed (see traceback above)")
        return False


def main():
    selected = sys.argv[1:] if len(sys.argv) > 1 else list(DEMOS.keys())

    print("=" * 64)
    print("  ScrapX — End-to-End Scrapling Demonstration Suite")
    print("=" * 64)
    print(f"\nDemos to run: {', '.join(selected)}")
    print(f"Available: {', '.join(f'{k}={v[0]}' for k, v in DEMOS.items())}\n")

    results = {}
    total_start = time.perf_counter()

    for num in selected:
        results[num] = run_demo(num)

    total_elapsed = time.perf_counter() - total_start

    # Summary
    print("\n" + "=" * 64)
    print("  SUMMARY")
    print("=" * 64)
    for num, success in results.items():
        status = "PASS" if success else "FAIL"
        title = DEMOS.get(num, ("Unknown",))[0]
        print(f"  Demo {num}: {title:<35s} [{status}]")

    passed = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"\n  {passed}/{total} demos passed in {total_elapsed:.1f}s")
    print("=" * 64)


if __name__ == "__main__":
    main()

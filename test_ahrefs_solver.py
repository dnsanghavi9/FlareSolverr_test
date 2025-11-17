#!/usr/bin/env python3
"""
Simple test script for Ahrefs Turnstile Solver
"""

import logging
from ahrefs_turnstile_solver import AhrefsTurnstileSolver

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)

def test_ahrefs_traffic_checker():
    """Test the Ahrefs traffic checker with Turnstile captcha"""

    # Example URL - you can modify this
    test_url = "https://ahrefs.com/traffic-checker/?input=yep.com&mode=subdomains"

    print("="*80)
    print("Ahrefs Turnstile Solver - Test")
    print("="*80)
    print(f"\nTarget URL: {test_url}")
    print("\nThis will:")
    print("  1. Open Chrome browser")
    print("  2. Navigate to Ahrefs")
    print("  3. Attempt to solve Turnstile captcha")
    print("  4. Wait for results")
    print("  5. Save screenshot and HTML")
    print("\n" + "="*80 + "\n")

    # Create solver instance
    # Set headless=False to see what's happening
    solver = AhrefsTurnstileSolver(headless=False)

    try:
        # Run the solver
        data = solver.solve_and_extract(
            url=test_url,
            wait_after_captcha=15  # Wait 15 seconds after clicking captcha
        )

        # Display results
        print("\n" + "="*80)
        print("RESULTS")
        print("="*80)
        print(f"\nFinal URL: {data['url']}")
        print(f"Page Title: {data['title']}")
        print(f"\nScreenshot saved: {data.get('screenshot')}")
        print(f"HTML saved: {data.get('html_file')}")

        if 'traffic_data' in data and data['traffic_data']:
            print(f"\nTraffic data extracted ({len(data['traffic_data'])} items):")
            for i, item in enumerate(data['traffic_data'][:10], 1):
                print(f"  {i}. {item}")
        else:
            print("\nNo traffic data extracted (check screenshot/HTML)")

        print(f"\nCookies received: {len(data.get('cookies', []))}")

        # Check page content for success indicators
        page_html = data.get('page_html', '').lower()
        if 'traffic' in page_html or 'visits' in page_html:
            print("\n✓ Page appears to contain traffic data!")
        elif 'captcha' in page_html or 'challenge' in page_html:
            print("\n⚠ Page still shows captcha/challenge")
        else:
            print("\n? Unable to determine page state - check files")

        print("="*80)

        # Keep browser open for inspection
        input("\nPress Enter to close the browser...")

    except Exception as e:
        logging.error(f"Test failed: {e}", exc_info=True)
        input("\nPress Enter to close...")
    finally:
        solver.close()


if __name__ == '__main__':
    test_ahrefs_traffic_checker()

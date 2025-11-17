#!/usr/bin/env python3
"""
Diagnostic script to debug Ahrefs API capture issues.
This will show all network requests and save a screenshot.
"""

import requests
import json
import base64
import os
from datetime import datetime

FLARESOLVERR_URL = "http://localhost:8191/v1"
AHREFS_URL = "https://ahrefs.com/traffic-checker/?input=yep.com&mode=subdomains"


def diagnose_ahrefs_capture():
    """
    Run a diagnostic test with screenshot and extended timeout
    """
    payload = {
        "cmd": "request.get",
        "url": AHREFS_URL,
        "maxTimeout": 120000,  # 2 minutes
        "returnOnlyCookies": False,
        "returnScreenshot": True,  # Get screenshot to see what's on the page
    }

    print("=" * 80)
    print("Ahrefs Capture Diagnostic Tool")
    print("=" * 80)
    print(f"\n[*] Target URL: {AHREFS_URL}")
    print(f"[*] Sending request to FlareSolverr...")
    print(f"[*] This will take some time (up to 2 minutes)...\n")

    try:
        response = requests.post(FLARESOLVERR_URL, json=payload, timeout=150)
        response.raise_for_status()

        result = response.json()

        if result.get("status") == "ok":
            print(f"[✓] Request completed successfully!")
            print(f"[✓] Message: {result.get('message')}")

            solution = result.get('solution', {})

            # Save screenshot
            if 'screenshot' in solution:
                screenshot_data = solution['screenshot']
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                screenshot_path = f"diagnostic_screenshot_{timestamp}.png"

                with open(screenshot_path, 'wb') as f:
                    f.write(base64.b64decode(screenshot_data))

                print(f"\n[✓] Screenshot saved to: {screenshot_path}")
                print(f"[*] Open this screenshot to see what the page looks like")

            # Show final URL
            final_url = solution.get('url', '')
            print(f"\n[*] Final URL: {final_url}")

            # Show cookies count
            cookies = solution.get('cookies', [])
            print(f"[*] Cookies received: {len(cookies)}")

            # Save HTML response
            html = solution.get('response', '')
            if html:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                html_path = f"diagnostic_page_{timestamp}.html"

                with open(html_path, 'w', encoding='utf-8') as f:
                    f.write(html)

                print(f"[✓] HTML saved to: {html_path}")

                # Check for specific elements in the HTML
                print(f"\n[*] Page analysis:")
                if 'captcha' in html.lower() or 'cloudflare' in html.lower():
                    print(f"  - ⚠️  Captcha or Cloudflare detected in HTML")
                if 'traffic-checker' in html.lower():
                    print(f"  - ✓ Traffic checker content detected")
                if 'stGetFreeTrafficOverview' in html:
                    print(f"  - ✓ API endpoint mentioned in HTML")

            print(f"\n[*] Check FlareSolverr logs for:")
            print(f"  1. 'CDP' messages to see if network monitoring is working")
            print(f"  2. 'MATCHED TARGET' to see if API was intercepted")
            print(f"  3. 'captured_responses/' directory for saved files")

            return result
        else:
            print(f"\n[✗] Error: {result.get('message')}")
            return None

    except requests.exceptions.Timeout:
        print(f"\n[✗] Request timed out after 150 seconds")
        return None
    except requests.exceptions.RequestException as e:
        print(f"\n[✗] Request failed: {e}")
        return None


if __name__ == "__main__":
    result = diagnose_ahrefs_capture()

    print("\n" + "=" * 80)
    print("Diagnostic complete!")
    print("=" * 80)

    if result:
        print("\nNext steps:")
        print("1. Check the screenshot to see what the page looks like")
        print("2. Check the HTML file to see the page source")
        print("3. Review FlareSolverr logs for network activity")
        print("4. Check if 'captured_responses/' directory has files")
        print("\nIf no API responses were captured:")
        print("- The page might require manual captcha solving")
        print("- The API might use a different URL than expected")
        print("- Try setting LOG_LEVEL=DEBUG and look for [CDP] messages")

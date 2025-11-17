#!/usr/bin/env python3
"""
Ahrefs Turnstile Captcha Solver
Based on the approach from FlareSolverr PR #1272
"""

import logging
import sys
import time
import json
from datetime import datetime
from pathlib import Path

# Add src to path to use the local undetected_chromedriver
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import undetected_chromedriver as uc

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)

class AhrefsTurnstileSolver:
    """Handles Ahrefs Turnstile captcha solving and data extraction"""

    def __init__(self, headless=False):
        self.driver = None
        self.headless = headless

    def _init_driver(self):
        """Initialize undetected Chrome driver with shadow DOM manipulation"""
        logging.info("Initializing Chrome driver...")

        options = uc.ChromeOptions()
        if self.headless:
            options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')

        self.driver = uc.Chrome(options=options)

        # Inject shadow DOM manipulation script
        # This forces shadow DOM elements to open mode, making them accessible
        shadow_dom_script = """
        Element.prototype._attachShadow = Element.prototype.attachShadow;
        Element.prototype.attachShadow = function (params) {
            return this._attachShadow({mode: "open"});
        };
        """
        self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': shadow_dom_script
        })

        logging.info("Driver initialized successfully")

    def get_shadowed_element(self, selector):
        """Get element inside shadow DOM"""
        try:
            script = f"""
            const element = document.querySelector(arguments[0]);
            if (element && element.shadowRoot) {{
                return element.shadowRoot;
            }}
            return null;
            """
            return self.driver.execute_script(script, selector)
        except Exception as e:
            logging.debug(f"Error getting shadowed element: {e}")
            return None

    def get_shadowed_iframe(self, shadow_host_selector):
        """Get iframe within shadow DOM"""
        try:
            script = f"""
            const shadowHost = document.querySelector(arguments[0]);
            if (shadowHost && shadowHost.shadowRoot) {{
                const iframe = shadowHost.shadowRoot.querySelector('iframe');
                return iframe;
            }}
            return null;
            """
            return self.driver.execute_script(script, shadow_host_selector)
        except Exception as e:
            logging.debug(f"Error getting shadowed iframe: {e}")
            return None

    def click_turnstile_checkbox(self):
        """Click the Turnstile captcha checkbox using shadow DOM access"""
        logging.info("Looking for Turnstile captcha...")

        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                # Wait for Turnstile widget to load
                time.sleep(2)

                # Method 1: Try to find and click via shadow DOM
                turnstile_selectors = [
                    'div[id^="cf-turnstile"]',
                    'div.cf-turnstile',
                    '#turnstile-wrapper',
                    'iframe[src*="turnstile"]'
                ]

                for selector in turnstile_selectors:
                    try:
                        logging.debug(f"Trying selector: {selector}")

                        # Check if element exists
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if not elements:
                            continue

                        logging.info(f"Found Turnstile element with selector: {selector}")

                        # Try to get the shadow root and iframe
                        iframe = self.get_shadowed_iframe(selector)
                        if iframe:
                            logging.info("Found Turnstile iframe in shadow DOM")
                            # Switch to iframe and click the checkbox
                            self.driver.switch_to.frame(iframe)
                            time.sleep(1)

                            # Find and click the checkbox
                            checkbox_selectors = [
                                'input[type="checkbox"]',
                                'label',
                                'span.cb-lb',
                                'div.cb-i'
                            ]

                            for cb_selector in checkbox_selectors:
                                try:
                                    checkbox = WebDriverWait(self.driver, 3).until(
                                        EC.element_to_be_clickable((By.CSS_SELECTOR, cb_selector))
                                    )
                                    checkbox.click()
                                    logging.info("Clicked Turnstile checkbox!")
                                    time.sleep(2)
                                    self.driver.switch_to.default_content()
                                    return True
                                except:
                                    continue

                            self.driver.switch_to.default_content()

                        # Method 2: Try direct click on the element
                        element = elements[0]
                        actions = ActionChains(self.driver)
                        actions.move_to_element(element).click().perform()
                        logging.info("Clicked Turnstile element directly")
                        time.sleep(2)
                        return True

                    except Exception as e:
                        logging.debug(f"Failed with selector {selector}: {e}")
                        continue

                # Method 3: Try keyboard navigation (TAB + SPACE)
                logging.debug("Trying keyboard navigation method...")
                actions = ActionChains(self.driver)
                actions.send_keys_to_element(
                    self.driver.find_element(By.TAG_NAME, 'body'),
                    '\t' * 3  # Tab to the checkbox
                ).pause(0.5).send_keys(' ').perform()  # Space to click
                logging.info("Attempted Turnstile click via keyboard")
                time.sleep(2)
                return True

            except Exception as e:
                logging.warning(f"Attempt {attempt + 1}/{max_attempts} failed: {e}")
                if attempt < max_attempts - 1:
                    time.sleep(2)
                continue

        logging.warning("Could not interact with Turnstile captcha")
        return False

    def wait_for_results(self, timeout=60):
        """Wait for Ahrefs results to load"""
        logging.info(f"Waiting for results (timeout: {timeout}s)...")

        # Indicators that results have loaded
        result_selectors = [
            'div.traffic-checker-result',
            'div[class*="result"]',
            'div[class*="traffic"]',
            'table',
            'div.error-message'  # Also catch error states
        ]

        start_time = time.time()
        while time.time() - start_time < timeout:
            for selector in result_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and elements[0].is_displayed():
                        # Check if it has meaningful content
                        if elements[0].text.strip():
                            logging.info(f"Results loaded! Found: {selector}")
                            return True
                except:
                    continue

            # Check if we're still on a captcha page
            if "just a moment" in self.driver.title.lower():
                logging.debug("Still on challenge page...")

            time.sleep(1)

        logging.warning("Timeout waiting for results")
        return False

    def extract_data(self):
        """Extract the traffic data from the page"""
        logging.info("Extracting data from page...")

        data = {
            'url': self.driver.current_url,
            'title': self.driver.title,
            'timestamp': datetime.now().isoformat(),
            'page_html': self.driver.page_source,
            'cookies': self.driver.get_cookies()
        }

        # Try to extract specific data
        try:
            # Look for traffic data
            traffic_elements = self.driver.find_elements(
                By.CSS_SELECTOR,
                'div[class*="traffic"], div[class*="metric"], span[class*="value"]'
            )
            if traffic_elements:
                data['traffic_data'] = [el.text for el in traffic_elements if el.text.strip()]
        except Exception as e:
            logging.debug(f"Could not extract traffic data: {e}")

        return data

    def save_screenshot(self, filename=None):
        """Save a screenshot of the current page"""
        if filename is None:
            filename = f"ahrefs_screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"

        self.driver.save_screenshot(filename)
        logging.info(f"Screenshot saved: {filename}")
        return filename

    def save_html(self, filename=None):
        """Save the HTML of the current page"""
        if filename is None:
            filename = f"ahrefs_page_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

        with open(filename, 'w', encoding='utf-8') as f:
            f.write(self.driver.page_source)

        logging.info(f"HTML saved: {filename}")
        return filename

    def solve_and_extract(self, url, wait_after_captcha=10):
        """
        Complete workflow: navigate, solve Turnstile, wait for results, extract data

        Args:
            url: The Ahrefs URL to visit
            wait_after_captcha: Seconds to wait after solving captcha

        Returns:
            dict: Extracted data
        """
        try:
            # Initialize driver if needed
            if self.driver is None:
                self._init_driver()

            # Navigate to URL
            logging.info(f"Navigating to: {url}")
            self.driver.get(url)

            # Wait for initial page load
            time.sleep(3)

            # Check for and solve Turnstile captcha
            self.click_turnstile_checkbox()

            # Wait for captcha to be solved and page to load
            logging.info(f"Waiting {wait_after_captcha}s for captcha to complete...")
            time.sleep(wait_after_captcha)

            # Wait for results
            results_loaded = self.wait_for_results(timeout=60)

            # Save screenshot and HTML for debugging
            screenshot_file = self.save_screenshot()
            html_file = self.save_html()

            if not results_loaded:
                logging.warning("Results may not have loaded completely")

            # Extract data
            data = self.extract_data()
            data['screenshot'] = screenshot_file
            data['html_file'] = html_file

            return data

        except Exception as e:
            logging.error(f"Error during solve_and_extract: {e}")
            raise

    def close(self):
        """Close the browser"""
        if self.driver:
            logging.info("Closing browser...")
            self.driver.quit()
            self.driver = None


def main():
    """Main function for CLI usage"""
    import argparse

    parser = argparse.ArgumentParser(description='Ahrefs Turnstile Captcha Solver')
    parser.add_argument('url', help='Ahrefs URL to visit')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--wait', type=int, default=10, help='Seconds to wait after captcha (default: 10)')
    parser.add_argument('--output', help='Output JSON file for extracted data')
    parser.add_argument('--keep-open', action='store_true', help='Keep browser open after completion')

    args = parser.parse_args()

    solver = AhrefsTurnstileSolver(headless=args.headless)

    try:
        data = solver.solve_and_extract(args.url, wait_after_captcha=args.wait)

        # Save to JSON if requested
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logging.info(f"Data saved to: {args.output}")

        # Print summary
        print("\n" + "="*80)
        print("EXTRACTION COMPLETE")
        print("="*80)
        print(f"URL: {data['url']}")
        print(f"Title: {data['title']}")
        print(f"Screenshot: {data.get('screenshot')}")
        print(f"HTML: {data.get('html_file')}")

        if 'traffic_data' in data:
            print(f"\nTraffic Data Found: {len(data['traffic_data'])} elements")
            for item in data['traffic_data'][:5]:  # Show first 5
                print(f"  - {item}")

        print(f"\nCookies: {len(data.get('cookies', []))}")
        print("="*80)

        if args.keep_open:
            input("\nPress Enter to close browser...")

    except KeyboardInterrupt:
        logging.info("\nInterrupted by user")
    except Exception as e:
        logging.error(f"Error: {e}", exc_info=True)
        return 1
    finally:
        if not args.keep_open:
            solver.close()

    return 0


if __name__ == '__main__':
    sys.exit(main())

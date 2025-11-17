# Ahrefs Turnstile Captcha Solver

A standalone Python solution for handling Ahrefs Turnstile captchas, based on the approach from [FlareSolverr PR #1272](https://github.com/FlareSolverr/FlareSolverr/pull/1272).

## Overview

This solver uses shadow DOM manipulation techniques to interact with Cloudflare's Turnstile captcha on Ahrefs.com. It's specifically designed to:

1. Navigate to Ahrefs URLs with pre-filled parameters
2. Detect and interact with Turnstile captcha
3. Wait for results to load
4. Extract and save the data

## Features

- **Shadow DOM Access**: Manipulates shadow DOM to access Turnstile iframe
- **Multiple Detection Methods**: Tries various selectors and techniques to find captcha
- **Auto-waiting**: Waits for results to load after captcha solving
- **Data Extraction**: Saves screenshots, HTML, and extracts traffic data
- **CLI Interface**: Easy command-line usage
- **Headless Support**: Can run with or without GUI

## Installation

The solver uses the existing FlareSolverr dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Simple Test

Run the test script to see it in action:

```bash
python test_ahrefs_solver.py
```

This will:
- Open Chrome browser (visible)
- Navigate to Ahrefs traffic checker
- Attempt to solve the Turnstile captcha
- Save screenshot and HTML
- Display results

### Command Line

Use the main script for more control:

```bash
# Basic usage
python ahrefs_turnstile_solver.py "https://ahrefs.com/traffic-checker/?input=yep.com&mode=subdomains"

# Headless mode
python ahrefs_turnstile_solver.py --headless "https://ahrefs.com/..."

# Custom wait time and JSON output
python ahrefs_turnstile_solver.py \
  --wait 20 \
  --output results.json \
  "https://ahrefs.com/..."

# Keep browser open for inspection
python ahrefs_turnstile_solver.py --keep-open "https://ahrefs.com/..."
```

### Python API

Use it in your own scripts:

```python
from ahrefs_turnstile_solver import AhrefsTurnstileSolver

# Create solver
solver = AhrefsTurnstileSolver(headless=False)

# Solve and extract data
data = solver.solve_and_extract(
    url="https://ahrefs.com/traffic-checker/?input=example.com",
    wait_after_captcha=15
)

# Access results
print(f"URL: {data['url']}")
print(f"Title: {data['title']}")
print(f"Screenshot: {data['screenshot']}")
print(f"Traffic Data: {data.get('traffic_data')}")

# Clean up
solver.close()
```

## How It Works

### 1. Shadow DOM Manipulation

The solver injected a script that forces all shadow DOM elements to use `mode: "open"`:

```javascript
Element.prototype.attachShadow = function (params) {
    return this._attachShadow({mode: "open"});
};
```

This makes the Turnstile iframe accessible to Selenium.

### 2. Multiple Detection Strategies

The solver tries multiple methods to find and click the captcha:

- Shadow DOM iframe access
- Direct element clicking
- Keyboard navigation (TAB + SPACE)

### 3. Result Waiting

After captcha interaction, it waits for:
- Page content changes
- Specific result elements to appear
- Meaningful text content to load

## Output Files

The solver generates:

- **Screenshot**: `ahrefs_screenshot_YYYYMMDD_HHMMSS.png`
- **HTML**: `ahrefs_page_YYYYMMDD_HHMMSS.html`
- **JSON** (optional): Contains extracted data, cookies, and metadata

## Troubleshooting

### Captcha Not Detected

Check the screenshot to see what the page looks like. The captcha might:
- Use a different selector
- Require additional wait time
- Need manual intervention

### Results Not Loading

- Increase `--wait` time
- Check if Ahrefs changed their page structure
- Review the saved HTML for error messages

### Browser Issues

- Make sure Chrome/Chromium is installed
- Check Chrome version compatibility
- Try without headless mode first

## Differences from FlareSolverr

This is a **standalone solution** that:

- ✓ Doesn't require running FlareSolverr service
- ✓ Can be customized for Ahrefs specifically
- ✓ Provides direct access to browser for debugging
- ✓ Easier to integrate into Python scripts

However, it:

- ✗ Only handles Ahrefs (not a general solution)
- ✗ Requires Chrome browser locally
- ✗ No HTTP API (direct Python usage only)

## Credits

Based on the Turnstile handling approach from:
- [FlareSolverr PR #1272](https://github.com/FlareSolverr/FlareSolverr/pull/1272)
- Uses undetected-chromedriver from FlareSolverr

## License

Same as FlareSolverr - MIT License

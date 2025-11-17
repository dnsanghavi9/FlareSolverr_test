# Quick Start Guide - Ahrefs Turnstile Solver

Get started with the Ahrefs Turnstile Solver in 3 steps!

## Step 1: Check Your Environment

```bash
python3 check_environment.py
```

This will verify you have:
- Python 3.8+
- Required packages (selenium, requests, etc.)
- Chrome/Chromium browser

If anything is missing, follow the installation instructions displayed.

## Step 2: Install Dependencies (if needed)

```bash
# Install Python packages
pip3 install selenium requests websockets

# Install Chrome (if not already installed)
# Download from: https://www.google.com/chrome/
```

## Step 3: Run the Solver

### Option A: Quick Test (Recommended for first-time users)

```bash
python3 test_ahrefs_solver.py
```

This will:
- Open a visible Chrome window
- Navigate to Ahrefs traffic checker
- Attempt to solve the Turnstile captcha
- Wait for results
- Save screenshot and HTML
- Keep the browser open for you to inspect

### Option B: Command Line (For custom URLs)

```bash
python3 ahrefs_turnstile_solver.py "https://ahrefs.com/traffic-checker/?input=example.com&mode=subdomains"
```

**Common options:**

```bash
# Save results to JSON
python3 ahrefs_turnstile_solver.py --output results.json "https://ahrefs.com/..."

# Wait longer after captcha (default: 10s)
python3 ahrefs_turnstile_solver.py --wait 20 "https://ahrefs.com/..."

# Run in headless mode (no visible browser)
python3 ahrefs_turnstile_solver.py --headless "https://ahrefs.com/..."

# Keep browser open for manual inspection
python3 ahrefs_turnstile_solver.py --keep-open "https://ahrefs.com/..."
```

### Option C: Python Script (For automation)

```python
from ahrefs_turnstile_solver import AhrefsTurnstileSolver

# Create solver
solver = AhrefsTurnstileSolver(headless=False)

# Solve and extract
data = solver.solve_and_extract(
    url="https://ahrefs.com/traffic-checker/?input=example.com",
    wait_after_captcha=15
)

# Use the data
print(f"Final URL: {data['url']}")
print(f"Screenshot: {data['screenshot']}")
print(f"Traffic data: {data.get('traffic_data')}")

# Close browser
solver.close()
```

## What to Expect

1. **Browser Opens**: A Chrome window will appear (unless using --headless)
2. **Navigation**: The browser navigates to your Ahrefs URL
3. **Captcha Detection**: The script looks for Turnstile captcha
4. **Captcha Solving**: Attempts multiple methods to click the captcha checkbox
5. **Waiting**: Waits for the captcha to complete and results to load
6. **Data Extraction**: Saves screenshot, HTML, and extracts visible data
7. **Completion**: Displays summary and file locations

## Output Files

The solver creates these files in the current directory:

- `ahrefs_screenshot_YYYYMMDD_HHMMSS.png` - Screenshot of final page
- `ahrefs_page_YYYYMMDD_HHMMSS.html` - Full HTML of final page
- `results.json` (optional) - JSON with all extracted data

## Troubleshooting

### "Chrome/Chromium NOT found"
- Install Chrome: https://www.google.com/chrome/
- Or install Chromium: `sudo apt-get install chromium-browser` (Linux)

### "Module 'selenium' not found"
```bash
pip3 install selenium requests websockets
```

### Captcha not being solved
- Check the screenshot to see what page was displayed
- Try increasing `--wait` time
- The captcha might require manual solving (Turnstile can be tricky)
- Check if you're being rate-limited by Ahrefs

### No results loading
- Increase `--wait` time (try --wait 30)
- Check the saved HTML file for error messages
- Ahrefs might have changed their page structure

### Browser crashes or hangs
- Try without headless mode first: remove `--headless`
- Check your Chrome version (must be recent)
- Reduce load: close other browser windows

## Tips for Success

1. **First run**: Use `test_ahrefs_solver.py` to see it working
2. **Watch it work**: Don't use `--headless` initially
3. **Be patient**: Wait times are important for captcha solving
4. **Check outputs**: Always review screenshot and HTML files
5. **Rate limits**: Don't run too frequently or you may get blocked

## Need More Help?

- See full documentation: `AHREFS_SOLVER_README.md`
- Check the code comments in `ahrefs_turnstile_solver.py`
- Review PR #1272 for technical details on Turnstile handling

## Example Workflow

```bash
# 1. Check environment
python3 check_environment.py

# 2. Run a test
python3 test_ahrefs_solver.py

# 3. Check the outputs
ls -lh ahrefs_screenshot_*.png
ls -lh ahrefs_page_*.html

# 4. View the screenshot
# (Open the PNG file in your image viewer)

# 5. Use for your URL
python3 ahrefs_turnstile_solver.py \
  --output my_results.json \
  "https://ahrefs.com/traffic-checker/?input=mysite.com"
```

That's it! You're ready to solve Ahrefs Turnstile captchas! 🚀

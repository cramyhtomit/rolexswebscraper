# web-scrape-2-0

A Selenium-based scraper for [rolex.com](https://www.rolex.com) that collects current watch listings.

## What it does

`main.py` drives a Chrome browser (via `webdriver-manager`) through the Rolex search page for a set of watch families (Air-King, Datejust, Day-Date, Sky-Dweller, Cosmograph Daytona, etc.), expanding "View more" results and scrolling to force lazy-loaded content to render. The resulting page HTML is parsed with BeautifulSoup to pull out, per watch:

- Family name
- Reference/model code (RMC)
- Price
- Whether it's a new model
- A product image link

Extracted results are assembled into a pandas DataFrame and written out to `test_sample.xlsx`. Progress and errors are logged to both the console and `log.txt`.

## Running

```bash
uv sync
uv run main.py
```

Requires a Chrome installation; ChromeDriver is downloaded automatically to match the installed browser version.

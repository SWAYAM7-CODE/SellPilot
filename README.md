# SellPilot – E-Commerce Testing System

A responsive Flask storefront modeled on the supplied SellPilot dashboard reference, paired with a real Pytest testing dashboard.

## Quick start

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Start the app: `python run.py`
4. Open `http://127.0.0.1:5000` and sign in with `demo@sellpilot.local` / `DemoPass123`.

## Automated tests

Run the functional suite with:

`python -m pytest tests --html=reports/latest.html --self-contained-html`

The Testing dashboard runs the same command on demand and displays its actual terminal output. The generated HTML report is downloadable from that dashboard.

## Included behavior

- Secure password hashing, registration, login, logout, and user-scoped data.
- SQLite catalog, wishlist, cart, quantity validation, checkout, and order history.
- Live cart totals and 12% promotional discount.
- Product search and category filters.
- Pytest coverage for registration, authentication, products, search, cart validation, wishlist, checkout, and order access.

Selenium and webdriver-manager are included for extending the test suite with browser-driven journeys; the included suite uses Flask’s test client so it is reliable in local and CI environments without a Chrome installation.

For the opt-in Chrome smoke test (and automatic failed-test screenshot capture), run `RUN_SELENIUM=1 python -m pytest -m selenium`. It starts a local server automatically and uses explicit waits.

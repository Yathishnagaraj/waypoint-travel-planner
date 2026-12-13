# Waypoint — Travel itinerary planner

A responsive, static travel-planning web app, with searchable countries, live city autocomplete, daily itinerary editing, expense tracking and browser-local persistence. No backend, API key, npm dependencies or build step is required.

## Features

- Built-in country/territory search; live city search through Open-Meteo Geocoding (GeoNames), with country filtering, debouncing, cancellation and manual entry fallback.
- Date-driven day tabs, editable activities, category-based suggestions, transport and accommodation preferences.
- Budget totals, remaining budget, expense breakdown and per-traveller estimates.
- Browser local storage, CSV export, copy itinerary, print to PDF and copy an AI planning prompt.

The AI prompt is for use in ChatGPT manually; this repository does not include an AI backend, booking engine, live prices or currency conversion. City searches send typed location text to the external geocoding provider. Internet access is needed for live search. Local storage is specific to the browser and site origin; export important plans. The initial Bengaluru/Indonesia defaults are editable.

## Run locally

From the repository root, using Python 3:

```bash
python -m http.server 8000 --directory public
```

Open http://localhost:8000. On Windows use `py` in place of `python` if needed. Serve over HTTP rather than opening a file directly for more reliable browser storage and clipboard behavior.

## Run with Docker

```bash
docker build -t waypoint-travel-planner .
docker run --rm -p 8080:80 waypoint-travel-planner
```

Open http://localhost:8080. Alternatively run `docker compose up --build -d` and stop with `docker compose down`.

## Repository layout

```text
waypoint-travel-planner/
├── public/
│   ├── index.html
│   └── assets/
│       ├── css/styles.css
│       └── js/app.js
├── tests/test_dashboard.py
├── .github/workflows/ci.yml
├── .github/workflows/pages.yml
├── Dockerfile
├── compose.yaml
├── nginx.conf
├── requirements-dev.txt
├── .dockerignore
├── .gitignore
└── README.md
```

## Publish to GitHub

Create an empty repository named `waypoint-travel-planner` under your GitHub account. Run these commands from the extracted project directory. Replace `YOUR_USERNAME` with your GitHub username.

```bash
git init
git add .
git commit -m "Initial Waypoint travel planner"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/waypoint-travel-planner.git
git push -u origin main
```

For GitHub Pages, set Settings → Pages → Build and deployment → Source to **GitHub Actions**. Run the `Deploy Pages` workflow manually, or push again to `main` after enabling Pages. Relative asset paths support repository-level Pages URLs. The workflow deploys only `public/`.

## Tests

```bash
node --check public/assets/js/app.js
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
```

On Linux CI, install Chromium system dependencies with `python -m playwright install --with-deps chromium`. Tests use a simulated geocoding response to verify dropdown behavior without relying on an external API. They also check dates, activity editing, budget calculations, persistence and export. The real service must still be checked in your own browser. CI runs these checks on pushes and pull requests.

## Architecture

Browser → static HTML/CSS/JS → Open-Meteo Geocoding API for city queries. The browser stores itinerary data in localStorage. Nginx or GitHub Pages serves the static assets; there is no database or application server.

Geocoding attribution: [Open-Meteo](https://open-meteo.com/) / [GeoNames](https://www.geonames.org/). Check provider terms before commercial or high-volume use.

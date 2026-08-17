# Real Estate Comparable Sales Analyzer

A simple full-stack app for finding and analyzing comparable home sales within
a ZIP code. Built around the [RentCast API](https://www.rentcast.io/api), but
**RentCast is switched off by default** -- out of the box the app runs
entirely on a small static dataset with zero network calls (see
[Data source](#data-source)).

- **Backend:** Python + FastAPI
- **Frontend:** React + TypeScript (Vite)
- **Database:** SQLite (dev), swappable to PostgreSQL via `DATABASE_URL`

## Quickest way to run it: the packaged .exe

If you just want to use the app, skip the dev setup below and run the
prebuilt Windows executable, which bundles the backend and frontend into a
single process:

```
backend\dist\RealEstateComps.exe
```

Double-click it (or run it from a terminal). It starts a local server on
`http://127.0.0.1:8000` and opens it in your default browser automatically.
No Python, Node, or environment setup needed -- it's fully self-contained.

To rebuild it after making code changes, see [Building the .exe](#building-the-exe).

## How it works

1. You submit a ZIP code, property type, square footage, bedrooms, bathrooms,
   analysis period, and square-footage tolerance.
2. The backend loads sale data for that ZIP -- from the static mock dataset by
   default, or from RentCast if you've explicitly enabled it (see
   [Data source](#data-source)).
3. A data-source-independent filtering/analysis layer
   (`backend/app/analysis.py`) applies the comparable-sale rules and computes
   summary stats and a 12-month trend.

The filtering/analysis logic never talks to RentCast directly -- it only
operates on a plain `SaleRecord` type, so it's unit-testable and reusable with
any data source.

## Comparable-sale matching rules

A sale qualifies as a comparable when it:

- Is in the same ZIP code
- Has the same property type
- Has the same number of bedrooms
- Has the same number of bathrooms
- Sold within the analysis period (default: last 12 months)
- Has square footage within `square_feet` +/- `sqft_tolerance` (default: 500)

## Project layout

```
build_exe.ps1        Builds the packaged .exe (frontend build + PyInstaller)
backend/
  launcher.py         Entry point for the packaged .exe (env defaults, browser launch)
  app/
    main.py            FastAPI app, POST /api/analyze, and (when bundled) serves the built frontend
    analysis.py         Core filtering/analysis logic (no RentCast dependency)
    rentcast.py          RentCast API client -- present but disabled by default, see Data source
    mock_data.py        Static dataset used by default (ZIP 60614 only)
    models.py           Pydantic request/response schemas
    db.py                SQLite/Postgres-compatible RentCast response cache (unused while disabled)
  tests/              pytest unit + API tests
  requirements.txt
  .env.example
  dist/RealEstateComps.exe   Packaged build output (after running build_exe.ps1)
frontend/
  src/
    App.tsx                  Top-level layout and state
    api.ts                   Fetch wrapper for POST /api/analyze
    format.ts                Display formatting helpers
    components/
      InputForm.tsx          ZIP/property/beds/baths/period/tolerance form
      SummaryCards.tsx       Summary stat tiles
      ComparablesTable.tsx   Comparable sales table
      TrendChart.tsx         12-month trend charts + monthly table
  tests/            vitest unit tests
```

## Backend setup (dev mode)

Requires Python 3.10+.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env

uvicorn app.main:app --reload --port 8000
```

The API is now available at `http://localhost:8000`. Interactive docs are at
`http://localhost:8000/docs`.

Run tests:

```bash
cd backend
pytest
```

## Frontend setup (dev mode)

Requires Node.js 18+.

```bash
cd frontend
npm install
npm run dev
```

The app is now available at `http://localhost:5173`. The Vite dev server
proxies `/api/*` requests to `http://localhost:8000`, so run the backend
first.

Run tests:

```bash
cd frontend
npm test
```

## Building the .exe

Requires the backend venv (with `pyinstaller` installed: `pip install
pyinstaller`) and frontend `node_modules` already set up per the sections
above. From the project root:

```powershell
.\build_exe.ps1
```

This builds the frontend, copies the static output into
`backend/frontend_dist`, and packages `backend/launcher.py` with PyInstaller
into `backend/dist/RealEstateComps.exe`. The backend serves that bundled
frontend directly (`app/main.py` mounts `frontend_dist/` when present), so
the resulting exe is a single process on one port -- no Node or a separate
frontend server required at runtime.

The exe writes its SQLite cache file (`comps.db`) next to itself, and will
optionally load a `.env` file placed next to it (see below) to override
defaults without rebuilding.

## API

### `POST /api/analyze`

Request body:

```json
{
  "zip_code": "60614",
  "property_type": "Single Family",
  "square_feet": 2000,
  "bedrooms": 3,
  "bathrooms": 2,
  "months": 12,
  "sqft_tolerance": 500
}
```

Response:

```json
{
  "summary": {
    "count": 10,
    "average_sold_price": 605900,
    "median_sold_price": 604500,
    "average_price_per_sqft": 302.15,
    "average_days_on_market": 53.0,
    "lowest_sale_price": 570000,
    "highest_sale_price": 648000
  },
  "comparables": [
    {
      "address": "1200 N Wells St, Chicago, IL 60614",
      "property_type": "Single Family",
      "square_feet": 1950,
      "bedrooms": 3,
      "bathrooms": 2,
      "sold_price": 615000,
      "price_per_sqft": 315.38,
      "days_on_market": 46,
      "listing_date": "2025-06-20",
      "sold_date": "2025-08-05"
    }
  ],
  "trend": [
    {
      "month": "2025-08",
      "sales_count": 1,
      "average_sold_price": 615000,
      "average_price_per_sqft": 315.38,
      "average_days_on_market": 46.0
    }
  ],
  "trend_direction": "increasing",
  "data_source": "mock"
}
```

Fields a data source doesn't return for a given property (e.g. listing date
or days on market) come back as `null` rather than being guessed or
fabricated.

## Data source

**By default, RentCast is fully disabled.** The backend always serves the
static dataset in `app/mock_data.py` -- 14 synthetic sale records for ZIP
`60614` (Single Family, 3-bed/2-bath), with dates computed relative to today
so the trailing-12-month window always has data in it. Any other ZIP code
returns zero comparables, by design. No network calls happen, and no API key
is required.

The RentCast integration (`app/rentcast.py`, the SQLite response cache in
`app/db.py`) is fully implemented but dormant. To switch to live RentCast
data instead, set **both** of these (in `backend/.env` for dev mode, or in a
`.env` file next to `RealEstateComps.exe` for the packaged build):

```
RENTCAST_ENABLED=true
RENTCAST_API_KEY=your_key_here
```

When enabled, the backend queries RentCast's `/properties` (sold price/date)
and `/listings/sale` (listing date/days-on-market) endpoints for the
requested ZIP, merges results by address, and caches the merged response in
SQLite for an hour to limit API usage.

The API key is only ever read server-side (`os.environ["RENTCAST_API_KEY"]`
in `app/rentcast.py`) and is never sent to or exposed in the frontend.

## Using PostgreSQL later

The (currently unused, while RentCast is disabled) cache table is created
with SQLAlchemy Core against whatever `DATABASE_URL` points to. To switch
from the SQLite default:

1. `pip install psycopg2-binary`
2. Set `DATABASE_URL=postgresql+psycopg2://user:password@host:5432/dbname` in
   `.env`

No code changes are required.

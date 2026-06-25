# Address Book API

A minimal but production-style **address book REST API** built with **FastAPI**, **SQLAlchemy**, and **SQLite**.

API users can create, read, update, and delete addresses, and search for
addresses within a given radius of a geographic coordinate.

## Setup & Running the App

### Prerequisites
- Python 3.11+ 

### 1. Clone the repository

```bash
git clone https://github.com/AnshKakkar/address-book.git
cd addressbook
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate # For windows: venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
uvicorn app.main:app --reload
```

The app will:
- Start on **http://127.0.0.1:8000**
- Automatically create the SQLite database file and tables on startup
  (no separate migration step needed)

### 6. Open the interactive API docs

- Swagger UI: **http://127.0.0.1:8000/docs**
- ReDoc: **http://127.0.0.1:8000/redoc**

You can create, update, delete, and search addresses directly from the Swagger UI

## Running Tests

```bash
pytest
```

Expected output: all tests pass (CRUD endpoints, validation errors, and
geo-search — including a sanity check that Lucknow-to-Mumbai distance comes
out to roughly the well-known ~1200 km).


## Features

- **CRUD** for addresses (`POST`, `GET`, `PUT`, `DELETE`)
- **Coordinate-based proximity search** — find all addresses within `radius_km`
  of a given `(latitude, longitude)`, sorted by distance
- **Validation** via Pydantic — latitude/longitude bounds, required fields,
  string lengths, all enforced at the API boundary
- **SQLite** persistence via SQLAlchemy ORM
- **Structured logging** across the request/service layers
- **Interactive API docs** via FastAPI's built-in Swagger UI (`/docs`) and ReDoc (`/redoc`)
- **Automated tests** (pytest) covering CRUD, validation, and geo-search logic, including a known-distance sanity check (Lucknow to Mumbai)


## How the distance search works

Coordinates are stored as plain `latitude`/`longitude` floats. For a search query:

1. A **bounding box** is computed around the query point for the given
   radius (rough comparison only filter — narrows addresses from the DB).
2. The exact **Haversine great-circle distance** is computed in Python for
   each candidate, filtering out anything outside the true circular radius
   (a bounding box is a square, not a circle, so this correction step matters).
3. Remaining results are sorted by ascending distance and paginated.
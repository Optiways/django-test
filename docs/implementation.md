# Implementation Summary

## Implemented Features

- Added the `BusShift` and `BusStop` models.
- Required each shift to contain at least two stops.
- Enforced unique stop ordering within each shift.
- Prevented overlapping shifts for the same bus or driver.
- Calculated departure time, arrival time, and duration from the related stops.
- Added search, autocomplete fields, filters, and ordering to the Django Admin.
- Added custom `QuerySet` and manager methods for reusable business queries.
- Identified N+1 queries with Django Debug Toolbar and fixed them with optimized querysets.
- Added automated tests for the main business rules.
- Added Ruff for linting and formatting.
- Added a GitHub Actions CI workflow to run the test suite.

## Technical Choices

Departure time, arrival time, and duration are calculated from the related stops instead of being stored directly on `BusShift`.

This avoids duplicated data and keeps the database consistent and normalized.

If performance measurements later show that these calculations are too expensive, selective denormalization could be considered.

## Local Development Tools

Development dependencies are defined in `pyproject.toml`.

Install the project and its development tools from the project root:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The development dependencies include:

```toml
[project.optional-dependencies]
dev = [
    "django-debug-toolbar==6.1.0",
    "ruff",
]
```

### Ruff

Run linting checks:

```bash
python -m ruff check .
```

Check formatting:

```bash
python -m ruff format --check .
```

Format the code:

```bash
python -m ruff format .
```

### Django Debug Toolbar

Django Debug Toolbar is used locally to inspect SQL queries and detect repeated queries or N+1 problems.

It is a diagnostic tool only. The actual fixes use Django ORM features such as:

It must not be enabled in production.

## Possible Improvements

The following improvements were left outside the scope of this exercise:

- Introduce a service layer to separate business workflows from models
- PostgreSQL integration and concurrency.
- Separate settings for development, testing, and production, with sensitive values stored in a .env file.
- Centralize tool configuration in pyproject.toml.
- More validation for external entry points such as APIs or imports.
- More test coverage with `pytest` and `pytest-django`.
- Static type checking with Mypy
- Additional CI checks for migrations, formatting, and linting.
- Upgrade to the latest supported Django version and supported version to benefit from new features, security updates, and bug fixes.
- A REST API for external clients.
- Add internationalization and localization support.

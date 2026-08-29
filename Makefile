# The only human interface to this project.
#
# A target NEVER does the work itself: it drives compose, which runs the image
# built from the Dockerfile. A recipe calling pytest, ruff or mkdocs directly
# would be running on the host, which .claude/rules/environment.md forbids.
#
#   make <target>  →  docker compose  →  Dockerfile.dev  →  derives from  →  Dockerfile

COMPOSE       ?= docker compose
DEV_SERVICE   ?= dev
APP_SERVICE   ?= app

# The uid/gid the dev container runs as, so anything it writes into the bind
# mount — a formatted file, a generated migration — belongs to the caller.
export HOST_UID := $(shell id -u)
export HOST_GID := $(shell id -g)

# One-shot execution in a fresh dev container. `--rm` so nothing accumulates.
RUN := $(COMPOSE) run --rm $(DEV_SERVICE)

# The production values of every setting the local .env relaxes. Declared once
# here rather than spelled out in the recipe that needs them.
PROD_ENV := -e DJANGO_DEBUG=false \
            -e DJANGO_SECURE_SSL_REDIRECT=true \
            -e DJANGO_SESSION_COOKIE_SECURE=true \
            -e DJANGO_CSRF_COOKIE_SECURE=true \
            -e DJANGO_SECURE_HSTS_SECONDS=31536000 \
            -e DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=true \
            -e DJANGO_SECURE_HSTS_PRELOAD=true
RUN_PROD_ENV := $(COMPOSE) run --rm $(PROD_ENV) $(DEV_SERVICE)

.DEFAULT_GOAL := help

# ---------------------------------------------------------------- environment

.env: .env.example ## Create the local .env from the committed contract.
	@test -f .env || { cp .env.example .env; \
	  echo "Created .env from .env.example - review its values."; }
	@touch .env

# Services are named explicitly. `base` and `deps` exist only so compose can name
# and cache the intermediate build stages — they carry no command and would start
# and exit. `docs` and `dev` are started on demand by their own targets.
up: .env ## Start the stack (database, application) and wait for health.
	$(COMPOSE) up --detach --wait db app

down: ## Stop the stack, keeping the database volume.
	$(COMPOSE) down --remove-orphans

destroy: ## Stop the stack and DELETE the database volume.
	$(COMPOSE) down --remove-orphans --volumes

logs: ## Follow the logs of every service.
	$(COMPOSE) logs --follow

ps: ## Show the state and health of every service.
	$(COMPOSE) ps

sh: .env ## Open a shell in the dev container.
	$(RUN) bash

build: .env ## Build the production and dev images.
	$(COMPOSE) build $(APP_SERVICE) $(DEV_SERVICE)

# `base` carries the interpreter and uv and nothing else — it deliberately does
# not COPY the manifest, which is what makes it the one stage independent of
# uv.lock. So the source is mounted for this call only, and the container runs as
# the caller so the lockfile lands owned by them.
lock: .env ## Regenerate uv.lock from pyproject.toml.
	$(COMPOSE) run --rm --no-deps \
	  --volume "$(CURDIR):/app" --workdir /app \
	  --user "$(HOST_UID):$(HOST_GID)" \
	  --env UV_CACHE_DIR=/tmp/cache/uv \
	  base uv lock

# ----------------------------------------------------------------- database

migrate: .env ## Apply the migrations.
	$(RUN) python manage.py migrate

makemigrations: .env ## Generate the missing migrations.
	$(RUN) python manage.py makemigrations

superuser: .env ## Create an admin account interactively.
	$(RUN) python manage.py createsuperuser

seed: .env ## Fill the database with demo data.
	$(RUN) python manage.py create_data

psql: .env ## Open a psql session on the development database.
	$(COMPOSE) exec db psql -U $${POSTGRES_USER} -d $${POSTGRES_DB}

# --------------------------------------------------------------------- gates
# Each is runnable alone and does one thing. `ci` composes them without
# reimplementing them.

# The deployment checklist is only meaningful against what production runs. The
# local .env relaxes transport security so a developer can work over plain http;
# PROD_ENV overrides them back, so the gate judges the production configuration
# rather than the developer's machine.
check: .env ## Django system checks, against PRODUCTION values.
	$(RUN_PROD_ENV) python manage.py check --deploy --fail-level WARNING

migrations-check: .env ## Fail if a model changed without its migration.
	$(RUN) python manage.py makemigrations --check --dry-run

lint: .env ## Lint with ruff. Zero warnings.
	$(RUN) ruff check .

format: .env ## Format with ruff, in place.
	$(RUN) ruff format .

format-check: .env ## Fail if the code is not formatted.
	$(RUN) ruff format --check .

typecheck: .env ## Type-check with mypy.
	$(RUN) mypy .

test: .env ## Run the test suite.
	$(RUN) pytest

coverage: .env ## Run the suite with coverage, reported outside the source tree.
	$(RUN) pytest --cov --cov-report=term-missing

ci: format-check lint typecheck check migrations-check coverage docs-build ## The single definition of green.
	@echo "ci: green"

# -------------------------------------------------------------- documentation

docs-build: .env ## Build the documentation site, failing on a broken link.
	$(COMPOSE) run --rm docs mkdocs build --strict

docs: .env ## Serve the documentation site (DOCS_PORT, default 8001).
	$(COMPOSE) up docs

# ---------------------------------------------------------------------- help

help: ## Show this help.
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_.-]+:.*?## / \
	  {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

.PHONY: up down destroy logs ps sh build lock migrate makemigrations superuser \
        seed psql check migrations-check lint format format-check typecheck \
        test coverage ci docs docs-build help

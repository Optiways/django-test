.PHONY: build up down logs migrate makemigrations test shell

build: ## Build docker images
	docker compose build

up: ## Start containers
	docker compose up -d

down: ## Stop containers
	docker compose down

logs: ## Tail container logs
	docker compose logs -f web

migrate: ## Run database migrations
	docker compose exec web python manage.py migrate

makemigrations: ## Create database migrations
	docker compose exec web python manage.py makemigrations

test: ## Run test suite inside container
	docker compose exec web python manage.py test

shell: ## Open Django shell inside web container
	docker compose exec web python manage.py shell

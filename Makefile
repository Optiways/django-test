.PHONY: run
run: ## Run the test server.
	python manage.py runserver_plus

.PHONY: install
install: ## Install the python requirements.
	pip install -r requirements.txt

.PHONY: install-via-uv
install-via-uv: ## Install project dependencies using uv (see the docs at https://docs.astral.sh/uv/)
	uv pip install -r requirements.txt

.PHONY: test
test:
	python manage.py test

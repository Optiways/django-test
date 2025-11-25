run: ## Run the test server.
	python manage.py runserver_plus

migrate: ## Migrate django models.
	python manage.py makemigrations
	python manage.py migrate

superuser: ## Create a superuser.
	python manage.py createsuperuser

install: ## Install the python requirements.
	pip install -r requirements.txt

test: ## Run the tests.
	python manage.py test

run: ## Run the test server.
	python manage.py runserver_plus

install: ## Install the python requirements.
	pip install -r requirements.txt

migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

import_fake_data:
	python manage.py create_data

create_admin:
	python manage.py createsuperuser

test:
	python manage.py test padam_django.apps.fleet.tests


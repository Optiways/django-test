run: ## Run the test server.
	DJANGO_SETTINGS_MODULE=padam_django.settings_local python manage.py runserver_plus

install: ## Install the python requirements.
	pip install -r requirements.txt

migrate: ## Apply database migrations.
	DJANGO_SETTINGS_MODULE=padam_django.settings_local python manage.py migrate

create-superuser: ## Create a Django admin superuser.
	DJANGO_SETTINGS_MODULE=padam_django.settings_local python manage.py createsuperuser

create-data: ## Seed the database with sample buses, drivers, places, users, and shifts.
	DJANGO_SETTINGS_MODULE=padam_django.settings_local python manage.py create_data
	DJANGO_SETTINGS_MODULE=padam_django.settings_local python manage.py create_shifts

create-shifts: ## Create sample bus shifts (use -n to set count, default 5).
	DJANGO_SETTINGS_MODULE=padam_django.settings_local python manage.py create_shifts

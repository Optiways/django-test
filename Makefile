# N: Set the number of test data items to create (default: 5)
#    Example: make create_test_data/buses N=10
N ?= 5

.PHONY: help
help: ## Show this help message.
	@echo "Usage: make [target]"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_/\-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-30s %s\n", $$1, $$2}'
	@echo ""
	@echo "Options:"
	@echo "  N=<number>                    Set the number of test data items to create (default: 5)"
	@echo ""
	@echo "Examples:"
	@echo "  make create_test_data/buses"
	@echo "  make create_test_data/buses N=10"
	@echo "  make create_test_data/drivers N=3"

run: ## Run the test server.
	python manage.py runserver_plus

install: ## Install the python requirements.
	pip install -r requirements.txt

migrate: ## Apply migrations.
	python manage.py migrate

test: ## Run tests.
	python manage.py test

create_test_data: ## Create test data.
	python manage.py create_data

create_test_data/buses: ## Create test data for buses.
	python manage.py create_buses -n $(N)

create_test_data/drivers: ## Create test data for drivers.
	python manage.py create_drivers -n $(N)

create_test_data/places: ## Create test data for places.
	python manage.py create_places -n $(N)

create_test_data/users: ## Create test data for users.
	python manage.py create_users -n $(N)

create_test_data/bus_shifts: ## Create test data for bus shifts.
	python manage.py create_bus_shifts -n $(N)

create_super_user: ## Create a superuser.
	python manage.py createsuperuser
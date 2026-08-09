---
trigger: always_on
---

# Python Execution Constraints

- Python commands, tests, migrations, and scripts in this repository must be executed inside the Docker `web` container.
- When running terminal execution (e.g., executing scripts, running tests, or managing Django):
  - Use `docker compose exec web python manage.py ...` for running commands against active services.
  - Or use `docker compose run --rm web python ...` if services are not already running.
- Ensure all Django management commands and test suites run through the Docker environment.
# List the developer commands
help:
    @just --list

# Run the example application
example:
    python example/manage.py migrate --noinput
    DJANGO_SUPERUSER_PASSWORD=p python example/manage.py createsuperuser \
        --noinput --username="${USER:-}" --email="${USER:-}@mailinator.com" || true
    python example/manage.py runserver

# Run the asynchronous example application
example_async:
    python example/manage.py migrate --noinput
    DJANGO_SUPERUSER_PASSWORD=p python example/manage.py createsuperuser \
        --noinput --username="${USER:-}" --email="${USER:-}@mailinator.com" || true
    daphne example.asgi:application

# Run the test suite for the example application
example_test:
    python example/manage.py test example

# Run the test suite
test:
    DJANGO_SETTINGS_MODULE=tests.settings \
        python -m django test ${TEST_ARGS:-tests}

# Run frontend tests written with Selenium
test_selenium:
    DJANGO_SELENIUM_TESTS=true DJANGO_SETTINGS_MODULE=tests.settings \
        python -m django test ${TEST_ARGS:-tests}

# Run the vitests
test_js:
    npm install
    npm test

# Run the test suite with coverage enabled
coverage:
    python --version
    DJANGO_SETTINGS_MODULE=tests.settings \
        python -b -W always -m coverage run -m django test -v2 ${TEST_ARGS:-tests}
    coverage report
    coverage html
    coverage xml

# Update the English '.po' file
translatable_strings:
    cd debug_toolbar && python -m django makemessages -l en --no-obsolete
    @echo "Please commit changes and run 'tx push -s' (or wait for Transifex to pick them)"

# Download updated '.po' files from Transifex
update_translations:
    tx pull -a --minimum-perc=10
    cd debug_toolbar && python -m django compilemessages

# Update the screenshot in 'README.rst'
screenshot:
    python example/screenshot.py --browser firefox --headless -o example/django-debug-toolbar.png
    optipng example/django-debug-toolbar.png

# List the available recipes.
help:
    @{{ quote(just_executable()) }} --list

# Run the example application.
[group('example')]
example: _prepare_example
    exec python example/manage.py runserver

# Run the example application with Daphne.
[group('example')]
example_async: _prepare_example
    exec daphne example.asgi:application

_prepare_example:
    python example/manage.py migrate --noinput
    -DJANGO_SUPERUSER_PASSWORD=p python example/manage.py createsuperuser \
        --noinput --username="${USER:-}" --email="${USER:-}@mailinator.com"

# Run the test suite for the example application.
[group('testing')]
example_test:
    python example/manage.py test example

# Run the test suite.
[group('testing')]
test:
    DJANGO_SETTINGS_MODULE=tests.settings python -m django test ${TEST_ARGS:-tests}

# Run the frontend tests written with Selenium.
[group('testing')]
test_selenium:
    DJANGO_SELENIUM_TESTS=true DJANGO_SETTINGS_MODULE=tests.settings \
        python -m django test ${TEST_ARGS:-tests}

# Run the JavaScript tests.
[group('testing')]
test_js:
    npm install
    npm test

# Run the test suite and generate coverage reports.
[group('testing')]
coverage:
    python --version
    DJANGO_SETTINGS_MODULE=tests.settings \
        python -b -W always -m coverage run -m django test -v2 ${TEST_ARGS:-tests}
    coverage report
    coverage html
    coverage xml

# Update the English .po file.
[group('translations')]
translatable_strings:
    cd debug_toolbar && python -m django makemessages -l en --no-obsolete
    @echo "Please commit changes and run 'tx push -s' (or wait for Transifex to pick them)"

# Download and compile updated .po files from Transifex.
[group('translations')]
update_translations:
    tx pull -a --minimum-perc=10
    cd debug_toolbar && python -m django compilemessages

# Update the example screenshot in README.rst.
[group('example')]
screenshot:
    python example/screenshot.py --browser firefox --headless -o example/django-debug-toolbar.png
    optipng example/django-debug-toolbar.png

Contributing
============

This is a `Django Commons <https://github.com/django-commons>`_ project. By contributing you agree
to abide by the `Contributor Code of Conduct <https://github.com/django-commons/membership/blob/main/CODE_OF_CONDUCT.md>`_.

Bug reports and feature requests
--------------------------------

You can report bugs and request features in the `bug tracker
<https://github.com/django-commons/django-debug-toolbar/issues>`_.
Please follow the project's `security policy
<https://github.com/django-commons/django-debug-toolbar/security/policy>`_
instead of starting a public discussion about a possible security
vulnerability.

Please search the existing database for duplicates before filing an issue.

Triaging issues
----------------

Any team member of ``@django-commons/django-debug-toolbar`` is able to triage
an issue. For new issues, it's worth verifying if a bug report is an actual
bug. At times, people need help solving a problem on their machine. While not
our responsibility, it's generally kind to try to help them as much as your
time and energy allows. "Unfortunately, I don't have the availability to help
right now." is a perfectly valid response.

Feature requests should be assessed by whether they make the toolbar great for
most people, even if it isn't perfect for everyone. The toolbar shouldn't try
to solve every debugging problem or have a direct integration with all tools.
However, it should seek to be flexible and useful in the Django ecosystem.

For a feature request to be accepted, it needs an advocate on the team. If no
member of ``@django-commons/django-debug-toolbar-committers`` or
``@django-commons/django-debug-toolbar-admins`` is willing to champion and help
maintain the feature, the request can be declined.

If consensus can't be reached in any discussion, the
``@django-commons/django-debug-toolbar-admins`` will make a final decision,
giving priority to the view of the member more involved in the issue.

Closing old issues
^^^^^^^^^^^^^^^^^^^

Closing issues is context dependent. Issues that require a user's help
investigating, but they are unresponsive can be closed sooner rather than
issues that are reasonable feature ideas.

The guidelines for cleaning up stale issues are:

- Support issues can be closed after six months of inactivity
- Bugs that are no longer reproducible can be closed after a year of
  inactivity
- Feature requests should be reconsidered and closed if no longer valid,
  otherwise kept open


Reviewing Pull Requests
------------------------

Any community member is allowed to perform a code review. If a
non-``@django-commons/django-debug-toolbar-committers`` is reviewing the code,
please share what specifically was involved in the code review when sharing
general feedback. This helps the rest of the team know what was checked and how
to value your review properly.

If a member of ``@django-commons/django-debug-toolbar-committers`` and
``@django-commons/django-debug-toolbar-admins`` approves a PR, the expectation
is that they have reviewed the code to the extent they feel it should be
merged.

Any member of ``@django-commons/django-debug-toolbar-committers`` and
``@django-commons/django-debug-toolbar-admins`` is allowed to merge a PR. If a
change is aggressive, large, or potentially controversial, it's recommended to
wait for a second approval. In that case, you should request a review from
``@django-commons/django-debug-toolbar`` and be explicit about what your
concerns are.

We encourage using squash merging to keep the history clean. This has
the additional benefit that contributors do not have to clean up the
commit history when submitting a pull request. This isn't a hard rule: If
keeping individual commits produces a more understandable result feel
free to use rebased commits or even merges. Trust your judgment.

Project priorities
------------------

Maintainers use the `Top Priority label
<https://github.com/django-commons/django-debug-toolbar/issues?q=state%3Aopen%20label%3A%22Top%20Priority%22>`_
to identify issues that are currently most important to the project. The set of
top-priority issues may change as the needs of the project change. Maintainers
add or remove the label as part of triaging issues.

If you want to make a high-impact contribution, this list is a good place to
start.

Discussions
-----------

Use `GitHub Discussions
<https://github.com/django-commons/django-debug-toolbar/discussions>`_ for
open-ended conversations that do not yet require a concrete change to the
project. Choose the category that best fits the conversation:

* **Contributing** for conversations about contributing to the project and for
  contributor meeting announcements and notes.
* **Ideas** for exploring possible changes that don't fit as an issue.
* **Q&A** for questions about using the Debug Toolbar.
* **Show and tell** for sharing talks, tutorials, tools, or other resources
  about using or contributing to the Debug Toolbar.

Contributor discussion meetings
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The project holds contributor discussion meetings when there are topics that
would benefit from real-time conversation. Meetings are announced in the
`Contributing category
<https://github.com/django-commons/django-debug-toolbar/discussions/categories/contributing>`_,
and everyone is welcome to attend. Scheduling details and instructions for
joining are included in the announcement. Notes and action items are shared in
the discussion afterward. Attendees can suggest topics for the agenda in the
meeting discussion or its linked agenda document.

.. _sharing-resources:

Sharing resources
^^^^^^^^^^^^^^^^^

To suggest a resource for the :doc:`resources page <resources>`, open a pull
request adding it directly. Include a link, a short description, the author
or speaker, the publication date, and any other useful details such as the
Django and Debug Toolbar versions covered, the duration, language, or
available captions. If maintainers decide the resource isn't a good fit for
the docs, they may suggest turning it into a post in the `Show and tell
category
<https://github.com/django-commons/django-debug-toolbar/discussions/categories/show-and-tell>`_
instead, for wider awareness.

.. _code:

Code
----

The code is available `on GitHub
<https://github.com/django-commons/django-debug-toolbar>`_. Unfortunately, the
repository contains old and flawed objects, so if you have set
`fetch.fsckObjects
<https://github.com/git/git/blob/0afbf6caa5b16dcfa3074982e5b48e27d452dbbb/Documentation/config.txt#L1381>`_
you'll have to deactivate it for this repository::

    git clone --config fetch.fsckobjects=false https://github.com/django-commons/django-debug-toolbar.git

Once you've obtained a checkout, you should create a virtualenv_ and install
the libraries required for working on the Debug Toolbar::

    $ python -m pip install --group dev --group docs

.. _virtualenv: https://virtualenv.pypa.io/

You can run now run the example application::

    $ DJANGO_SETTINGS_MODULE=example.settings python -m django migrate
    $ DJANGO_SETTINGS_MODULE=example.settings python -m django runserver

For convenience, there's an alias for the second command::

    $ make example

The default password is ``p``, it can be overridden by setting the environment
variable ``DJANGO_SUPERUSER_PASSWORD``.

Look at ``example/settings.py`` for running the example with another database
than SQLite.

Architecture
------------

There is high-level information on how the Django Debug Toolbar is structured
in the :doc:`architecture documentation <architecture>`.

Tests
-----

Once you've set up a development environment as explained above, you can run
the test suite for the versions of Django and Python installed in that
environment using the SQLite database::

    $ make test

You can enable coverage measurement during tests::

    $ make coverage

You can also run the test suite on all supported versions of Django and
Python::

    $ tox

This is strongly recommended before committing changes to Python code.

The test suite includes frontend tests written with Selenium. Since they're
annoyingly slow, they're disabled by default. You can run them as follows::

    $ make test_selenium

or by setting the ``DJANGO_SELENIUM_TESTS`` environment variable::

    $ DJANGO_SELENIUM_TESTS=true make test
    $ DJANGO_SELENIUM_TESTS=true make coverage
    $ DJANGO_SELENIUM_TESTS=true tox

Note that by default, ``tox`` enables the Selenium tests for a single test
environment.  To run the entire ``tox`` test suite with all Selenium tests
disabled, run the following::

    $ DJANGO_SELENIUM_TESTS= tox

.. _testing-other-databases:

Testing against other databases
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

With `Docker <https://docs.docker.com/get-docker/>`_ or
`Podman <https://podman.io/docs/installation>`_ running, set ``DB_IMAGE`` to
have the test runner start a throwaway container for the database. The ``tox``
environment picks the matching database driver::

    $ DB_IMAGE=postgres:17 tox -e py313-dj52-psycopg3
    $ DB_IMAGE=postgis/postgis:17-3.5 tox -e py313-dj52-postgis3
    $ DB_IMAGE=mariadb:11.8 tox -e py313-dj52-mysql

To use ``make test`` instead::

    $ python -m pip install --group postgres
    $ DB_BACKEND=postgresql DB_IMAGE=postgres:17 make test
    $ python -m pip install --group mysql
    $ DB_BACKEND=mysql DB_IMAGE=mariadb:11.8 make test

If you prefer not to use a container or would like to use a database you manage
yourself, leave out ``DB_IMAGE`` and set
``DB_HOST``, ``DB_PORT``, ``DB_NAME``, ``DB_USER`` and ``DB_PASSWORD``
(``tox`` defaults these to a local ``debug_toolbar`` database and user).
For PostgreSQL, create the user and database in a ``psql`` shell::

    psql> CREATE USER debug_toolbar WITH PASSWORD 'debug_toolbar';
    psql> ALTER USER debug_toolbar CREATEDB;
    psql> CREATE DATABASE debug_toolbar;
    psql> GRANT ALL PRIVILEGES ON DATABASE debug_toolbar to debug_toolbar;

For MySQL/MariaDB in a ``mysql`` shell::

    mysql> CREATE DATABASE debug_toolbar;
    mysql> CREATE USER 'debug_toolbar'@'localhost' IDENTIFIED BY 'debug_toolbar';
    mysql> GRANT ALL PRIVILEGES ON debug_toolbar.* TO 'debug_toolbar'@'localhost';
    mysql> GRANT ALL PRIVILEGES ON test_debug_toolbar.* TO 'debug_toolbar'@'localhost';

JavaScript tests
~~~~~~~~~~~~~~~~

The toolbar also ships a JavaScript test suite that runs in a real browser
with `Vitest <https://vitest.dev/>`_ and
`WebdriverIO <https://webdriver.io/>`_. It requires Node.js (see ``engines``
in ``package.json`` for the supported version) and a local install of Chrome
and Firefox. Install the JavaScript dependencies and run the tests with::

    $ npm install
    $ npm test


Style
-----

The Django Debug Toolbar uses `ruff <https://github.com/astral-sh/ruff/>`__ to
format and lint Python code. The toolbar uses `pre-commit
<https://pre-commit.com>`__ to automatically apply our style guidelines when a
commit is made. Set up pre-commit before committing with::

    $ pre-commit install

The minimum Python version in ``pyproject.toml`` applies to
django-debug-toolbar **end users**. Developer tooling (including pre-commit
and the hooks in ``.pre-commit-config.yaml``) runs in their own environments
and may expect a **currently supported** Python version even when the
package still supports older releases. If developer tooling fails with a
Python version error, try a newer supported Python.

If necessary you can bypass pre-commit locally with::

    $ git commit --no-verify

Note that it runs on CI.

To reformat the code manually use::

    $ pre-commit run --all-files


Brand assets
------------

The brand logos live in ``docs/_static/brand/``. The SVG files are the source
of truth. The matching PNGs are generated from them. Whenever you change a logo
SVG, regenerate the PNGs so they stay in sync::

    $ make -C docs regenerate-brand-pngs

This converts each SVG file into a high-resolution (3x) image using Google
Chrome running in the background. You need to have Google Chrome installed on
your computer. If you use Chromium or a different version, set the CHROME
environment variable (for example: CHROME=chromium). The full set of brand
assets is shown in the :doc:`design guidelines <design_guidelines>`.

Typing
------

The Debug Toolbar has been accepting patches which add type hints to the code
base, as long as the types themselves do not cause any problems or obfuscate
the intent.

The maintainers are not committed to adding type hints and are not requiring
new code to have type hints at this time. This may change in the future.


Patches
-------

Please submit `pull requests
<https://github.com/django-commons/django-debug-toolbar/pulls>`_!

The Debug Toolbar includes a limited but growing test suite. If you fix a bug
or add a feature code, please consider adding proper coverage in the test
suite, especially if it has a chance for a regression.

Translations
------------

Translation efforts are coordinated on `Transifex
<https://explore.transifex.com/django-debug-toolbar/django-debug-toolbar/>`_.

Help translate the Debug Toolbar in your language!

Making a release
----------------

Prior to a release, the English ``.po`` file must be updated with ``make
translatable_strings`` and pushed to Transifex. Once translators have done
their job, ``.po`` files must be downloaded with ``make update_translations``.

You will need to
`install the Transifex CLI <https://developers.transifex.com/docs/cli>`_.

To publish a release you have to be a `django-debug-toolbar project lead at
Django Commons <https://github.com/django-commons/django-debug-toolbar>`__.

The release itself requires the following steps:

#. Update supported Python and Django versions:

   - ``pyproject.toml`` options ``requires-python``, ``dependencies``,
     and ``classifiers``
   - ``README.rst``

   Commit.

#. Update the screenshot in ``README.rst``.

   .. code-block:: console

       $ make example/django-debug-toolbar.png

   Commit.

#. Bump version numbers in ``docs/changes.rst``, ``docs/conf.py``,
   ``README.rst``, and ``debug_toolbar/__init__.py``.
   Add the release date to ``docs/changes.rst``. Commit.

#. Tag the new version.

#. Push the commit and the tag.

#. Publish the release from the GitHub actions workflow.

#. **After the publishing completed** edit the automatically created GitHub
   release to include the release notes (you may use GitHub's "Generate release
   notes" button for this).


Building the documentation locally
----------------------------------

The project's documentation is built using `Sphinx <https://www.sphinx-doc.org>`_.
You can generate it locally to preview your changes before submitting a pull
request.


Prerequisites
--------------

Before building the documentation, ensure that all dependencies are installed
as described in :ref:`the setup instructions <code>`.

Additionally, to build the documentation with proper spell checking,
you need to install:

- **Enchant Library** - This is required by the sphinxcontrib-spelling
        extension via the pyenchant package. For detailed installation
        instructions, see the
        `pyenchant installation documentation <https://pyenchant.github.io/pyenchant/install.html#installing-the-enchant-c-library>`_.




Using Tox (Cross-Platform)
------------------------------------

To build the documentation using Tox, run from the project root:

.. code-block:: bash

    tox -e docs -- html

This will generate the HTML files in ``docs/_build/html/``.

You can then open the documentation in your browser:

- **Linux:** ``xdg-open docs/_build/html/index.html``
- **macOS:** ``open docs/_build/html/index.html``
- **Windows:** ``start docs\_build\html\index.html``

*Tox automatically installs the necessary dependencies, so you don’t need
to activate a virtual environment manually.*


Troubleshooting
----------------


If you encounter an error about a missing dependency such as
``sphinx-build: command not found``, ensure that your virtual environment is
activated and all dependencies are installed:

.. code-block:: bash

    pip install --group dev --group docs

Alternatively, you can build the documentation using Tox, which automatically
handles dependencies and environment setup:

.. code-block:: bash

    tox -e docs -- html

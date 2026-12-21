import os
from contextlib import contextmanager

from django.conf import settings
from django.db import connections
from django.test.runner import DiscoverRunner
from testcontainers.community.mysql import MySqlContainer
from testcontainers.community.postgres import PostgresContainer

DB_NAME = "debug_toolbar"
DB_PASSWORD = "debug_toolbar"


def _create_container(vendor, image):
    match vendor:
        case "mysql":
            # The test runner creates and drops the test database, which needs root.
            return MySqlContainer(
                image, username="root", password=DB_PASSWORD, dbname=DB_NAME
            )
        case "postgresql":
            return PostgresContainer(
                image, username="debug_toolbar", password=DB_PASSWORD, dbname=DB_NAME
            )
        case _:
            raise ValueError(f"No database container available for {vendor}")


@contextmanager
def database_container(image):
    # Look for databases that need a docker container to run
    aliases = [
        alias for alias in settings.DATABASES if connections[alias].vendor != "sqlite"
    ]
    if not aliases:
        yield
        return

    # The context manager will wait until the container accepts connections.
    with _create_container(connections[aliases[0]].vendor, image) as container:
        for alias in aliases:
            settings.DATABASES[alias].update(
                {
                    "NAME": container.dbname,
                    "HOST": "127.0.0.1",
                    "PORT": container.get_exposed_port(container.port),
                    "USER": container.username,
                    "PASSWORD": container.password,
                }
            )
        yield


class DockerDatabaseRunner(DiscoverRunner):
    """
    Run the test suite against a throwaway database container when DB_IMAGE
    is set
    Usages:
      DB_BACKEND=postgresql DB_IMAGE=postgres:17 make test
      DB_IMAGE=postgres:17 tox -e py315-djmain-psycopg3
    """

    def run_tests(self, *args, **kwargs):
        if image := os.environ.get("DB_IMAGE"):
            with database_container(image):
                return super().run_tests(*args, **kwargs)
        return super().run_tests(*args, **kwargs)

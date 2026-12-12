import os
import subprocess
import time
from contextlib import contextmanager

from django.conf import settings
from django.db import connections
from django.db.utils import OperationalError
from django.test.runner import DiscoverRunner

DB_NAME = "debug_toolbar"
DB_PASSWORD = "debug_toolbar"
READY_TIMEOUT = 90

VENDOR_CONFIG = {
    "mysql": {
        "port": 3306,
        "user": "root",
        "env": {
            "MYSQL_ROOT_PASSWORD": DB_PASSWORD,
            "MYSQL_DATABASE": DB_NAME,
        },
    },
    "postgresql": {
        "port": 5432,
        "user": "debug_toolbar",
        "env": {
            "POSTGRES_USER": "debug_toolbar",
            "POSTGRES_PASSWORD": DB_PASSWORD,
            "POSTGRES_DB": DB_NAME,
        },
    },
}


def _wait_until_ready(alias):
    connection = connections[alias]
    deadline = time.monotonic() + READY_TIMEOUT
    while True:
        try:
            connection.ensure_connection()
        except OperationalError:
            if time.monotonic() > deadline:
                raise RuntimeError(
                    f"Database container did not become ready within {READY_TIMEOUT}s"
                ) from None
            time.sleep(0.5)
        else:
            connection.close()
            return


@contextmanager
def database_container(image):
    # Look for databases that need a docker container to run
    aliases = [
        alias
        for alias, db in settings.DATABASES.items()
        if connections[alias].vendor != "sqlite"
    ]
    if not aliases:
        yield
        return

    vendor = connections[aliases[0]].vendor
    config = VENDOR_CONFIG[vendor]
    name = f"django-debug-toolbar-test-{os.getpid()}"
    env_args = [
        arg for key, value in config["env"].items() for arg in ("-e", f"{key}={value}")
    ]

    subprocess.run(
        [
            "docker",
            "run",
            "--detach",
            "--name",
            name,
            *env_args,
            "--publish",
            f"127.0.0.1::{config['port']}",
            image,
        ],
        check=True,
    )
    try:
        port = subprocess.check_output(
            [
                "docker",
                "inspect",
                name,
                "--format",
                f'{{{{(index (index .NetworkSettings.Ports "{config["port"]}/tcp") 0).HostPort}}}}',
            ],
            text=True,
        ).strip()

        for alias in aliases:
            settings.DATABASES[alias].update(
                {
                    "NAME": DB_NAME,
                    "HOST": "127.0.0.1",
                    "PORT": port,
                    "USER": config["user"],
                    "PASSWORD": DB_PASSWORD,
                }
            )

        _wait_until_ready(aliases[0])
        yield
    finally:
        subprocess.run(["docker", "rm", "--force", name], check=True)


class DockerDatabaseRunner(DiscoverRunner):
    """
    Run the test suite against a throwaway database container when DB_IMAGE
    is set
    Usages:
      DB_BACKEND=postgresql DB_IMAGE=postgres:17 make test
      DB_IMAGE=postgres:17 tox -e py315-djmain-psycopg3
    """

    def run_tests(self, *args, **kwargs):
        image = os.environ.get("DB_IMAGE")
        if not image:
            return super().run_tests(*args, **kwargs)
        with database_container(image):
            return super().run_tests(*args, **kwargs)

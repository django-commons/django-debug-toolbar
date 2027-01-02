import subprocess
import sys
import unittest
from importlib.util import find_spec
from unittest.mock import call, patch


@unittest.skipUnless(find_spec("selenium"), "Requires Selenium")
class ExampleServerTests(unittest.TestCase):
    def setUp(self):
        from example.screenshot import example_server

        self.example_server = example_server
        self.run_command = self.enterContext(patch("example.screenshot.subprocess.run"))
        self.popen = self.enterContext(patch("example.screenshot.subprocess.Popen"))
        self.sleep = self.enterContext(patch("example.screenshot.sleep"))
        self.proc = self.popen.return_value
        self.proc.poll.return_value = None

    def assert_server_stopped(self):
        self.proc.terminate.assert_called_once_with()
        self.proc.wait.assert_called_once_with(timeout=5)
        self.proc.kill.assert_not_called()

    def test_setup_failure(self):
        self.run_command.side_effect = subprocess.CalledProcessError(1, "just")
        with self.assertRaises(subprocess.CalledProcessError), self.example_server():
            self.fail("The server should not start after failed setup.")
        self.popen.assert_not_called()

    def test_server_cleanup(self):
        with self.example_server():
            self.run_command.assert_called_once_with(
                ["just", "_prepare_example"], check=True
            )
            self.popen.assert_called_once_with(
                [sys.executable, "example/manage.py", "runserver", "--noreload"]
            )
            self.proc.terminate.assert_not_called()
        self.assert_server_stopped()

    def test_server_cleanup_on_error(self):
        with self.assertRaises(ValueError), self.example_server():
            raise ValueError("Screenshot failed")
        self.assert_server_stopped()

    def test_server_cleanup_on_interrupted_startup(self):
        self.sleep.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt), self.example_server():
            self.fail("The server context should not be entered.")
        self.assert_server_stopped()

    def test_early_server_exit(self):
        self.proc.poll.return_value = 1
        with self.assertRaises(RuntimeError), self.example_server():
            self.fail("The server should fail if the process exited.")
        self.proc.terminate.assert_not_called()
        self.proc.kill.assert_not_called()

    def test_server_cleanup_timeout(self):
        self.proc.wait.side_effect = [subprocess.TimeoutExpired("runserver", 5), 0]
        with self.example_server():
            pass
        self.proc.terminate.assert_called_once_with()
        self.proc.kill.assert_called_once_with()
        self.assertEqual(
            self.proc.wait.call_args_list, [call(timeout=5), call(timeout=5)]
        )

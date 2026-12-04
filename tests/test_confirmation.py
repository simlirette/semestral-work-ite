"""Tests for src/confirmation.py.

The window itself is checked by hand (see docs/tests.md). These tests
check the question-and-answer logic by replacing the keyboard input
with a list of prepared answers.
"""

import contextlib
import io
import unittest
from unittest import mock

from src.confirmation import ask_confirmation
from src.parser import parse_system


def answers(*replies):
    """Return a fake `input` function that gives the replies in order."""
    remaining = iter(replies)
    # Each call gives the next prepared answer, like a user typing them one by one.
    return lambda _prompt: next(remaining)


class TestAskConfirmation(unittest.TestCase):
    """The user confirms or rejects the interpreted equation."""

    def setUp(self):
        self.system = parse_system("y'' + 3y' = u")
        # No window during the tests: open_window is replaced by a function that does nothing.
        patcher = mock.patch("src.confirmation.open_window", return_value=None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def confirm(self, *replies):
        """Run the confirmation without printing."""
        with contextlib.redirect_stdout(io.StringIO()):
            return ask_confirmation(self.system, ask=answers(*replies))

    def test_yes(self):
        self.assertTrue(self.confirm("y"))
        self.assertTrue(self.confirm(" YES "))

    def test_no(self):
        self.assertFalse(self.confirm("n"))

    def test_asks_again_after_invalid_answer(self):
        self.assertTrue(self.confirm("maybe", "", "y"))

    def test_prints_the_equations(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            ask_confirmation(self.system, ask=answers("y"))
        self.assertIn("u(t) - 3", output.getvalue())



if __name__ == "__main__":
    unittest.main()

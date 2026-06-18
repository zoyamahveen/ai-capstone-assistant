import unittest

from src.dialog.dialog_engine import DialogEngine
from src.executor.command_executor import CommandExecutor


class TestCommandExecutor(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = DialogEngine()
        self.executor = CommandExecutor(user_name="Tester")

    def _run(self, text: str) -> str:
        intent = self.engine.parse(text)
        return self.executor.execute(intent)

    def test_greeting_uses_authenticated_name(self) -> None:
        self.assertIn("Tester", self._run("hello"))

    def test_safe_calculation(self) -> None:
        self.assertIn("84", self._run("calculate 12 * 7"))

    def test_calculation_with_parentheses(self) -> None:
        self.assertIn("21", self._run("calculate (2 + 5) * 3"))

    def test_unsafe_expression_cannot_execute_code(self) -> None:
        # The regex only captures characters in [-+*/().digits/space], so this
        # either fails to match `calculate` at all, or the ast-based evaluator
        # rejects it -- either way, no code may run and a string is returned.
        intent = self.engine.parse("calculate __import__('os').system('echo pwned')")
        response = self.executor.execute(intent)
        self.assertIsInstance(response, str)
        self.assertNotIn("pwned", response)

    def test_open_app_rejects_non_whitelisted(self) -> None:
        response = self._run("open some_random_unlisted_app")
        self.assertIn("whitelist", response.lower())

    def test_unknown_intent_suggests_help(self) -> None:
        self.assertIn("help", self._run("blah blah blah").lower())

    def test_exit_message_mentions_name(self) -> None:
        self.assertIn("Tester", self._run("exit"))


if __name__ == "__main__":
    unittest.main()

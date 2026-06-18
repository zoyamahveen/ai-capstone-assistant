import unittest

from src.dialog.dialog_engine import DialogEngine


class TestDialogEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = DialogEngine()

    def test_greeting(self) -> None:
        self.assertEqual(self.engine.parse("hello there").name, "greeting")
        self.assertEqual(self.engine.parse("Good morning!").name, "greeting")

    def test_exit_variants(self) -> None:
        for text in ["bye", "quit", "exit now", "goodbye"]:
            self.assertEqual(self.engine.parse(text).name, "exit")

    def test_calculate_extracts_expression(self) -> None:
        intent = self.engine.parse("calculate 12 * 7")
        self.assertEqual(intent.name, "calculate")
        self.assertIn("expr", intent.entities)
        self.assertIn("12", intent.entities["expr"])

    def test_search_extracts_query(self) -> None:
        intent = self.engine.parse("search for capstone project ideas")
        self.assertEqual(intent.name, "search_web")
        self.assertEqual(intent.entities.get("query"), "capstone project ideas")

    def test_open_app_extracts_app_name(self) -> None:
        intent = self.engine.parse("open notepad")
        self.assertEqual(intent.name, "open_app")
        self.assertEqual(intent.entities.get("app"), "notepad")

    def test_time_and_date(self) -> None:
        self.assertEqual(self.engine.parse("what's the time").name, "time")
        self.assertEqual(self.engine.parse("what's the date").name, "date")

    def test_unknown_for_gibberish(self) -> None:
        intent = self.engine.parse("xyzzy plugh zorkmid")
        self.assertEqual(intent.name, "unknown")

    def test_supported_intents_nonempty(self) -> None:
        self.assertGreater(len(self.engine.supported_intents), 0)


if __name__ == "__main__":
    unittest.main()

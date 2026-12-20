import json
import tempfile
import unittest
from pathlib import Path

from json_table import flatten, to_csv, to_markdown
from json_table.cli import main

DATA = [
    {"id": 1, "user": {"name": "مؤمن", "city": "القاهرة"}, "tags": ["a", "b"]},
    {"id": 2, "user": {"name": "سارة"}, "active": True},
]


class TestFlatten(unittest.TestCase):
    def test_nested_keys(self):
        self.assertEqual(flatten({"a": {"b": 1}}), {"a.b": 1})

    def test_list_of_scalars_joined(self):
        self.assertEqual(flatten({"tags": ["x", "y"]}), {"tags": "x, y"})

    def test_list_of_objects_kept_as_json(self):
        self.assertIn('"a"', flatten({"items": [{"a": 1}]})["items"])

    def test_scalar(self):
        self.assertEqual(flatten(5), {"value": 5})


class TestRender(unittest.TestCase):
    def test_markdown_header(self):
        table = to_markdown(DATA)
        self.assertIn("| id |", table)
        self.assertIn("user.name", table)

    def test_rows_and_missing_keys(self):
        rows = to_markdown(DATA).splitlines()[2:]
        self.assertEqual(len(rows), 2)
        self.assertIn("| 2 |", rows[1])

    def test_pipe_escaped(self):
        self.assertIn("\\|", to_markdown([{"a": "x|y"}]))

    def test_csv_output(self):
        text = to_csv(DATA)
        self.assertTrue(text.startswith("id,user.name"))
        self.assertEqual(len(text.strip().splitlines()), 3)

    def test_empty_list(self):
        self.assertEqual(to_markdown([]), "")

    def test_invalid_shape(self):
        with self.assertRaises(ValueError):
            to_markdown([1, 2])


class TestCli(unittest.TestCase):
    def test_file_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.json"
            path.write_text(json.dumps(DATA, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(main([str(path)]), 0)

    def test_bad_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{oops", encoding="utf-8")
            self.assertEqual(main([str(path)]), 1)

    def test_missing_file(self):
        self.assertEqual(main(["/tmp/no-such.json"]), 2)


if __name__ == "__main__":
    unittest.main()

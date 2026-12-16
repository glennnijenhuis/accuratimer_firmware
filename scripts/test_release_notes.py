import unittest

from release_notes import check_notes, markdown


def entry(v, **extra):
    e = {"version": v, "date": "2026-12-16", "nl": ["Nieuw."], "en": ["New."]}
    e.update(extra)
    return e


class ReleaseNotesTest(unittest.TestCase):
    def test_ok(self):
        notes = {"firmware": [entry("v3.2.0", es=["Nuevo."]), entry("v3.1.0")]}
        self.assertEqual(check_notes(notes, ["v3.2.0", "v3.1.0", "v3.0.1"]), [])

    def test_required_from_3_1(self):
        problems = check_notes({"firmware": [entry("v3.1.0")]}, ["v3.2.0", "v3.1.0", "v2.0.1"])
        self.assertEqual(problems, ["v3.2.0 is in version.json but has no release notes"])

    def test_order_langs_and_fields(self):
        notes = {"firmware": [
            entry("v3.1.0"),
            entry("v3.2.0", en=[], date="16-12-2026", extra=1),
        ]}
        problems = check_notes(notes, [])
        self.assertTrue(any("newest version must come first" in p for p in problems))
        self.assertTrue(any("en must be a non-empty list" in p for p in problems))
        self.assertTrue(any("date must be" in p for p in problems))
        self.assertTrue(any("unknown field" in p for p in problems))

    def test_markdown(self):
        text = markdown({"firmware": [entry("v3.1.0")]}, "v3.1.0")
        self.assertIn("- Nieuw.", text)
        self.assertIn("- New.", text)
        self.assertIsNone(markdown({"firmware": []}, "v3.1.0"))


if __name__ == "__main__":
    unittest.main()

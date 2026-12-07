"""
Tests for sorting.py.  Run with:   python -m unittest -v

sorted() is used ONLY here, to check my Merge Sort's answers
(the project rules allow built-ins for validating results in tests).
"""

import random
import unittest

from sorting import (Stop, generate_random, merge_sort_steps, parse_input,
                     render_frame_html)


def make(pairs):
    """[("A", 3), ("B", 5)] -> list of Stops."""
    return [Stop(name, crowd, i) for i, (name, crowd) in enumerate(pairs)]


def expected(stops):
    """Reference answer: descending by crowd, ties keep input order."""
    return sorted(stops, key=lambda s: (-s.crowd, s.order))


class TestMergeSort(unittest.TestCase):

    def check(self, stops):
        result, frames, _ = merge_sort_steps(stops)
        self.assertEqual(result, expected(stops))
        return result, frames

    def test_typical(self):
        self.check(make([("Stauffer", 42), ("Goodwin", 17), ("ARC", 55),
                         ("JDUC", 8), ("Leonard", 30)]))

    def test_single_stop(self):
        result, frames = self.check(make([("Only", 10)]))
        self.assertEqual(len(result), 1)
        self.assertEqual(len(frames), 2)          # start + done

    def test_two_stops(self):
        self.check(make([("A", 1), ("B", 2)]))

    def test_already_sorted_descending(self):
        self.check(make([("A", 50), ("B", 40), ("C", 30), ("D", 20)]))

    def test_reverse_order(self):
        self.check(make([("A", 1), ("B", 2), ("C", 3), ("D", 4), ("E", 5)]))

    def test_all_equal_is_stable(self):
        stops = make([("A", 7), ("B", 7), ("C", 7), ("D", 7)])
        result, _ = self.check(stops)
        self.assertEqual([s.name for s in result], ["A", "B", "C", "D"])

    def test_ties_keep_input_order(self):
        stops = make([("A", 5), ("B", 9), ("C", 5), ("D", 9), ("E", 5)])
        result, _ = self.check(stops)
        self.assertEqual([s.name for s in result], ["B", "D", "A", "C", "E"])

    def test_zero_counts(self):
        self.check(make([("A", 0), ("B", 3), ("C", 0)]))

    def test_does_not_change_input(self):
        stops = make([("A", 1), ("B", 3), ("C", 2)])
        before = list(stops)
        merge_sort_steps(stops)
        self.assertEqual(stops, before)

    def test_many_random_lists(self):
        rng = random.Random(121)
        for _ in range(300):
            n = rng.randint(1, 20)
            stops = make([(f"S{i}", rng.randint(0, 10)) for i in range(n)])
            self.check(stops)

    def test_every_frame_is_a_permutation(self):
        # While merging, each frame must show every stop exactly once.
        stops = make([("A", 4), ("B", 9), ("C", 1), ("D", 9), ("E", 3)])
        _, frames, _ = merge_sort_steps(stops)
        want = sorted(s.order for s in stops)
        for frame in frames:
            self.assertEqual(sorted(s.order for s in frame["array"]), want)

    def test_comparisons_at_most_n_log_n(self):
        stops = generate_random(16, seed=1)
        _, _, comparisons = merge_sort_steps(stops)
        self.assertLessEqual(comparisons, 16 * 4)   # n log2 n = 64


class TestParseInput(unittest.TestCase):

    def test_valid(self):
        stops = parse_input("Stauffer Library, 42\n\n  Goodwin Hall ,17  ")
        self.assertEqual([(s.name, s.crowd) for s in stops],
                         [("Stauffer Library", 42), ("Goodwin Hall", 17)])

    def test_name_with_comma(self):
        stops = parse_input("Union St, Main Gate, 12")
        self.assertEqual(stops[0].name, "Union St, Main Gate")

    def test_errors(self):
        bad_inputs = [
            "",                     # empty
            "   \n  ",              # only spaces
            "Stauffer 42",          # no comma
            ", 5",                  # no name
            "Stauffer, many",       # not a number
            "Stauffer, 4.5",        # not a whole number
            "Stauffer, -3",         # negative
            "Stauffer, 999999",     # too large
            "\n".join(f"S{i}, 1" for i in range(21)),   # too many stops
        ]
        for text in bad_inputs:
            with self.subTest(text=text[:20]):
                with self.assertRaises(ValueError):
                    parse_input(text)


class TestHelpers(unittest.TestCase):

    def test_generate_random(self):
        stops = generate_random(8, seed=3)
        self.assertEqual(len(stops), 8)
        self.assertEqual(len({s.name for s in stops}), 8)   # unique names

    def test_render_escapes_html(self):
        stops = make([("<b>X</b>", 3)])
        _, frames, _ = merge_sort_steps(stops)
        page = render_frame_html(frames[0], 1, len(frames))
        self.assertNotIn("<b>X</b>", page)
        self.assertIn("&lt;b&gt;X&lt;/b&gt;", page)


if __name__ == "__main__":
    unittest.main()

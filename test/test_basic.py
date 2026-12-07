"""Small sanity checks for the helper functions used in build_dataset.py."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from build_dataset import count_plies, expected_score, opening_key, time_to_seconds  # noqa: E402


class ExpectedScoreTests(unittest.TestCase):
    def test_equal_ratings_give_half(self):
        self.assertAlmostEqual(expected_score(1500, 1500), 0.5)

    def test_stronger_player_expected_to_win(self):
        self.assertGreater(expected_score(1900, 1500), 0.9)

    def test_weaker_player_expected_to_lose(self):
        self.assertLess(expected_score(1500, 1900), 0.1)


class MovetextTests(unittest.TestCase):
    def test_opening_key_strips_move_numbers_and_result(self):
        self.assertEqual(opening_key("1. e4 e5 2. Nf3 Nc6 3. Bb5 1-0"), "e4 e5 Nf3 Nc6")

    def test_count_plies(self):
        self.assertEqual(count_plies("1. e4 e5 2. Nf3 1-0"), 3)


class TimeTests(unittest.TestCase):
    def test_single_digit_hour_sorts_before_ten(self):
        self.assertLess(time_to_seconds("9:53:37 GMT+0000"),
                        time_to_seconds("10:00:00 GMT+0000"))


if __name__ == "__main__":
    unittest.main()

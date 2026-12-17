"""Tests for the pillow-text tournament engine."""

import os
import tempfile
import unittest

import main


class GateTests(unittest.TestCase):
    def test_winner_passes_gate(self):
        winner = main.choose_winner()
        self.assertTrue(main.validate(winner))
        self.assertLessEqual(len(winner), 140)
        self.assertTrue(winner.endswith("."))
        self.assertNotIn("\n", winner)

    def test_all_candidates_pass_gate(self):
        for line in main.CANDIDATES:
            self.assertTrue(main.validate(line), line)

    def test_validate_rejects_bad_lines(self):
        self.assertFalse(main.validate(""))
        self.assertFalse(main.validate("   "))
        self.assertFalse(main.validate("No closing period"))
        self.assertFalse(main.validate("Two\nlines."))
        self.assertFalse(main.validate("x" * 141 + "."))


class TournamentTests(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(main.choose_winner(), main.choose_winner())
        self.assertEqual(main.ranked(), main.ranked())

    def test_winner_is_top_scored(self):
        board = main.ranked()
        self.assertEqual(board[0][1], main.choose_winner())
        scores = [pair[0] for pair in board]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_worn_lines_lose(self):
        worn = "Just sleep on it, find my cold side, and everything will feel fluffier in the morning."
        self.assertLess(main.score(worn), main.score(main.choose_winner()))

    def test_generic_line_loses(self):
        generic = "I am tired and I wish you would go to sleep already tonight."
        self.assertLess(main.score(generic), main.score(main.choose_winner()))

    def test_field_is_substantial_and_original_sized(self):
        self.assertGreaterEqual(len(main.CANDIDATES), 30)
        self.assertEqual(len(set(main.CANDIDATES)), len(main.CANDIDATES))

    def test_winner_wins_by_a_margin(self):
        board = main.ranked()
        self.assertGreater(board[0][0], board[1][0])

    def test_winner_is_pillow_specific(self):
        winner = main.choose_winner().lower()
        self.assertTrue(
            any(marker in winner for marker in main.PILLOW_SPECIFIC), winner
        )
        for worn in main.WORN_PHRASES:
            self.assertNotIn(worn, winner)

    def test_winner_word_count_in_sweet_spot(self):
        words = main.choose_winner().split()
        self.assertTrue(12 <= len(words) <= 25, words)


class OutputTests(unittest.TestCase):
    def test_write_entry(self):
        winner = main.choose_winner()
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "nested", "entry.txt")
            written = main.write_entry(winner, output_path=target)
            self.assertEqual(written, target)
            with open(target, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), winner + "\n")

    def test_write_entry_fallback(self):
        winner = main.choose_winner()
        with tempfile.TemporaryDirectory() as tmp:
            fallback = os.path.join(tmp, "entry.txt")
            # A path whose parent is a file cannot be created: forces fallback.
            blocker = os.path.join(tmp, "blocker")
            with open(blocker, "w", encoding="utf-8") as handle:
                handle.write("x")
            impossible = os.path.join(blocker, "entry.txt")
            written = main.write_entry(
                winner, output_path=impossible, fallback_path=fallback
            )
            self.assertEqual(written, fallback)
            with open(fallback, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), winner + "\n")


if __name__ == "__main__":
    unittest.main()

"""Offline unit tests for HandCricket game engine and CLI helpers."""

from __future__ import annotations

import random
import unittest
from unittest.mock import patch

import hand_cricket as hc


class TestHandCricket(unittest.TestCase):
    def test_validate_play(self) -> None:
        for val in range(7):
            self.assertEqual(hc.validate_play(val), val)
        for bad in (-1, 7, 99):
            with self.assertRaises(ValueError):
                hc.validate_play(bad)

    def test_perform_toss_deterministic(self) -> None:
        self.assertIn(hc.perform_toss(random.Random(1)), {"human", "computer"})
        self.assertEqual(
            hc.perform_toss(random.Random(42)),
            hc.perform_toss(random.Random(42)),
        )

    def test_play_ball_scoring_and_out(self) -> None:
        hit = hc.play_ball(1, 4, 2, "human", 10)
        self.assertFalse(hit.is_out)
        self.assertEqual(hit.runs_scored, 4)
        self.assertEqual(hit.total_runs, 14)

        comp_hit = hc.play_ball(2, 1, 6, "computer", 5)
        self.assertFalse(comp_hit.is_out)
        self.assertEqual(comp_hit.runs_scored, 6)
        self.assertEqual(comp_hit.total_runs, 11)

        wicket = hc.play_ball(3, 3, 3, "human", 14)
        self.assertTrue(wicket.is_out)
        self.assertEqual(wicket.runs_scored, 0)
        self.assertEqual(wicket.total_runs, 14)

    def test_determine_winner(self) -> None:
        self.assertEqual(hc.determine_winner(20, 15), "human")
        self.assertEqual(hc.determine_winner(10, 12), "computer")
        self.assertEqual(hc.determine_winner(18, 18), "tie")

    def test_play_innings_stops_on_target_chase(self) -> None:
        # Force computer choices to 1 by seeding or mocking choice
        rng = random.Random(0)
        with patch.object(rng, "choice", return_value=1):
            innings = hc.play_innings(
                "human",
                max_balls=6,
                target=10,
                get_human_choice=lambda _b, _r, _t: 6,
                rng=rng,
            )
        self.assertTrue(innings.target_reached)
        self.assertFalse(innings.is_out)
        self.assertEqual(innings.runs, 12)
        self.assertEqual(innings.balls_played, 2)

    def test_play_innings_stops_on_wicket(self) -> None:
        rng = random.Random(0)
        with patch.object(rng, "choice", return_value=5):
            innings = hc.play_innings(
                "human",
                max_balls=6,
                target=None,
                get_human_choice=lambda _b, _r, _t: 5,
                rng=rng,
            )
        self.assertTrue(innings.is_out)
        self.assertEqual(innings.runs, 0)
        self.assertEqual(innings.balls_played, 1)

    def test_run_match_end_to_end_deterministic(self) -> None:
        plays = iter([4, 6, 2, 1, 3, 5, 0, 2, 4, 1, 6, 3])
        result = hc.run_match(
            max_balls=6,
            rng=random.Random(7),
            get_human_choice=lambda _b, _r, _t: next(plays, 2),
            get_human_role=lambda: "bat",
        )
        self.assertIn(result.winner, {"human", "computer", "tie"})
        self.assertGreaterEqual(result.first_innings.balls_played, 1)
        self.assertGreaterEqual(result.second_innings.balls_played, 1)

    def test_prompt_helpers_recover_from_invalid_input(self) -> None:
        with patch("builtins.input", side_effect=["abc", "9", "4"]):
            self.assertEqual(hc._prompt_play(1, 0, None), 4)
        with patch("builtins.input", side_effect=["invalid", "2"]):
            self.assertEqual(hc._prompt_role(), "bowl")

    def test_invalid_balls_rejected(self) -> None:
        with self.assertRaises(ValueError):
            hc.play_innings(
                "human",
                max_balls=0,
                get_human_choice=lambda _b, _r, _t: 1,
            )


if __name__ == "__main__":
    unittest.main()

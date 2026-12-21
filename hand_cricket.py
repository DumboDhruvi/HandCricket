"""Pure game engine and interactive CLI for HandCricket."""

from __future__ import annotations

import argparse
import random
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

VALID_PLAYS = (0, 1, 2, 3, 4, 5, 6)
Role = Literal["bat", "bowl"]
Winner = Literal["human", "computer", "tie"]


@dataclass(frozen=True)
class BallOutcome:
    """Result of a single delivery."""

    ball_number: int
    human_choice: int
    computer_choice: int
    is_out: bool
    runs_scored: int
    total_runs: int


@dataclass(frozen=True)
class InningsResult:
    """Summary of a completed batting or bowling innings."""

    batting_side: Literal["human", "computer"]
    runs: int
    balls_played: int
    is_out: bool
    target_reached: bool
    history: list[BallOutcome]


@dataclass(frozen=True)
class MatchResult:
    """Complete result of a HandCricket match."""

    toss_winner: Literal["human", "computer"]
    human_batted_first: bool
    first_innings: InningsResult
    second_innings: InningsResult
    winner: Winner


def validate_play(value: int) -> int:
    """Validate that a delivery choice is an integer in 0..6."""
    if value not in VALID_PLAYS:
        raise ValueError(f"Play must be an integer between 0 and 6, got {value}.")
    return value


def perform_toss(rng: random.Random | None = None) -> Literal["human", "computer"]:
    """Flip the coin to decide who wins the toss."""
    generator = rng or random.Random()
    return "human" if generator.choice([0, 1]) == 1 else "computer"


def play_ball(
    ball_number: int,
    human_choice: int,
    computer_choice: int,
    batting_side: Literal["human", "computer"],
    current_runs: int,
) -> BallOutcome:
    """Resolve one delivery according to HandCricket rules."""
    validate_play(human_choice)
    validate_play(computer_choice)

    is_out = human_choice == computer_choice
    if is_out:
        runs_scored = 0
    else:
        runs_scored = human_choice if batting_side == "human" else computer_choice

    return BallOutcome(
        ball_number=ball_number,
        human_choice=human_choice,
        computer_choice=computer_choice,
        is_out=is_out,
        runs_scored=runs_scored,
        total_runs=current_runs + runs_scored,
    )


def determine_winner(human_runs: int, computer_runs: int) -> Winner:
    """Determine match outcome from final innings totals."""
    if human_runs > computer_runs:
        return "human"
    if computer_runs > human_runs:
        return "computer"
    return "tie"


def play_innings(
    batting_side: Literal["human", "computer"],
    *,
    max_balls: int = 6,
    target: int | None = None,
    get_human_choice: Callable[[int, int, int | None], int],
    rng: random.Random | None = None,
) -> InningsResult:
    """Play a single innings until max_balls, wicket, or target is chased."""
    if max_balls <= 0:
        raise ValueError("max_balls must be positive.")

    generator = rng or random.Random()
    runs = 0
    is_out = False
    target_reached = False
    history: list[BallOutcome] = []

    for ball_num in range(1, max_balls + 1):
        human_choice = validate_play(get_human_choice(ball_num, runs, target))
        computer_choice = generator.choice(VALID_PLAYS)
        outcome = play_ball(ball_num, human_choice, computer_choice, batting_side, runs)
        history.append(outcome)
        runs = outcome.total_runs

        if outcome.is_out:
            is_out = True
            break
        if target is not None and runs >= target:
            target_reached = True
            break

    return InningsResult(
        batting_side=batting_side,
        runs=runs,
        balls_played=len(history),
        is_out=is_out,
        target_reached=target_reached,
        history=history,
    )


def run_match(
    *,
    max_balls: int = 6,
    rng: random.Random | None = None,
    get_human_choice: Callable[[int, int, int | None], int],
    get_human_role: Callable[[], Role],
    on_event: Callable[[str], None] | None = None,
) -> MatchResult:
    """Run a full two-innings HandCricket match."""
    emit = on_event or (lambda _msg: None)
    generator = rng or random.Random()

    toss_winner = perform_toss(generator)
    emit(f"Toss winner: {toss_winner.capitalize()}!")

    if toss_winner == "human":
        human_role = get_human_role()
    else:
        comp_role: Role = generator.choice(["bat", "bowl"])
        human_role = "bowl" if comp_role == "bat" else "bat"
        emit(f"Computer chose to {comp_role} first.")

    human_batted_first = human_role == "bat"
    first_side: Literal["human", "computer"] = "human" if human_batted_first else "computer"
    second_side: Literal["human", "computer"] = "computer" if human_batted_first else "human"

    emit(f"\n--- 1st Innings: {first_side.capitalize()} batting ({max_balls} balls) ---")
    first_innings = play_innings(
        first_side,
        max_balls=max_balls,
        target=None,
        get_human_choice=get_human_choice,
        rng=generator,
    )
    target = first_innings.runs + 1
    emit(
        f"End of 1st innings: {first_side.capitalize()} scored {first_innings.runs} "
        f"in {first_innings.balls_played} ball(s). Target is {target}."
    )

    emit(f"\n--- 2nd Innings: {second_side.capitalize()} chasing {target} ---")
    second_innings = play_innings(
        second_side,
        max_balls=max_balls,
        target=target,
        get_human_choice=get_human_choice,
        rng=generator,
    )

    human_runs = first_innings.runs if human_batted_first else second_innings.runs
    computer_runs = second_innings.runs if human_batted_first else first_innings.runs
    winner = determine_winner(human_runs, computer_runs)

    return MatchResult(
        toss_winner=toss_winner,
        human_batted_first=human_batted_first,
        first_innings=first_innings,
        second_innings=second_innings,
        winner=winner,
    )


def _prompt_play(ball_num: int, runs: int, target: int | None) -> int:
    status = f"Ball {ball_num} | Score: {runs}"
    if target is not None:
        status += f" | Need {max(target - runs, 0)} more"
    print(status)
    while True:
        raw = input("Enter your play (0-6): ").strip()
        try:
            value = int(raw)
            return validate_play(value)
        except ValueError:
            print("Invalid input. Please enter an integer from 0 to 6.")


def _prompt_role() -> Role:
    while True:
        raw = input("Choose (1: bat first, 2: bowl first): ").strip().lower()
        if raw in {"1", "bat"}:
            return "bat"
        if raw in {"2", "bowl"}:
            return "bowl"
        print("Invalid choice. Enter 1 (bat) or 2 (bowl).")


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for playing HandCricket."""
    parser = argparse.ArgumentParser(description="Play HandCricket against the computer.")
    parser.add_argument(
        "--balls",
        type=int,
        default=6,
        help="Maximum number of balls per innings (default: 6).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional RNG seed for reproducible matches.",
    )
    args = parser.parse_args(argv)

    if args.balls <= 0:
        parser.error("--balls must be a positive integer.")

    rng = random.Random(args.seed)
    print("Welcome to HandCricket!")
    try:
        result = run_match(
            max_balls=args.balls,
            rng=rng,
            get_human_choice=_prompt_play,
            get_human_role=_prompt_role,
            on_event=print,
        )
    except (EOFError, KeyboardInterrupt):
        print("\nMatch aborted.")
        return 1

    print("\n=== Match Summary ===")
    print(f"1st Innings ({result.first_innings.batting_side}): {result.first_innings.runs}")
    print(f"2nd Innings ({result.second_innings.batting_side}): {result.second_innings.runs}")
    if result.winner == "human":
        print("You won the match!")
    elif result.winner == "computer":
        print("Computer won the match!")
    else:
        print("It's a tie!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

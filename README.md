# 🏏 HandCricket

[![CI](https://github.com/DumboDhruvi/HandCricket/actions/workflows/ci.yml/badge.svg)](https://github.com/DumboDhruvi/HandCricket/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)

A clean, zero-dependency Python CLI implementation of the classic **HandCricket** game against the computer — complete with toss, batting/bowling innings, target chasing, tie handling, input validation, and a deterministic testable game engine.

---

## Rules

1. **Toss:** A coin flip decides who chooses to **bat** or **bowl** first.
2. **Each Ball:** Both player and computer pick a number from `0` to `6`.
   - If both numbers match → **OUT!** The innings ends immediately.
   - Otherwise → the batting side scores its chosen number as runs.
3. **Target Chase:** The second innings chases `first_innings_runs + 1` within the configured ball limit.
4. **Result:** Higher total wins; equal totals end in a tie.

---

## Quickstart

```bash
git clone https://github.com/DumboDhruvi/HandCricket.git
cd HandCricket

# Play a standard 6-ball match
python3 main.py

# Customize innings length or use a deterministic seed
python3 main.py --balls 12 --seed 42
```

---

## Project Structure

```text
hand_cricket.py                 # Pure game engine & interactive CLI
main.py                         # Entry point delegating to hand_cricket.main()
tests/test_hand_cricket.py      # Zero-dependency unittest suite
.github/workflows/ci.yml        # GitHub Actions CI (py_compile + unittest)
pyproject.toml                  # Project metadata
LICENSE                         # MIT License
```

---

## Running Tests

```bash
python3 -m py_compile hand_cricket.py main.py tests/test_hand_cricket.py
python3 -m unittest discover tests -v
```

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

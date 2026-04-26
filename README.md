# Sudoku Solver — OOP Coursework

Python Sudoku solver demonstrating all four OOP pillars, Factory Method and Singleton patterns, file I/O, and unit testing.

## Quick start

```bash
python main.py          # Interactive CLI
python -m unittest discover tests   # Run 34 unit tests
```

## Structure

| File | OOP concept |
|---|---|
| `models/cell.py` | Encapsulation |
| `models/board.py` | Composition |
| `models/game.py` | Aggregation |
| `solvers/base_solver.py` | Abstraction |
| `solvers/backtracking.py` | Inheritance, Polymorphism |
| `solvers/constraint.py` | Inheritance, Polymorphism |
| `patterns/factory.py` | Factory Method pattern |
| `utils/file_manager.py` | Singleton pattern, File I/O |
| `tests/test_sudoku.py` | 34 unit tests (unittest) |

## Requirements

Python 3.10+. No third-party packages.

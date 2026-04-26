# Sudoku Solver — OOP Coursework Report

## Table of Contents

1. [Introduction](#introduction)
2. [Body / Analysis](#body--analysis)
3. [Results and Summary](#results-and-summary)
4. [Resources](#resources)

---

## Introduction

### What is this application?

This project implements a **Sudoku Solver** in Python using Object-Oriented Programming principles. The application can load Sudoku puzzles of varying difficulty, solve them automatically using one of two algorithms, display the board in the terminal, and save/load puzzles and solutions to CSV files.

A Sudoku puzzle is a 9×9 grid partially filled with digits 1–9. The goal is to fill every empty cell so that each row, column, and 3×3 box contains all digits from 1 to 9 without repetition.

### How to run the program

**Prerequisites:** Python 3.10 or higher (no third-party packages required).

```bash
# Clone the repository
git clone https://github.com/<your-username>/sudoku-solver.git
cd sudoku-solver

# Run the interactive menu
python main.py

# Run all unit tests
python -m unittest discover tests
```

### How to use the program

When started, the program presents two menus:

1. **Difficulty selection** — choose Easy, Medium, Hard, or Empty.
2. **Solver selection** — choose BacktrackingSolver or ConstraintSolver.

After that, a text menu allows the user to:

- Display the current board state.
- Solve the puzzle (result is printed automatically).
- Save the puzzle and solution to a timestamped CSV file in `output/`.
- Load a puzzle from an existing CSV file.

---

## Body / Analysis

### Project structure

```
sudoku_solver/
├── main.py                  # Entry point / CLI menu
├── models/
│   ├── cell.py              # SudokuCell  — Encapsulation
│   ├── board.py             # SudokuBoard — Composition
│   └── game.py              # SudokuGame  — Aggregation
├── solvers/
│   ├── base_solver.py       # BaseSolver  — Abstraction
│   ├── backtracking.py      # BacktrackingSolver — Inheritance, Polymorphism
│   └── constraint.py        # ConstraintSolver   — Inheritance, Polymorphism
├── patterns/
│   └── factory.py           # PuzzleFactory — Factory Method pattern
├── utils/
│   └── file_manager.py      # FileManager — Singleton pattern, File I/O
├── tests/
│   └── test_sudoku.py       # 34 unit tests (unittest framework)
└── output/                  # Auto-created; holds saved CSV files
```

---

### OOP Pillar 1 — Encapsulation

**What it is:** Bundling data (attributes) and the methods that operate on them into a single class, and restricting direct access to internal state through access modifiers and properties.

**How it works:** In Python, name-mangling (`__attribute`) makes attributes private. Properties (`@property`, `@setter`) expose controlled read/write access with built-in validation logic.

**How it is used:** `SudokuCell` stores its digit as `__value` and its fixed status as `__is_fixed`. Both are private. External code reads and writes the digit only through the `value` property, which enforces two rules: a fixed (given) cell cannot be overwritten, and only digits 0–9 are accepted.

```python
# models/cell.py

class SudokuCell:
    def __init__(self, value: int = 0, is_fixed: bool = False) -> None:
        self.__value: int = value       # Private — cannot be accessed as cell.__value
        self.__is_fixed: bool = is_fixed

    @property
    def value(self) -> int:
        return self.__value

    @value.setter
    def value(self, val: int) -> None:
        if self.__is_fixed:
            raise ValueError("Cannot modify a fixed (given) cell.")
        if not 0 <= val <= 9:
            raise ValueError(f"Value must be 0–9, got {val}.")
        self.__value = val
```

Without encapsulation a solver could accidentally overwrite a clue cell or write an illegal digit — the property prevents both silently.

---

### OOP Pillar 2 — Abstraction

**What it is:** Hiding implementation details behind a clean interface. Callers interact with an abstraction (the interface) and are shielded from the complexity underneath.

**How it works:** Python's `abc` module provides `ABC` (Abstract Base Class) and `@abstractmethod`. A class that inherits from `ABC` and declares an `@abstractmethod` cannot be instantiated — only its concrete subclasses can, after they implement every abstract method.

**How it is used:** `BaseSolver` declares `solve() -> bool` as abstract. Any class that inherits from `BaseSolver` is forced to provide a concrete implementation of `solve()`. `SudokuGame` holds a reference typed as `BaseSolver` — it calls `solver.solve()` without caring whether the object is a `BacktrackingSolver` or a `ConstraintSolver`.

```python
# solvers/base_solver.py

from abc import ABC, abstractmethod

class BaseSolver(ABC):
    def __init__(self, board: SudokuBoard) -> None:
        self._board = board
        self._steps = 0

    @abstractmethod
    def solve(self) -> bool:
        """Subclasses must implement this with a concrete algorithm."""
```

This means adding a third solver in the future (e.g. `DancingLinksSolver`) requires only writing one new class — no changes to `SudokuGame` or any other caller.

---

### OOP Pillar 3 — Inheritance

**What it is:** A class (child) deriving structure and behaviour from another class (parent), and optionally overriding or extending it.

**How it works:** Using `class Child(Parent)`. The child receives all non-private attributes and methods from the parent. `super().__init__()` calls the parent constructor to initialise the shared state.

**How it is used:** Both `BacktrackingSolver` and `ConstraintSolver` inherit from `BaseSolver`. They reuse `__init__`, the `steps` property, and the `board` property without repeating code. Each overrides only `solve()` with a different algorithm.

```python
# solvers/backtracking.py

class BacktrackingSolver(BaseSolver):   # Inherits from BaseSolver
    def __init__(self, board: SudokuBoard) -> None:
        super().__init__(board)         # Reuses parent __init__

    def solve(self) -> bool:            # Overrides abstract method
        empty = self._board.find_empty()
        if empty is None:
            return True
        row, col = empty
        for num in range(1, 10):
            if self._board.is_valid_placement(row, col, num):
                self._board.set_value(row, col, num)
                self._steps += 1        # Uses inherited _steps attribute
                if self.solve():
                    return True
                self._board.set_value(row, col, 0)
        return False
```

`ConstraintSolver` is a second child with a completely different `solve()` body (constraint propagation + backtracking) but the same inherited interface.

---

### OOP Pillar 4 — Polymorphism

**What it is:** The ability to treat objects of different concrete types through a common interface, with each object responding to the same call in its own way.

**How it works:** When `game.solve()` calls `self.__solver.solve()`, Python dispatches to whichever concrete class `__solver` actually is at runtime. The caller never checks the type — it relies on the shared `BaseSolver` interface.

**How it is used:** `SudokuGame` accepts any `BaseSolver` in its constructor. The solver can even be replaced at runtime through the `solver` property setter:

```python
# models/game.py

class SudokuGame:
    def solve(self) -> bool:
        # Calls solve() on whichever concrete solver was injected —
        # BacktrackingSolver or ConstraintSolver — without knowing which.
        return self.__solver.solve()

    @solver.setter
    def solver(self, new_solver: BaseSolver) -> None:
        self.__solver = new_solver      # Swap at runtime — no other code changes
```

A test demonstrates this directly:

```python
# tests/test_sudoku.py

def test_solver_can_be_swapped(self):
    new_solver = ConstraintSolver(new_board)
    self.game.solver = new_solver               # Swap — Polymorphism
    self.assertIsInstance(self.game.solver, ConstraintSolver)
```

---

### Composition and Aggregation

**Composition** — `SudokuBoard` owns its `SudokuCell` objects. The cells are created inside `__build_cells()` at construction time and cannot exist without the board. This is a *strong* ownership relationship.

```python
# models/board.py

class SudokuBoard:
    def __init__(self, grid=None):
        self.__cells = self.__build_cells(grid)   # Board creates its own cells

    def __build_cells(self, grid):
        return [
            [SudokuCell(grid[r][c] if grid else 0,
                        is_fixed=(grid[r][c] != 0 if grid else False))
             for c in range(self.SIZE)]
            for r in range(self.SIZE)
        ]
```

**Aggregation** — `SudokuGame` holds references to a `SudokuBoard`, a `BaseSolver`, and a `FileManager`, but did not create them. They are passed in through the constructor and can outlive the game object. This is a *weak* ownership relationship.

```python
# models/game.py

class SudokuGame:
    def __init__(self, board, solver, file_manager=None):
        self.__board = board            # Aggregated — not created here
        self.__solver = solver          # Aggregated — not created here
        self.__file_manager = file_manager or FileManager()
```

---

### Design Pattern — Factory Method

**What it is:** A creational pattern that delegates object construction to a dedicated factory, hiding the details of how objects are built from callers.

**Why Factory Method?** Creating a `SudokuBoard` requires a specific 9×9 grid for each difficulty. Without a factory every caller would need to embed raw grid data inline — a maintenance problem. The factory centralises that data and offers a single, stable API: `PuzzleFactory.create("hard")`.

**Why not Singleton?** Singleton ensures only one instance exists globally. We need many independent boards (one per game session), so Singleton does not fit.

**Why not Builder?** Builder is for constructing complex objects step-by-step with many optional parts. A Sudoku board has no optional construction steps — the grid is always the same shape.

```python
# patterns/factory.py

class PuzzleFactory:
    _PUZZLES = {
        "easy":   [[5,3,0,...], ...],
        "medium": [[0,0,0,...], ...],
        "hard":   [[0,0,0,...], ...],
    }

    @staticmethod
    def create(difficulty: str = "easy") -> SudokuBoard:
        key = difficulty.lower()
        if key not in PuzzleFactory._PUZZLES:
            raise ValueError(f"Unknown difficulty '{difficulty}'.")
        return SudokuBoard(PuzzleFactory._PUZZLES[key])
```

Usage in `main.py`:

```python
board = PuzzleFactory.create("hard")   # Caller never sees the raw grid
```

---

### Design Pattern — Singleton (FileManager)

`FileManager` is also a pattern implementation. Only one instance exists — guaranteed by overriding `__new__`:

```python
# utils/file_manager.py

class FileManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            os.makedirs("output", exist_ok=True)
        return cls._instance
```

All parts of the application call `FileManager()` and receive the same shared object, preventing race conditions on file writes and ensuring the output directory is created exactly once.

---

### Reading from file and writing to file

`FileManager` handles all I/O using the built-in `csv` module:

**Writing** — `save_result()` writes the original puzzle grid, the solved grid, solver name, step count, and timestamp into a single CSV file inside `output/`.

**Reading** — `load_puzzle()` reads a 9-row CSV and returns a `list[list[int]]`, which can be passed directly to `SudokuBoard()`.

```python
# Save
path = fm.save_result(puzzle_grid, solution_grid, "BacktrackingSolver", 4208)
# → output/result_20260424_020000.csv

# Load
grid = fm.load_puzzle("output/result_20260424_020000.csv")
board = SudokuBoard(grid)
```

---

### Testing

All core classes are covered by 34 unit tests written with the `unittest` framework.

```bash
python -m unittest discover tests
# Ran 34 tests in 0.177s — OK
```

Test categories:

| Class | Tests | What is verified |
|---|---|---|
| `SudokuCell` | 7 | Encapsulation: private access, setter validation, fixed-cell guard |
| `SudokuBoard` | 9 | Composition, placement validity, empty-cell search |
| `BacktrackingSolver` | 3 | Solves puzzle, counts steps, inherits `board` property |
| `ConstraintSolver` | 3 | Same contract as Backtracking via Polymorphism |
| `PuzzleFactory` | 5 | All difficulties created, invalid difficulty raises |
| `FileManager` | 4 | Singleton identity, save + load round-trip, error handling |
| `SudokuGame` | 3 | Solve returns True, solver swap (Polymorphism), save to file |

---

## Results and Summary

### Results

- All four OOP pillars are demonstrated in separate, clearly named classes: `SudokuCell` (Encapsulation), `BaseSolver` (Abstraction), `BacktrackingSolver` / `ConstraintSolver` (Inheritance + Polymorphism), `SudokuBoard` (Composition), and `SudokuGame` (Aggregation).
- Two design patterns are implemented: **Factory Method** (`PuzzleFactory`) for board creation and **Singleton** (`FileManager`) for centralised I/O.
- The constraint-propagation solver (`ConstraintSolver`) solves easy puzzles in significantly fewer steps than the pure backtracking solver by eliminating impossible digits before searching, demonstrating the practical value of combining OOP design with algorithm selection.
- The biggest challenge was ensuring the `ConstraintSolver` correctly restores board state during backtracking without corrupting the constraint-propagation state — this required careful separation of the propagation and search phases.
- 34 unit tests provide regression coverage; all pass with a runtime of under 200 ms, making the test suite fast enough to run before every commit.

### Conclusions

This coursework produced a fully functional Sudoku solver that applies all four OOP pillars, two design patterns, file I/O, and comprehensive unit testing. The Factory Method pattern made it straightforward to add new puzzle difficulties; the abstract `BaseSolver` interface made it equally straightforward to add the second solver algorithm without touching existing code. Future extensions could include: a graphical user interface (e.g. using `tkinter`), puzzle generation (random valid Sudoku creation), difficulty rating by counting the number of empty cells left after constraint propagation, and web API exposure via `FastAPI` so the solver can be called from a browser front-end.

---

## Resources

- [PEP8 Style Guide](https://peps.python.org/pep-0008/)
- [Python `abc` module](https://docs.python.org/3/library/abc.html)
- [Python `unittest` framework](https://docs.python.org/3/library/unittest.html)
- [Python `csv` module](https://docs.python.org/3/library/csv.html)
- [Design Patterns — Refactoring Guru](https://refactoring.guru/design-patterns)
- [Markdown syntax](https://www.markdownguide.org/basic-syntax/)
- [Clean Code in Python — book](https://www.packtpub.com/product/clean-code-in-python/9781800560215)
- [Pro Git Book](https://git-scm.com/book/en/v2)

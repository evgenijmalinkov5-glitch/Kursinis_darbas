"""
FileManager module.
Demonstrates:
  - Singleton pattern: only one FileManager instance exists at runtime.
    All parts of the application share the same object, which centralises
    all I/O logic and prevents accidental parallel file writes.
  - File I/O requirement: save puzzles to CSV and load them back.
"""

from __future__ import annotations

import csv
import os
from datetime import datetime


class FileManager:
    """Handles all file I/O for the Sudoku application.

    Singleton pattern:
      __new__ checks whether an instance already exists.  If it does, the
      existing object is returned instead of creating a new one.  This
      guarantees a single, shared I/O manager throughout the program.

    Why Singleton here?
      - File writes from multiple objects to the same path risk corruption.
      - Centralising I/O means output directory management happens once.
      - Simpler than passing a manager reference everywhere.

    Why not Factory or Builder?
      - Factory creates *different* objects for each call (many boards).
      - Builder assembles a complex object step-by-step.
      Neither fits the "exactly one shared manager" requirement.
    """

    _instance: FileManager | None = None

    def __new__(cls) -> FileManager:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._output_dir = "output"
            os.makedirs(cls._instance._output_dir, exist_ok=True)
        return cls._instance

    # ------------------------------------------------------------------
    # Writing
    # ------------------------------------------------------------------

    def save_puzzle(
        self,
        grid: list[list[int]],
        label: str = "puzzle",
    ) -> str:
        """Save a 9×9 grid to a timestamped CSV file.

        Args:
            grid: The 9×9 integer grid to save.
            label: Filename prefix (e.g. 'solution', 'puzzle').

        Returns:
            The full path to the written file.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{label}_{timestamp}.csv"
        filepath = os.path.join(self._output_dir, filename)

        with open(filepath, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerows(grid)

        return filepath

    def save_result(
        self,
        puzzle: list[list[int]],
        solution: list[list[int]],
        solver_name: str,
        steps: int,
    ) -> str:
        """Save both the original puzzle and its solution to one CSV.

        The file format is:
          - Row 0: 'puzzle'
          - Rows 1–9: puzzle grid
          - Row 10: 'solution'
          - Rows 11–19: solution grid
          - Row 20: metadata line (solver name, steps, timestamp)

        Args:
            puzzle: Original unsolved 9×9 grid.
            solution: Solved 9×9 grid.
            solver_name: Name of the solver used.
            steps: Number of cell assignments made by the solver.

        Returns:
            Path of the written file.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(self._output_dir, f"result_{timestamp}.csv")

        with open(filepath, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["puzzle"])
            writer.writerows(puzzle)
            writer.writerow(["solution"])
            writer.writerows(solution)
            writer.writerow(["solver", solver_name, "steps", steps, "timestamp", timestamp])

        return filepath

    # ------------------------------------------------------------------
    # Reading
    # ------------------------------------------------------------------

    def load_puzzle(self, filepath: str) -> list[list[int]]:
        """Load a 9×9 puzzle from a CSV file.

        The file must contain exactly 9 rows, each with 9 comma-separated
        digits (0 = empty cell).

        Args:
            filepath: Path to the CSV file.

        Returns:
            A 9×9 list of integers.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file does not contain a valid 9×9 grid.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Puzzle file not found: {filepath}")

        grid: list[list[int]] = []
        with open(filepath, "r", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            for row in reader:
                if len(row) == 9:
                    try:
                        grid.append([int(v) for v in row])
                    except ValueError as exc:
                        raise ValueError(
                            f"Non-integer value in puzzle file: {exc}"
                        ) from exc

        if len(grid) != 9:
            raise ValueError(
                f"Expected 9 rows, found {len(grid)} in '{filepath}'."
            )
        return grid

"""
analytics.py — numpy + pandas + lambda functions
"""

import numpy as np
import pandas as pd

class Analytics:

    @staticmethod
    def get_stats(scores: list) -> dict:
        """numpy descriptive statistics."""
        arr = np.array(scores, dtype=float)
        return {
            "count":  int(np.size(arr)),
            "mean":   round(float(np.mean(arr)),   2),
            "highest":round(float(np.max(arr)),    2),
            "lowest": round(float(np.min(arr)),    2),
            "std":    round(float(np.std(arr)),    2),
        }

    @staticmethod
    def assign_grade(score: float) -> str:
        """Lambda used as a mapping function."""
        grade_fn = lambda s: (
            "A+" if s >= 90 else
            "A"  if s >= 80 else
            "B"  if s >= 65 else
            "C"  if s >= 50 else
            "F"
        )
        return grade_fn(score)

    @staticmethod
    def build_report(data: list) -> pd.DataFrame:
        """
        Build a pandas DataFrame from progress data.
        Applies lambda for grade and pass/fail columns.
        """
        if not data:
            return pd.DataFrame()

        # Convert sqlite3.Row objects to dictionaries for proper DataFrame creation
        df = pd.DataFrame([dict(row) for row in data])

        # lambda applied via .apply()
        df["grade"]  = df["score"].apply(lambda s: Analytics.assign_grade(float(s)))
        df["result"] = df["score"].apply(lambda s: "Pass" if float(s) >= 40 else "Fail")

        return df.sort_values("score", ascending=False)

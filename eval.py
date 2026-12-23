"""Retrieval check.  Run: python eval.py"""
from config import MIN_SCORE
from rag import retrieve

# (question, text that a correct chunk must contain)
ANSWERABLE = [
    ("How do I freeze the header row?", "Freeze Panes"),
    ("Which file type stores macros?", ".xlsm"),
    ("How to show 00125 with leading zeros?", "00000"),
    ("Highlight duplicate values", "COUNTIF($A$2:$A$100,$A2)>1"),
    ("Why does =-2^2 give 4 or -4?", "unary negation"),
    ("What does $A1 mean?", "Column A fixed"),
    ("Exact lookup formula", "XLOOKUP(E2"),
    ("How do I create an Excel table?", "Ctrl+T"),
    ("Remove non-breaking spaces", "CHAR(160)"),
    ("PivotTable shows count instead of sum", "Sum shows Count"),
    ("Which chart for a time trend?", "time trend"),
    ("Difference between append and merge", "UNION ALL"),
    ("Measure vs calculated column", "Calculated column"),
    ("What is Goal Seek?", "Goal Seek finds"),
    ("How to open the VBA editor?", "Alt+F11"),
    ("What does #SPILL! mean?", "#SPILL!"),
]
UNANSWERABLE = ["Who won the last cricket world cup?", "Recipe for paneer tikka",
                "What is the capital of Japan?", "Explain Newton's laws"]

hits = mrr = 0.0
lowest = 1.0
for question, expected in ANSWERABLE:
    results = retrieve(question, k=5)
    rank = next((i for i, (_, t) in enumerate(results, 1) if expected in t), 0)
    hits += 0 < rank <= 3
    mrr += 1 / rank if rank else 0
    lowest = min(lowest, results[0][0])
    if not 0 < rank <= 3:
        print("MISS:", question)

highest = max(retrieve(q, k=1)[0][0] for q in UNANSWERABLE)
print(f"Hit@3: {hits / len(ANSWERABLE):.0%}   MRR@5: {mrr / len(ANSWERABLE):.3f}")
print(f"Lowest top score (Excel): {lowest:.2f}   Highest (off-topic): {highest:.2f}")
print(f"Current MIN_SCORE: {MIN_SCORE}")

import itertools
import pandas as pd

amounts = [5244.26, 7866.39, 8041.21, 9393.56, 15732.88, 23424.51, 35661.0, 42391.13, 44217.79, 44978.55, 66772.36, 68403.06, 70850.86, 75674.74, 76165.92, 85656.32, 100515.08, 102726.4, 115156.02, 119657.09, 122366.18, 132068.77, 134449.79, 148312.13, 171212.09, 186958.03, 205662.58, 227251.48, 231621.7, 252554.96, 329887.31, 341240.0, 443129.3, 457999.13, 593196.26, 599049.65, 625990.42, 742107.09, 898827.61, 1020142.11, 1294013.52, 5976598.76]

credits = [81461.35, 70223.0, 439329.03, 74572.09, 1.0, 558951.23, 148399.53]

print("Checking combinations...")
# For each credit, check if any subset of amounts sums to it (up to size 3 for simplicity)
for c in credits:
    found = False
    for r in range(1, 4):
        for combo in itertools.combinations(amounts, r):
            if abs(sum(combo) - c) < 0.01:
                print(f"Match for {c}: {combo}")
                found = True
                break
        if found:
            break
print("Done")

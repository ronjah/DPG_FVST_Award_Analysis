import csv
import re
import sys
import numpy as np
import matplotlib.pyplot as plt

# ---- Read filename from command line ----
if len(sys.argv) != 2:
    print("Usage: python analyze_votes.py <votes.csv>")
    sys.exit(1)

file = sys.argv[1]


categories = [
    "Overall Impression",
    "Structure and Comprehensibility",
    "Visual Representation",
    "Presentation and Discussion Skills",
]

pattern = r"(.+): (.+): (.+)"

# ---- Read header ----
with open(file, newline="") as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = list(reader)

# ---- Detect candidates ----
candidates = {}

for i, col in enumerate(header):

    if col == "User":
        continue

    m = re.match(pattern, col)
    if not m:
        continue

    contribution, name, category = m.groups()

    if category == "Date":
        continue

    key = "{} - {}".format(contribution, name)

    if key not in candidates:
        candidates[key] = {}

    candidates[key][category] = i


results = {}

# ---- Compute scores ----
for cand, cols in candidates.items():

    totals = []
    category_values = {c: [] for c in categories}

    for row in rows:

        scores = []

        for cat in categories:
            if cat in cols:
                val = row[cols[cat]].strip()
                if val != "":
                    val = int(val)
                    scores.append(val)
                    category_values[cat].append(val)

        if scores:
            totals.append(sum(scores))

    if totals:
        avg = sum(totals) / float(len(totals))
    else:
        avg = 0

    results[cand] = {
        "totals": totals,
        "categories": category_values,
        "average": avg
    }

# ---- Ranking ----
ranking = sorted(results.items(), key=lambda x: x[1]["average"], reverse=True)

print("\n=== Candidate Ranking ===")

for i, (cand, res) in enumerate(ranking, 1):
    print("{}: {}  avg={:.2f}  votes={}".format(
        i, cand, res["average"], len(res["totals"]))
    )

# ---- Plotting ----
for cand, res in ranking:

    totals = res["totals"]
    cat_vals = res["categories"]

    fig, axes = plt.subplots(1,2, figsize=(12,4))
    fig.suptitle(cand)

    # total score histogram
    axes[0].hist(totals, bins=np.arange(3.5,21.5,1), edgecolor="black")
    axes[0].set_title("Total Score Distribution")
    axes[0].set_xlabel("Score (4–20)")
    axes[0].set_ylabel("Votes")
    axes[0].set_xticks(range(4,21))

    # category histograms
    colors = ["blue","orange","green","red"]

    for cat,color in zip(categories,colors):

        vals = cat_vals[cat]

        axes[1].hist(
            vals,
            bins=np.arange(0.5,6.5,1),
            alpha=0.5,
            label=cat,
            color=color,
            edgecolor="black"
        )

    axes[1].set_title("Category Scores")
    axes[1].set_xlabel("Score (1–5)")
    axes[1].set_ylabel("Votes")
    axes[1].set_xticks(range(1,6))
    axes[1].legend()

    plt.tight_layout()
    plt.show()

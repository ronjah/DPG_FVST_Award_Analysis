import csv
import re
import sys
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------
# Command line argument
# ---------------------------

if len(sys.argv) != 2:
    print("Usage: python analyze_votes.py <votes.csv>")
    sys.exit(1)

file = sys.argv[1]

# ---------------------------
# Voting categories
# ---------------------------

categories = [
    "Overall Impression",
    "Structure and Comprehensibility",
    "Visual Representation",
    "Presentation and Discussion Skills",
]

pattern = r"(.+): (.+): (.+)"

# ---------------------------
# Read CSV
# ---------------------------

with open(file, newline="") as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = list(reader)

# ---------------------------
# Detect candidates
# ---------------------------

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


# ---------------------------
# Compute scores
# ---------------------------

results = {}

for cand, cols in candidates.items():

    totals = []

    for row in rows:

        scores = []

        for cat in categories:

            if cat in cols:
                val = row[cols[cat]].strip()

                if val != "":
                    scores.append(int(val))

        if scores:
            totals.append(sum(scores))

    if len(totals) == 0:
        continue

    totals = np.array(totals)

    avg = np.mean(totals)
    std = np.std(totals, ddof=1)

    # 95% confidence interval
    ci = 1.96 * std / np.sqrt(len(totals))

    results[cand] = {
        "totals": totals,
        "average": avg,
        "ci": ci,
        "votes": len(totals)
    }

# ---------------------------
# Ranking
# ---------------------------

ranking = sorted(results.items(), key=lambda x: x[1]["average"], reverse=True)

print("\n=== Candidate Ranking ===")

for i, (cand, res) in enumerate(ranking, 1):
    print("{}: {}  avg={:.2f}  votes={}".format(
        i, cand, res["average"], res["votes"])
    )

winner = ranking[0][0]

print("\nWinner:", winner)

# ---------------------------
# Prepare plotting data
# ---------------------------

names = [r[0] for r in ranking]
means = [r[1]["average"] for r in ranking]
errors = [r[1]["ci"] for r in ranking]

colors = ["gold" if n == winner else "skyblue" for n in names]

# ---------------------------
# Figure layout
# ---------------------------

fig = plt.figure(figsize=(14,8))

# ---- Ranking bar chart ----

ax1 = plt.subplot2grid((2,1),(0,0))

y = np.arange(len(names))

ax1.barh(
    y,
    means,
    xerr=errors,
    color=colors,
    edgecolor="black",
    capsize=5
)

ax1.set_yticks(y)
ax1.set_yticklabels(names)

ax1.invert_yaxis()

ax1.set_xlabel("Average Score (max 20)")
ax1.set_title("Audience Award Ranking")

ax1.grid(axis="x", linestyle="--", alpha=0.5)

# ---- Score distributions ----

ax2 = plt.subplot2grid((2,1),(1,0))

for cand, res in ranking:

    jitter = np.random.normal(0,0.03,len(res["totals"]))

    x = np.full_like(res["totals"], means[names.index(cand)])

    ax2.scatter(
        res["totals"],
        np.random.normal(names.index(cand),0.05,len(res["totals"])),
        alpha=0.6
    )

ax2.set_xlabel("Total Score")
ax2.set_ylabel("Candidate index")
ax2.set_title("Distribution of Individual Vote Scores")
ax2.set_xlim(4,20)

plt.tight_layout()
plt.show()

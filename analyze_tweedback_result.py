import csv
import re
import sys
import numpy as np
import matplotlib.pyplot as plt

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

# -----------------------
# Read CSV
# -----------------------

with open(file, newline="") as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = list(reader)

# -----------------------
# Detect candidates
# -----------------------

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


# -----------------------
# Compute scores
# -----------------------

results = {}

talk_count = 0
poster_count = 0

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

    if not totals:
        continue

    totals = np.array(totals)

    avg = np.mean(totals)
    std = np.std(totals, ddof=1)

    results[cand] = {
        "totals": totals,
        "average": avg,
        "std": std,
        "votes": len(totals)
    }

    if cand.startswith("Talk"):
        talk_count += 1
    elif cand.startswith("Poster"):
        poster_count += 1


# -----------------------
# Ranking
# -----------------------

ranking = sorted(results.items(), key=lambda x: x[1]["average"], reverse=True)

print("\n=== Candidate Ranking ===\n")

for i, (cand, res) in enumerate(ranking, 1):

    print(
        "{}: {} (avg = {:.2f} ± {:.2f}, votes = {})".format(
            i,
            cand,
            res["average"],
            res["std"],
            res["votes"]
        )
    )

winner = ranking[0][0]

print("\nWinner:", winner)

# -----------------------
# Voting statistics
# -----------------------

num_candidates = len(ranking)
votes_per_candidate = [r[1]["votes"] for r in ranking]

total_votes = sum(votes_per_candidate)

print("\n=== Voting statistics ===\n")

print("Number of candidates:", num_candidates)
print("Number of talks:", talk_count)
print("Number of posters:", poster_count)
print("Total votes:", total_votes)
print("Maximum votes for a candidate:", max(votes_per_candidate))
print("Minimum votes for a candidate:", min(votes_per_candidate))


# -----------------------
# Violin plot
# -----------------------

names = [r[0] for r in ranking]
data = [r[1]["totals"] for r in ranking]

fig, ax = plt.subplots(figsize=(12, max(6, len(names)*0.35)))

parts = ax.violinplot(
    data,
    vert=False,
    showmeans=True,
    showextrema=True
)

# highlight winner
for i, body in enumerate(parts['bodies']):
    if i == 0:
        body.set_facecolor("gold")
    else:
        body.set_facecolor("skyblue")
    body.set_edgecolor("black")
    body.set_alpha(0.8)

ax.set_yticks(np.arange(1, len(names)+1))
ax.set_yticklabels(names)

ax.set_xlabel("Total Score (4–20)")
ax.set_title("Audience Award Voting Results")

ax.invert_yaxis()
ax.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.show()

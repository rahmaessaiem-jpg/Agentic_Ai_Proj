
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "evaluation/results/answer_quality_scores.csv"
)

average = df.groupby("system")["total_25"].mean()

print("Average quality scores:")
print(average)

average.plot(kind="bar", figsize=(7, 5))

plt.title("Classical RAG vs Agentic RAG - Answer Quality")
plt.ylabel("Average score / 25")
plt.ylim(0, 25)
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    "evaluation/results/quality_comparison.png",
    dpi=300
)

plt.show()

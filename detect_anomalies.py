# Finds unusual minutes in the stats made by the C++ parser.
# I used Isolation Forest because it doesn't need labelled data,
# it just learns what normal minutes look like.

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("output/minute_stats.csv")
features = ["requests", "error_rate", "avg_latency", "unique_ips"]

# scale so that big numbers (requests) don't matter more than small ones (error_rate)
X = StandardScaler().fit_transform(df[features])

# contamination = how much of the data I expect to be anomalies (about 3%)
model = IsolationForest(contamination=0.03, random_state=42)
df["anomaly"] = model.fit_predict(X)
df["anomaly"] = df["anomaly"].map({1: 0, -1: 1})   # 1 = anomaly


# simple reason for each anomaly
avg = df[df["anomaly"] == 0][features].mean()


def find_reason(row):
    if row["requests"] > 2 * avg["requests"]:
        return "Traffic spike"
    if row["error_rate"] > 3 * avg["error_rate"]:
        return "High error rate"
    if row["avg_latency"] > 2 * avg["avg_latency"]:
        return "Slow responses"
    return "Unusual"


df["reason"] = ""
df.loc[df["anomaly"] == 1, "reason"] = df[df["anomaly"] == 1].apply(find_reason, axis=1)

df.to_csv("output/results.csv", index=False)

# check against the problems I added in the generator
labels = pd.read_csv("data/labels.csv")
df["real_problem"] = df["minute"].isin(labels["minute"]).astype(int)

caught = ((df["anomaly"] == 1) & (df["real_problem"] == 1)).sum()
false_alarms = ((df["anomaly"] == 1) & (df["real_problem"] == 0)).sum()
total_problems = df["real_problem"].sum()

print("anomalies found:", df["anomaly"].sum())
print(f"caught {caught} of {total_problems} problem minutes")
print("false alarms:", false_alarms)
print("precision:", round(caught / df["anomaly"].sum(), 3))
print("recall:   ", round(caught / total_problems, 3))
print()
print(df[df["anomaly"] == 1]["reason"].value_counts())

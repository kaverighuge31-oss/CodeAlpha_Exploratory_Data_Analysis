
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy.stats import ttest_ind

# --------------------------------------------------
# 1. LOAD DATASET
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "StudentsPerformance.csv"

df = pd.read_csv(DATA_FILE)

print("=" * 60)
print("STUDENTS PERFORMANCE - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# --------------------------------------------------
# 2. MEANINGFUL QUESTIONS BEFORE ANALYSIS
# --------------------------------------------------

questions = [
    "1. Which subject has the highest average score?",
    "2. Do male and female students perform differently?",
    "3. Does test preparation relate to better performance?",
    "4. Are there any unusually high or low student scores?",
    "5. Does the dataset contain missing values, duplicates or invalid marks?"
]

print("\nRESEARCH QUESTIONS:")
for question in questions:
    print(question)

# --------------------------------------------------
# 3. EXPLORE DATA STRUCTURE
# --------------------------------------------------

print("\nFIRST FIVE ROWS:")
print(df.head())

print("\nDATASET SHAPE:")
print(df.shape)

print("\nDATASET INFORMATION:")
df.info()

print("\nCOLUMN DATA TYPES:")
print(df.dtypes)

print("\nDESCRIPTIVE STATISTICS:")
print(df.describe())

print("\nUNIQUE VALUES IN CATEGORICAL COLUMNS:")
categorical_columns = df.select_dtypes(include="str").columns

for column in categorical_columns:
    print(f"\n{column}:")
    print(df[column].value_counts())

# --------------------------------------------------
# 4. DATA QUALITY CHECKS
# --------------------------------------------------

print("\nDATA QUALITY CHECKS")

print("\nMissing values:")
print(df.isnull().sum())

print("\nTotal missing values:", df.isnull().sum().sum())

print("\nDuplicate rows:", df.duplicated().sum())

score_columns = ["math score", "reading score", "writing score"]

print("\nChecking score values outside the valid range (0-100):")

for column in score_columns:
    invalid = df[(df[column] < 0) | (df[column] > 100)]
    print(f"{column}: {len(invalid)} invalid values")

# --------------------------------------------------
# 5. CREATE AVERAGE SCORE
# --------------------------------------------------

df["average score"] = df[score_columns].mean(axis=1)

print("\nOVERALL SUBJECT AVERAGES:")
print(df[score_columns].mean())

print("\nOVERALL STUDENT AVERAGE:")
print(round(df["average score"].mean(), 2))

# --------------------------------------------------
# 6. ANALYSE PERFORMANCE BY GENDER
# --------------------------------------------------

print("\nAVERAGE SCORES BY GENDER:")
gender_analysis = df.groupby("gender")[score_columns].mean()
print(gender_analysis.round(2))

# --------------------------------------------------
# 7. ANALYSE TEST PREPARATION
# --------------------------------------------------

print("\nAVERAGE SCORES BY TEST PREPARATION:")
preparation_analysis = df.groupby(
    "test preparation course"
)[score_columns].mean()

print(preparation_analysis.round(2))

# --------------------------------------------------
# 8. TREND AND PATTERN ANALYSIS
# --------------------------------------------------

print("\nSUBJECT WITH HIGHEST AVERAGE SCORE:")

subject_averages = df[score_columns].mean()
highest_subject = subject_averages.idxmax()

print(
    f"{highest_subject}: "
    f"{subject_averages[highest_subject]:.2f}"
)

print("\nCORRELATION BETWEEN SUBJECT SCORES:")
correlation = df[score_columns].corr()
print(correlation.round(2))

# --------------------------------------------------
# 9. OUTLIER DETECTION USING IQR METHOD
# --------------------------------------------------

print("\nOUTLIER DETECTION (IQR METHOD)")

outlier_counts = {}

for column in score_columns:

    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)

    IQR = Q3 - Q1

    lower_limit = Q1 - 1.5 * IQR
    upper_limit = Q3 + 1.5 * IQR

    outliers = df[
        (df[column] < lower_limit) |
        (df[column] > upper_limit)
    ]

    outlier_counts[column] = len(outliers)

    print(f"\n{column}:")
    print("Lower limit:", round(lower_limit, 2))
    print("Upper limit:", round(upper_limit, 2))
    print("Number of potential outliers:", len(outliers))

# --------------------------------------------------
# 10. HYPOTHESIS TESTING
# --------------------------------------------------

print("\nHYPOTHESIS TESTING")

print("\nResearch question:")
print("Does completing test preparation relate to a difference")
print("in students' average scores?")

print("\nNull Hypothesis (H0):")
print("There is no significant difference in average scores")
print("between students who completed preparation and those who did not.")

print("\nAlternative Hypothesis (H1):")
print("There is a significant difference in average scores")
print("between the two groups.")

completed = df[
    df["test preparation course"] == "completed"
]["average score"]

not_completed = df[
    df["test preparation course"] == "none"
]["average score"]

print("\nGroup averages:")
print("Completed:", round(completed.mean(), 2))
print("Not completed:", round(not_completed.mean(), 2))

# Welch's independent samples t-test
t_statistic, p_value = ttest_ind(
    completed,
    not_completed,
    equal_var=False
)

print("\nT-test results:")
print("T-statistic:", round(t_statistic, 4))
print(f"P-value: {p_value:.10e}")

alpha = 0.05

if p_value < alpha:
    hypothesis_result = (
        "Reject H0: There is a statistically significant "
        "difference between the two groups."
    )
else:
    hypothesis_result = (
        "Fail to reject H0: There is not enough statistical "
        "evidence of a difference between the two groups."
    )

print("\nHypothesis conclusion:")
print(hypothesis_result)

# --------------------------------------------------
# 11. TOP FIVE STUDENTS
# --------------------------------------------------

print("\nTOP FIVE STUDENTS BY AVERAGE SCORE:")
top_students = df.nlargest(5, "average score")

print(
    top_students[
        ["gender", *score_columns, "average score"]
    ]
)

# --------------------------------------------------
# 12. DATA VISUALIZATION
# --------------------------------------------------

sns.set_style("whitegrid")

# Chart 1: Average marks in each subject

plt.figure(figsize=(8, 5))

ax = sns.barplot(
    x=["Math", "Reading", "Writing"],
    y=subject_averages.values
)

# Display values above bars
ax.bar_label(
    ax.containers[0],
    fmt="%.2f",
    padding=5,
    fontsize=10,
    fontweight="bold"
)

plt.ylim(0, 85)
plt.title("Average Marks by Subject", fontsize=14)
plt.xlabel("Subjects")
plt.ylabel("Average Marks")
plt.tight_layout()

plt.savefig(BASE_DIR / "average_marks.png", dpi=300)
plt.close()


# Chart 2: Gender performance

gender_plot = gender_analysis.copy()
gender_plot.columns = ["Math", "Reading", "Writing"]

ax = gender_plot.plot(
    kind="bar",
    figsize=(9, 5),
    width=0.7
)

# Display values above every bar
for container in ax.containers:
    ax.bar_label(
        container,
        fmt="%.2f",
        padding=4,
        fontsize=9,
        fontweight="bold"
    )

plt.ylim(0, 90)
plt.title("Student Performance by Gender", fontsize=14)
plt.xlabel("Gender")
plt.ylabel("Average Marks")
plt.xticks(rotation=0)
plt.legend(title="Subjects")
plt.tight_layout()

plt.savefig(BASE_DIR / "gender_performance.png", dpi=300)
plt.close()


# Chart 3: Test preparation performance

preparation_plot = preparation_analysis.copy()
preparation_plot.columns = ["Math", "Reading", "Writing"]

ax = preparation_plot.plot(
    kind="bar",
    figsize=(9, 5),
    width=0.7
)

# Display values above every bar
for container in ax.containers:
    ax.bar_label(
        container,
        fmt="%.2f",
        padding=4,
        fontsize=9,
        fontweight="bold"
    )

plt.ylim(0, 90)
plt.title("Performance Based on Test Preparation", fontsize=14)
plt.xlabel("Test Preparation")
plt.ylabel("Average Marks")
plt.xticks(rotation=0)
plt.legend(title="Subjects")
plt.tight_layout()

plt.savefig(BASE_DIR / "test_preparation.png", dpi=300)
plt.close()


# Chart 4: Score distributions and potential outliers

plt.figure(figsize=(9, 5))

ax = sns.boxplot(
    data=df[score_columns]
)

# Display median values above each box
medians = df[score_columns].median()

for i, median in enumerate(medians):
    ax.text(
        i,
        median + 2,
        f"Median: {median:.2f}",
        ha="center",
        fontsize=9,
        fontweight="bold"
    )

plt.title("Score Distribution and Potential Outliers", fontsize=14)
plt.xlabel("Subjects")
plt.ylabel("Marks")
plt.ylim(0, 110)
plt.tight_layout()

plt.savefig(BASE_DIR / "score_distribution.png", dpi=300)
plt.close()

# --------------------------------------------------
# 13. FINAL FINDINGS
# --------------------------------------------------

findings = [
    "EDA FINAL FINDINGS",
    "------------------",
    f"Total students: {len(df)}",
    f"Total columns: {len(df.columns) - 1}",
    f"Missing values: {df.isnull().sum().sum()}",
    f"Duplicate rows: {df.duplicated().sum()}",
    f"Highest average subject: {highest_subject}",
    f"Overall average score: {df['average score'].mean():.2f}",
    f"Completed preparation average: {completed.mean():.2f}",
    f"Not completed preparation average: {not_completed.mean():.2f}",
    f"T-test p-value: {p_value:.6f}",
    f"Hypothesis conclusion: {hypothesis_result}",
    "",
    "Potential outlier counts:",
]

for column, count in outlier_counts.items():
    findings.append(f"{column}: {count}")

findings.extend([
    "",
    "Note: IQR identifies potential outliers, not necessarily errors.",
    "Statistical association does not prove causation."
])

report_path = BASE_DIR / "eda_findings.txt"

with open(report_path, "w", encoding="utf-8") as file:
    file.write("\n".join(findings))

print("\n" + "=" * 60)
print("EDA ANALYSIS COMPLETED SUCCESSFULLY!")
print("Four charts created successfully with numerical labels.")
print("Findings saved in eda_findings.txt")
print("=" * 60)

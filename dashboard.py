
import streamlit as st
import pandas as pd
import plotly.express as px
from scipy.stats import ttest_ind
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Students Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "StudentsPerformance.csv"

SCORE_COLUMNS = [
    "math score",
    "reading score",
    "writing score"
]

SUBJECT_NAMES = {
    "math score": "Mathematics",
    "reading score": "Reading",
    "writing score": "Writing"
}

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)

    data["average score"] = data[SCORE_COLUMNS].mean(axis=1)

    return data


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "StudentsPerformance.csv was not found. "
        "Place the CSV file in the same folder as dashboard.py."
    )
    st.stop()

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.title("🎓 Students Performance Dashboard")

st.markdown(
    "Explore student performance, identify trends and patterns, "
    "investigate unusual scores, and perform statistical analysis."
)

st.divider()

# --------------------------------------------------
# RESEARCH QUESTIONS
# --------------------------------------------------
st.subheader("🔍 Research Questions")

st.markdown("""
1. Which subject has the highest average score?
2. Do male and female students perform differently?
3. Does test preparation relate to better performance?
4. Are there unusually high or low student scores?
5. Does the dataset contain missing values, duplicates or invalid marks?
""")

st.divider()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.header("🔎 Dashboard Filters")

gender_options = sorted(df["gender"].dropna().unique().tolist())

selected_gender = st.sidebar.multiselect(
    "Gender",
    gender_options,
    default=gender_options
)

race_options = sorted(
    df["race/ethnicity"].dropna().unique().tolist()
)

selected_race = st.sidebar.multiselect(
    "Race / Ethnicity",
    race_options,
    default=race_options
)

lunch_options = sorted(df["lunch"].dropna().unique().tolist())

selected_lunch = st.sidebar.multiselect(
    "Lunch",
    lunch_options,
    default=lunch_options
)

prep_options = sorted(
    df["test preparation course"].dropna().unique().tolist()
)

selected_prep = st.sidebar.multiselect(
    "Test Preparation",
    prep_options,
    default=prep_options
)

filtered = df[
    df["gender"].isin(selected_gender)
    & df["race/ethnicity"].isin(selected_race)
    & df["lunch"].isin(selected_lunch)
    & df["test preparation course"].isin(selected_prep)
].copy()

if filtered.empty:
    st.warning(
        "No records match the selected filters. "
        "Please change your filters."
    )
    st.stop()

# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------
st.subheader("📌 Performance Overview")

total_students = len(filtered)
overall_average = filtered["average score"].mean()
highest_average = filtered["average score"].max()

pass_rate = (
    (
        filtered[SCORE_COLUMNS] >= 40
    ).all(axis=1).mean() * 100
)

m1, m2, m3, m4 = st.columns(4)

m1.metric("Students", f"{total_students:,}")
m2.metric("Overall Average", f"{overall_average:.2f} / 100")
m3.metric("Highest Average", f"{highest_average:.2f} / 100")
m4.metric("Pass Rate*", f"{pass_rate:.1f}%")

st.caption(
    "*Pass rate means the percentage of filtered students "
    "scoring at least 40 in all three subjects. "
    "This is an illustrative threshold."
)

st.divider()

# --------------------------------------------------
# DATASET STRUCTURE
# --------------------------------------------------
st.subheader("🗂️ Dataset Structure")

c1, c2, c3 = st.columns(3)

c1.metric("Total Records", f"{len(df):,}")
c2.metric("Original Columns", f"{len(SCORE_COLUMNS) + 5}")
c3.metric("Data Variables", f"{len(df.columns)} including average score")

with st.expander("View column names and data types"):
    structure = pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Non-Null Values": df.notnull().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(structure, use_container_width=True)

with st.expander("View descriptive statistics"):
    st.dataframe(
        df[SCORE_COLUMNS].describe().round(2),
        use_container_width=True
    )

with st.expander("View categorical variable distributions"):
    categorical_columns = df.select_dtypes(
        include="str"
    ).columns

    for column in categorical_columns:
        st.markdown(f"**{column.title()}**")

        category_counts = (
            df[column]
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Count")
        )

        st.dataframe(
            category_counts,
            use_container_width=True,
            hide_index=True
        )

st.divider()

# --------------------------------------------------
# DATA QUALITY CHECKS
# --------------------------------------------------
st.subheader("🧹 Data Quality Analysis")

missing_total = int(df.isnull().sum().sum())
duplicate_total = int(df.duplicated().sum())

invalid_total = sum(
    int(((df[column] < 0) | (df[column] > 100)).sum())
    for column in SCORE_COLUMNS
)

q1, q2, q3 = st.columns(3)

q1.metric("Missing Values", missing_total)
q2.metric("Duplicate Rows", duplicate_total)
q3.metric("Invalid Marks", invalid_total)

quality_data = pd.DataFrame({
    "Column": df.columns,
    "Missing Values": df.isnull().sum().values
})

with st.expander("Detailed data quality report"):
    st.markdown("**Missing values by column**")
    st.dataframe(
        quality_data,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("**Invalid score checks (valid range: 0–100)**")

    invalid_rows = []

    for column in SCORE_COLUMNS:
        count = int(
            ((df[column] < 0) | (df[column] > 100)).sum()
        )

        invalid_rows.append({
            "Subject": SUBJECT_NAMES[column],
            "Invalid Values": count
        })

    st.dataframe(
        pd.DataFrame(invalid_rows),
        use_container_width=True,
        hide_index=True
    )

if missing_total == 0 and duplicate_total == 0 and invalid_total == 0:
    st.success(
        "No missing values, duplicate rows or invalid marks "
        "were detected in the dataset."
    )
else:
    st.warning(
        "Potential data-quality issues were detected. "
        "Review the detailed report."
    )

st.divider()

# --------------------------------------------------
# SUBJECT PERFORMANCE
# --------------------------------------------------
st.subheader("📊 Subject Performance")

subject_means = (
    filtered[SCORE_COLUMNS]
    .mean()
    .rename_axis("Subject")
    .reset_index(name="Average Marks")
)

subject_means["Subject"] = subject_means["Subject"].map(
    SUBJECT_NAMES
)

highest_subject = subject_means.loc[
    subject_means["Average Marks"].idxmax()
]

left, right = st.columns(2)

with left:
    fig_subject = px.bar(
        subject_means,
        x="Subject",
        y="Average Marks",
        text_auto=".2f",
        title="Average Marks by Subject",
        range_y=[0, 110]
    )

    fig_subject.update_traces(textposition="outside")

    fig_subject.update_layout(
        yaxis_title="Average Marks",
        xaxis_title="Subject",
        showlegend=False
    )

    st.plotly_chart(
        fig_subject,
        use_container_width=True
    )

with right:
    gender_means = (
        filtered.groupby("gender")[SCORE_COLUMNS]
        .mean()
        .reset_index()
        .melt(
            id_vars="gender",
            var_name="Subject",
            value_name="Average Marks"
        )
    )

    gender_means["Subject"] = gender_means["Subject"].map(
        SUBJECT_NAMES
    )

    fig_gender = px.bar(
        gender_means,
        x="gender",
        y="Average Marks",
        color="Subject",
        barmode="group",
        text_auto=".2f",
        title="Average Marks by Gender",
        range_y=[0, 110]
    )

    fig_gender.update_traces(textposition="outside")

    fig_gender.update_layout(
        xaxis_title="Gender",
        yaxis_title="Average Marks",
        legend_title="Subject"
    )

    st.plotly_chart(
        fig_gender,
        use_container_width=True
    )

st.info(
    f"Highest average subject: {highest_subject['Subject']} "
    f"({highest_subject['Average Marks']:.2f} marks)."
)

# --------------------------------------------------
# TEST PREPARATION COMPARISON
# --------------------------------------------------
st.subheader("📚 Test Preparation Analysis")

prep_means = (
    filtered.groupby("test preparation course")[SCORE_COLUMNS]
    .mean()
    .reset_index()
    .melt(
        id_vars="test preparation course",
        var_name="Subject",
        value_name="Average Marks"
    )
)

prep_means["Subject"] = prep_means["Subject"].map(
    SUBJECT_NAMES
)

fig_prep = px.bar(
    prep_means,
    x="test preparation course",
    y="Average Marks",
    color="Subject",
    barmode="group",
    text_auto=".2f",
    title="Performance Based on Test Preparation",
    range_y=[0, 110]
)

fig_prep.update_traces(textposition="outside")

fig_prep.update_layout(
    xaxis_title="Test Preparation Course",
    yaxis_title="Average Marks",
    legend_title="Subject"
)

st.plotly_chart(
    fig_prep,
    use_container_width=True
)

st.divider()

# --------------------------------------------------
# SCORE DISTRIBUTION
# --------------------------------------------------
st.subheader("📈 Score Distribution")

score_long = filtered[SCORE_COLUMNS].melt(
    var_name="Subject",
    value_name="Score"
)

score_long["Subject"] = score_long["Subject"].map(
    SUBJECT_NAMES
)

fig_distribution = px.histogram(
    score_long,
    x="Score",
    color="Subject",
    barmode="overlay",
    opacity=0.65,
    nbins=20,
    title="Distribution of Marks Across Subjects"
)

fig_distribution.update_layout(
    xaxis_title="Score",
    yaxis_title="Number of Scores",
    legend_title="Subject"
)

st.plotly_chart(
    fig_distribution,
    use_container_width=True
)

# --------------------------------------------------
# CORRELATION ANALYSIS
# --------------------------------------------------
st.subheader("🔗 Correlation Analysis")

correlation = filtered[SCORE_COLUMNS].corr()

fig_corr = px.imshow(
    correlation,
    text_auto=".2f",
    color_continuous_scale="RdBu_r",
    zmin=-1,
    zmax=1,
    title="Correlation Between Subject Scores"
)

st.plotly_chart(
    fig_corr,
    use_container_width=True
)

st.caption(
    "Correlation values range from -1 to +1. "
    "A value closer to +1 indicates a stronger positive relationship."
)

st.divider()

# --------------------------------------------------
# OUTLIER DETECTION USING IQR
# --------------------------------------------------
st.subheader("🚩 Outlier Analysis (IQR Method)")

outlier_results = []

for column in SCORE_COLUMNS:

    q1 = filtered[column].quantile(0.25)
    q3 = filtered[column].quantile(0.75)

    iqr = q3 - q1

    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr

    outliers = filtered[
        (filtered[column] < lower_limit)
        | (filtered[column] > upper_limit)
    ]

    outlier_results.append({
        "Subject": SUBJECT_NAMES[column],
        "Q1": round(q1, 2),
        "Q3": round(q3, 2),
        "IQR": round(iqr, 2),
        "Lower Limit": round(lower_limit, 2),
        "Upper Limit": round(upper_limit, 2),
        "Potential Outliers": len(outliers)
    })

outlier_table = pd.DataFrame(outlier_results)

st.dataframe(
    outlier_table,
    use_container_width=True,
    hide_index=True
)

fig_box = px.box(
    filtered,
    y=SCORE_COLUMNS,
    points="outliers",
    title="Potential Outliers in Student Scores"
)

fig_box.update_layout(
    xaxis_title="Subject",
    yaxis_title="Marks"
)

fig_box.update_xaxes(
    tickvals=SCORE_COLUMNS,
    ticktext=[SUBJECT_NAMES[c] for c in SCORE_COLUMNS]
)

st.plotly_chart(
    fig_box,
    use_container_width=True
)

st.caption(
    "IQR identifies potential outliers. These values are not "
    "automatically data errors."
)

st.divider()

# --------------------------------------------------
# HYPOTHESIS TESTING
# --------------------------------------------------
st.subheader("🧪 Hypothesis Testing")

st.markdown("""
**Research question:** Does completing test preparation relate
to a difference in students' average scores?

- **Null hypothesis (H₀):** There is no significant difference
  in average scores between the two groups.
- **Alternative hypothesis (H₁):** There is a significant
  difference in average scores between the two groups.
""")

completed = filtered.loc[
    filtered["test preparation course"] == "completed",
    "average score"
]

not_completed = filtered.loc[
    filtered["test preparation course"] == "none",
    "average score"
]

if len(completed) >= 2 and len(not_completed) >= 2:

    t_statistic, p_value = ttest_ind(
        completed,
        not_completed,
        equal_var=False
    )

    h1, h2, h3 = st.columns(3)

    h1.metric(
        "Completed Average",
        f"{completed.mean():.2f}"
    )

    h2.metric(
        "Not Completed Average",
        f"{not_completed.mean():.2f}"
    )

    h3.metric(
        "Difference",
        f"{completed.mean() - not_completed.mean():.2f}"
    )

    st.write(f"**T-statistic:** {t_statistic:.4f}")
    st.write(f"**P-value:** {p_value:.10e}")

    alpha = 0.05

    if p_value < alpha:
        st.success(
            "Reject H₀: There is a statistically significant "
            "difference between the two groups."
        )
    else:
        st.info(
            "Fail to reject H₀: There is not enough statistical "
            "evidence of a difference between the two groups."
        )

    st.caption(
        "Welch's independent samples t-test is used. "
        "Statistical significance does not prove causation."
    )

else:
    st.warning(
        "At least two students in each test preparation group "
        "are required for this hypothesis test. "
        "Change the sidebar filters."
    )

st.divider()

# --------------------------------------------------
# TOP 10 STUDENTS
# --------------------------------------------------
st.subheader("🏆 Top 10 Student Records")

top_students = (
    filtered.nlargest(10, "average score")[
        [
            "gender",
            "race/ethnicity",
            "math score",
            "reading score",
            "writing score",
            "average score"
        ]
    ]
    .round(2)
    .reset_index(drop=True)
)

top_students.index = top_students.index + 1

st.dataframe(
    top_students,
    use_container_width=True
)

# --------------------------------------------------
# RAW DATA
# --------------------------------------------------
with st.expander("📄 View filtered dataset"):
    st.dataframe(
        filtered,
        use_container_width=True
    )

# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------
st.subheader("📝 EDA Summary")

st.markdown(f"""
- **Students analysed:** {len(filtered)}
- **Overall average score:** {filtered['average score'].mean():.2f}
- **Highest average subject:** {highest_subject['Subject']}
- **Missing values in original dataset:** {missing_total}
- **Duplicate rows in original dataset:** {duplicate_total}
- **Invalid marks in original dataset:** {invalid_total}
""")

st.caption(
    "Student Performance Analysis | CodeAlpha | "
    "Exploratory Data Analysis Project"
)

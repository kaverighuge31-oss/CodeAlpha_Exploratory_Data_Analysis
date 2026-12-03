# CodeAlpha Internship – Task 2: Exploratory Data Analysis (EDA)

## Students Performance Analysis

### Project Overview
This project performs Exploratory Data Analysis (EDA) on a Students Performance dataset containing 1,000 student records.

The objective is to explore student performance, identify patterns and trends, compare subject scores, investigate test preparation, detect potential outliers, and perform statistical hypothesis testing.

### Objectives
- Understand the dataset structure and data types.
- Identify missing values, duplicate records and invalid marks.
- Calculate average scores in Mathematics, Reading and Writing.
- Compare student performance based on gender.
- Analyse the relationship between test preparation and student performance.
- Identify potential outliers using the IQR method.
- Perform hypothesis testing using an independent samples t-test.
- Visualize findings through charts and a Streamlit dashboard.

### Dataset Information
- Dataset: StudentsPerformance.csv
- Total records: 1,000
- Original columns: 8
- Numerical columns: Math Score, Reading Score, Writing Score
- Categorical columns: Gender, Race/Ethnicity, Parental Level of Education, Lunch, Test Preparation Course

### Technologies Used
- Python
- Pandas
- Matplotlib
- Seaborn
- SciPy
- Streamlit

### Research Questions
1. Which subject has the highest average score?
2. Do male and female students perform differently?
3. Does test preparation relate to better performance?
4. Are there any unusually high or low student scores?
5. Does the dataset contain missing values, duplicates or invalid marks?

### Key Findings

| Analysis | Result |
|---|---|
| Total Students | 1,000 |
| Overall Average Score | 67.77 |
| Math Average | 66.09 |
| Reading Average | 69.17 |
| Writing Average | 68.05 |
| Missing Values | 0 |
| Duplicate Rows | 0 |
| Invalid Marks | 0 |

**Subject Performance:** Reading has the highest average score at 69.17.

**Gender Analysis:** Female students have higher average Reading and Writing scores, while male students have a higher average Math score.

**Test Preparation Analysis:** Students who completed test preparation achieved an overall average of 72.67, compared with 65.04 for students who did not complete it.

**Hypothesis Testing:** Welch's independent samples t-test found a statistically significant difference between the two test preparation groups (p-value approximately 4.43 × 10⁻¹⁷).

This statistical association does not establish that test preparation alone caused the difference.

### Visualizations

The project generates four charts:

1. `average_marks.png` – Average marks in each subject.
2. `gender_performance.png` – Gender-wise subject performance.
3. `test_preparation.png` – Performance comparison based on test preparation.
4. `score_distribution.png` – Boxplots showing score distributions and potential outliers.

### Project Structure

```text
CodeAlpha_EDA/
│
├── StudentsPerformance.csv
├── eda_analysis.py
├── dashboard.py
├── eda_findings.txt
├── average_marks.png
├── gender_performance.png
├── test_preparation.png
└── score_distribution.png
```

### Installation and Setup

**1. Clone the repository**

```bash
git clone https://github.com/kaverighuge31-oss/CodeAlpha_Exploratory_Data_Analysis.git
```

**2. Open the project folder**

```bash
cd CodeAlpha_EDA
```

**3. Install the required libraries**

```bash
pip install pandas matplotlib seaborn scipy streamlit
```

**4. Run the EDA analysis**

```bash
python eda_analysis.py
```

**5. Run the Streamlit dashboard**

```bash
python -m streamlit run dashboard.py
```

The dashboard will open in your browser, usually at:

`http://localhost:8501`

### Conclusion

This Exploratory Data Analysis project provides insights into student academic performance using statistical analysis and data visualization.

The analysis identifies subject-wise performance differences, explores the relationship between test preparation and scores, detects potential outliers, and checks data quality.

The interactive Streamlit dashboard makes it easier to explore the dataset and understand the findings.

---

**Project:** CodeAlpha Internship – Task 2  
**Topic:** Exploratory Data Analysis (EDA)  
**Language:** Python

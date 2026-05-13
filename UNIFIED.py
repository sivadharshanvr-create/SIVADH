import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Workforce Attrition Dashboard",
    layout="wide"
)

st.title("Workforce Attrition Patterns and Risk Hotspot Analysis")
st.markdown("### Palo Alto Networks HR Analytics Dashboard")

@st.cache_data
def load_data():
    df = pd.read_csv("data/employee_attrition.csv")
    return df

df = load_data()

# Convert Attrition to readable format
if df["Attrition"].dtype != "object":
    df["Attrition"] = df["Attrition"].map({1: "Yes", 0: "No"})

# Sidebar filters
st.sidebar.header("Filters")

department = st.sidebar.multiselect(
    "Select Department",
    options=df["Department"].unique(),
    default=df["Department"].unique()
)

job_role = st.sidebar.multiselect(
    "Select Job Role",
    options=df["JobRole"].unique(),
    default=df["JobRole"].unique()
)

overtime = st.sidebar.multiselect(
    "OverTime",
    options=df["OverTime"].unique(),
    default=df["OverTime"].unique()
)

filtered_df = df[
    (df["Department"].isin(department)) &
    (df["JobRole"].isin(job_role)) &
    (df["OverTime"].isin(overtime))
]

# KPIs
total_employees = len(filtered_df)
exited = filtered_df[filtered_df["Attrition"] == "Yes"].shape[0]
retained = filtered_df[filtered_df["Attrition"] == "No"].shape[0]
attrition_rate = round((exited / total_employees) * 100, 2) if total_employees > 0 else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Employees", total_employees)
col2.metric("Exited Employees", exited)
col3.metric("Retained Employees", retained)
col4.metric("Attrition Rate", f"{attrition_rate}%")

st.divider()

# Attrition Overview
st.header("1. Attrition Overview")

col1, col2 = st.columns(2)

with col1:
    attrition_count = filtered_df["Attrition"].value_counts().reset_index()
    attrition_count.columns = ["Attrition", "Count"]

    fig = px.pie(
        attrition_count,
        names="Attrition",
        values="Count",
        title="Retained vs Exited Employees",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.histogram(
        filtered_df,
        x="Attrition",
        color="Attrition",
        title="Attrition Count Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

# Department Analysis
st.header("2. Department-wise Attrition Analysis")

dept_attrition = (
    filtered_df.groupby("Department")["Attrition"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .reset_index()
)

dept_attrition.columns = ["Department", "Attrition Rate"]

fig = px.bar(
    dept_attrition,
    x="Department",
    y="Attrition Rate",
    title="Attrition Rate by Department",
    text="Attrition Rate"
)
st.plotly_chart(fig, use_container_width=True)

# Job Role Analysis
st.header("3. Job Role Attrition Hotspots")

role_attrition = (
    filtered_df.groupby("JobRole")["Attrition"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .reset_index()
    .sort_values(by="Attrition Rate", ascending=False)
)

role_attrition.columns = ["Job Role", "Attrition Rate"]

fig = px.bar(
    role_attrition,
    x="Attrition Rate",
    y="Job Role",
    orientation="h",
    title="Attrition Rate by Job Role",
    text="Attrition Rate"
)
st.plotly_chart(fig, use_container_width=True)

# Demographic Analysis
st.header("4. Demographic Attrition Analysis")

filtered_df["AgeGroup"] = pd.cut(
    filtered_df["Age"],
    bins=[18, 25, 35, 45, 55, 65],
    labels=["18-25", "26-35", "36-45", "46-55", "56-65"]
)

col1, col2 = st.columns(2)

with col1:
    fig = px.histogram(
        filtered_df,
        x="AgeGroup",
        color="Attrition",
        barmode="group",
        title="Attrition by Age Group"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.histogram(
        filtered_df,
        x="Gender",
        color="Attrition",
        barmode="group",
        title="Attrition by Gender"
    )
    st.plotly_chart(fig, use_container_width=True)

# Tenure Analysis
st.header("5. Tenure and Career Stage Analysis")

filtered_df["TenureBucket"] = pd.cut(
    filtered_df["YearsAtCompany"],
    bins=[0, 2, 5, 10, 20, 40],
    labels=["0-2 Years", "3-5 Years", "6-10 Years", "11-20 Years", "20+ Years"]
)

fig = px.histogram(
    filtered_df,
    x="TenureBucket",
    color="Attrition",
    barmode="group",
    title="Attrition by Tenure Bucket"
)
st.plotly_chart(fig, use_container_width=True)

# Workload Analysis
st.header("6. Workload and Mobility Impact Analysis")

col1, col2 = st.columns(2)

with col1:
    fig = px.histogram(
        filtered_df,
        x="OverTime",
        color="Attrition",
        barmode="group",
        title="Overtime vs Attrition"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.histogram(
        filtered_df,
        x="BusinessTravel",
        color="Attrition",
        barmode="group",
        title="Business Travel vs Attrition"
    )
    st.plotly_chart(fig, use_container_width=True)

# Satisfaction Analysis
st.header("7. Satisfaction and Engagement Analysis")

satisfaction_cols = [
    "JobSatisfaction",
    "EnvironmentSatisfaction",
    "WorkLifeBalance",
    "RelationshipSatisfaction"
]

selected_satisfaction = st.selectbox(
    "Select Satisfaction Metric",
    satisfaction_cols
)

fig = px.histogram(
    filtered_df,
    x=selected_satisfaction,
    color="Attrition",
    barmode="group",
    title=f"{selected_satisfaction} vs Attrition"
)
st.plotly_chart(fig, use_container_width=True)

# Heatmap
st.header("8. Department and Job Role Risk Heatmap")

heatmap_data = filtered_df.pivot_table(
    index="Department",
    columns="JobRole",
    values="Attrition",
    aggfunc=lambda x: (x == "Yes").mean() * 100
)

fig = px.imshow(
    heatmap_data,
    text_auto=True,
    aspect="auto",
    title="Attrition Risk Heatmap: Department vs Job Role"
)
st.plotly_chart(fig, use_container_width=True)

# Recommendations
st.header("9. Key Insights and Recommendations")

st.markdown("""
### Key Findings
- High attrition departments and roles should be prioritized for HR intervention.
- Employees working overtime show higher attrition risk.
- Early-career employees and employees with low tenure may require stronger onboarding and mentoring.
- Low job satisfaction, poor work-life balance, and limited promotion opportunities can increase exit risk.

### Recommendations
- Create targeted retention programs for high-risk job roles.
- Reduce excessive overtime through workload balancing.
- Improve career growth opportunities and internal promotion pathways.
- Introduce stay interviews for employees in high-risk groups.
- Monitor attrition KPIs monthly using this dashboard.
""")

# Optional images
st.header("10. Project Workflow Image")

try:
    st.image("images/workflow.png", caption="Workforce Attrition Analysis Workflow")
except:
    st.info("Add workflow.png inside the images folder to display the project image.")

st.success("Dashboard completed successfully.")

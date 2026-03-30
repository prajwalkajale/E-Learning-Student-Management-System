import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys

# Configure the Streamlit page setting (must be the first Streamlit command)
st.set_page_config(
    page_title="ELMS Dashboard", 
    page_icon="🎓", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# Ensure our modules are discoverable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.database import Database
from modules.analytics import Analytics

# DB Path Configuration
DB_NAME = "elms_basic.db"

# Application Initialization and DB Connectivity
def get_database():
    d = Database()
    try:
        d.connect(None, None, None, DB_NAME)
        return d
    except Exception as e:
        st.error(f"Failed to connect to Database: {e}")
        return None

db = get_database()
if db is None:
    st.stop()



def main():
    st.title("🎓 E-Learning Progress Monitor Dashboard")
    st.markdown("Monitor student progress, course adoption, and system health in real-time.")

    # Sidebar Navigation
    st.sidebar.header("Navigation")
    page = st.sidebar.radio("Go to:", ["Overview", "Students", "Courses", "Progress Report"])

    if page == "Overview":
        render_overview()
    elif page == "Students":
        render_students()
    elif page == "Courses":
        render_courses()
    elif page == "Progress Report":
        render_progress_report()

def render_overview():
    st.header("Overview")
    st.divider()

    # Load data for indicators
    students = db.get_students()
    courses = db.get_courses()
    progress = db.get_all_progress()

    num_students = len(students) if students else 0
    num_courses = len(courses) if courses else 0

    scores = [p['score'] for p in progress] if progress else []
    avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0

    # Top KPI row using Streamlit columns
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Students", num_students)
    col2.metric("Total Courses", num_courses)
    col3.metric("System-wide Avg Score", f"{avg_score}%")

    st.markdown("---")

    # Interactive charts row
    st.subheader("Distribution Analysis")
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        if students:
            df_students = pd.DataFrame([dict(r) for r in students])
            fig_students = px.pie(df_students, names='student_type', title='Students by Type (Regular vs Premium)',
                                  hole=0.4, color_discrete_sequence=px.colors.sequential.Teal)
            st.plotly_chart(fig_students, use_container_width=True)
        else:
            st.info("No student data available to display chart.")

    with chart_col2:
        if courses:
            df_courses = pd.DataFrame([dict(r) for r in courses])
            fig_courses = px.pie(df_courses, names='course_type', title='Courses by Type (Free vs Paid)',
                                 hole=0.4, color_discrete_sequence=px.colors.sequential.Burg)
            st.plotly_chart(fig_courses, use_container_width=True)
        else:
            st.info("No course data available to display chart.")

def render_students():
    st.header("Students Database")
    st.divider()
    students_data = db.get_students()
    
    if students_data:
        df = pd.DataFrame([dict(s) for s in students_data])
        # Reorder columns slightly for better view
        df = df[['student_id', 'name', 'email', 'age', 'student_type']]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No student records found in the database.")

def render_courses():
    st.header("Courses Database")
    st.divider()
    courses_data = db.get_courses()
    
    if courses_data:
        df = pd.DataFrame([dict(c) for c in courses_data])
        # Reformat the fee column to look like currency
        df['fee'] = df['fee'].apply(lambda x: f"₹ {x:,.2f}" if float(x) > 0 else "Free")
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No course records found in the database.")

def render_progress_report():
    st.header("Student Progress & Analytics")
    st.divider()

    data = db.get_all_progress()
    if not data:
        st.info("No progress entries found.")
        return

    # Use existing analytics module to process data
    df = Analytics.build_report(data)
    
    if df.empty:
        st.info("Report could not be generated.")
        return

    # Create visual tabs
    tab_chart, tab_data, tab_stats = st.tabs(["📊 Distribution Chart", "🗂️ Detailed Report", "📈 Score Statistics"])

    with tab_chart:
        st.subheader("Student Scores Overview")
        # Bar Chart showing individual scores across courses
        fig = px.bar(df, x="student", y="score", color="course", 
                     title="Scores per Student by Course",
                     labels={"student": "Student Name", "score": "Score (%)", "course": "Course"},
                     barmode="group", text="score")
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)

    with tab_data:
        st.subheader("Tabular Report")
        # Display styled dataframe
        def highlight_results(val):
            color = 'green' if val == 'Pass' else 'red'
            return f'color: {color}'
            
        st.dataframe(df.style.map(highlight_results, subset=['result']), use_container_width=True, hide_index=True)

    with tab_stats:
        st.subheader("Course-wide Analytics Summary")
        scores = df["score"].astype(float).tolist()
        stats = Analytics.get_stats(scores)
        
        stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
        stat_col1.metric("Highest Score", f"{stats.get('highest')}%")
        stat_col2.metric("Lowest Score", f"{stats.get('lowest')}%")
        stat_col3.metric("Average Score", f"{stats.get('mean')}%")
        stat_col4.metric("Standard Dev", f"{stats.get('std')}")

if __name__ == "__main__":
    main()


import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
import os


st.set_page_config(
    page_title="Student Performance Analytics and Management System",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Performance Analytics and Management System")
st.markdown(
    "Analyze academic performance, explore student patterns "
    "and manage student records."
)


DB_NAME = "student_performance.dashboard"



@st.cache_data
def load_data():


    if os.path.exists("StudentPerformance.csv"):
        df = pd.read_csv("StudentPerformance.csv")
    else:
        df = pd.read_csv("StudentPerformanceFactors.csv")


    for col in df.columns:

        if df[col].isnull().sum() > 0:


            if pd.api.types.is_numeric_dtype(df[col]):

                median_value = df[col].median()

                if pd.notna(median_value):
                    df[col] = df[col].fillna(median_value)
                else:
                    df[col] = df[col].fillna(0)


            else:

                mode_value = df[col].mode()

                if not mode_value.empty:
                    df[col] = df[col].fillna(mode_value.iloc[0])
                else:
                    df[col] = df[col].fillna("Unknown")


    df["Study_Efficiency"] = np.where(
        df["Hours_Studied"] > 0,
        df["Exam_Score"] / df["Hours_Studied"],
        np.nan
    )


    df["Performance_Category"] = np.select(
        [
            df["Exam_Score"] >= 80,
            df["Exam_Score"].between(60, 79),
            df["Exam_Score"] < 60
        ],
        [
            "Excellent",
            "Good",
            "Needs Improvement"
        ],
        default="Unknown"
    )

    return df


df = load_data()



conn = sqlite3.connect(
    DB_NAME,
    check_same_thread=False
)


def initialize_database():

    cursor = conn.cursor()


    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='students'
    """)

    table_exists = cursor.fetchone()

    if not table_exists:


        columns = []

        for col in df.columns:

            if pd.api.types.is_numeric_dtype(df[col]):
                sql_type = "REAL"
            else:
                sql_type = "TEXT"

            columns.append(f'"{col}" {sql_type}')

        create_query = """
            CREATE TABLE students (
                Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                """ + ", ".join(columns) + """
            )
        """

        cursor.execute(create_query)


        column_names = list(df.columns)

        placeholders = ", ".join(["?"] * len(column_names))

        quoted_columns = ", ".join(
            [f'"{col}"' for col in column_names]
        )

        insert_query = f"""
            INSERT INTO students ({quoted_columns})
            VALUES ({placeholders})
        """

        records = [
            tuple(
                None if pd.isna(value) else value
                for value in row
            )
            for row in df.itertuples(index=False, name=None)
        ]

        cursor.executemany(insert_query, records)

        conn.commit()


initialize_database()



def calculate_category(score):

    if score >= 80:
        return "Excellent"

    elif score >= 60:
        return "Good"

    else:
        return "Needs Improvement"


def get_student_records():

    return pd.read_sql_query(
        "SELECT * FROM students",
        conn
    )


def refresh_database_view():

    return get_student_records()




st.sidebar.title("🎓 Navigation")

menu = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Module A - NumPy and Pandas",
        "Module B - Data Exploration and Visualization",
        "Module C - Database Management"
    ]
)



if menu == "Module A - NumPy and Pandas":

    st.header("A. NumPy and Pandas")



    st.subheader("1. First 10 Student Records")

    st.dataframe(
        df.head(10),
        use_container_width=True
    )



    st.subheader("2. Dataset Information")

    col1, col2 = st.columns(2)

    col1.metric("Total Rows", df.shape[0])

    col2.metric("Total Columns", df.shape[1])

    st.write("Dataset Information:")

    import io

    buffer = io.StringIO()

    df.info(buf=buffer)

    st.text(buffer.getvalue())

    st.subheader("Statistical Description")

    st.dataframe(
        df.describe(),
        use_container_width=True
    )



    st.subheader("3. Missing Values Handling")

    original_df = pd.read_csv(
        "StudentPerformance.csv"
        if os.path.exists("StudentPerformance.csv")
        else "StudentPerformanceFactors.csv"
    )

    missing_values = original_df.isnull().sum()

    st.write("Missing Values Before Handling")

    st.dataframe(
        missing_values[missing_values > 0].rename(
            "Missing Values"
        )
    )

    st.success(
        "Missing values handled using median for numeric "
        "columns and mode for categorical columns."
    )

    st.write("Missing Values After Handling")

    st.metric(
        "Remaining Missing Values",
        int(df.isnull().sum().sum())
    )



    st.subheader("4. Statistical Calculations Using NumPy")

    exam_scores = df["Exam_Score"].to_numpy()

    study_hours = df["Hours_Studied"].to_numpy()



    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Mean Exam Score",
        round(np.mean(exam_scores), 2)
    )

    c2.metric(
        "Median Exam Score",
        round(np.median(exam_scores), 2)
    )

    c3.metric(
        "Standard Deviation",
        round(np.std(exam_scores), 2)
    )



    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Minimum Study Hours",
        int(np.min(study_hours))
    )

    c5.metric(
        "Maximum Study Hours",
        int(np.max(study_hours))
    )

    c6.metric(
        "Students Scoring Above 80",
        int(np.sum(exam_scores > 80))
    )



    st.subheader("5. Newly Created Columns")

    st.write(
        "**Study_Efficiency = Exam_Score / Hours_Studied**"
    )

    st.write(
        "**Performance_Category:**"
    )

    st.write("- Excellent: Exam Score >= 80")

    st.write("- Good: Exam Score between 60 and 79")

    st.write("- Needs Improvement: Exam Score < 60")

    st.dataframe(
        df[
            [
                "Hours_Studied",
                "Exam_Score",
                "Study_Efficiency",
                "Performance_Category"
            ]
        ].head(20),
        use_container_width=True
    )

    st.subheader("Performance Category Summary")

    st.dataframe(
        df["Performance_Category"]
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Number of Students")
    )




elif menu == "Module B - Data Exploration and Visualization":

    st.header("B. Data Exploration and Visualization")



    st.subheader("1. Interactive Filters")

    col1, col2 = st.columns(2)

    with col1:

        gender_filter = st.multiselect(
            "Select Gender",
            options=sorted(df["Gender"].unique()),
            default=sorted(df["Gender"].unique())
        )

        parental_filter = st.multiselect(
            "Parental Involvement",
            options=sorted(df["Parental_Involvement"].unique()),
            default=sorted(df["Parental_Involvement"].unique())
        )

    with col2:

        resource_filter = st.multiselect(
            "Access to Resources",
            options=sorted(df["Access_to_Resources"].unique()),
            default=sorted(df["Access_to_Resources"].unique())
        )

        motivation_filter = st.multiselect(
            "Motivation Level",
            options=sorted(df["Motivation_Level"].unique()),
            default=sorted(df["Motivation_Level"].unique())
        )



    filtered_df = df[
        (df["Gender"].isin(gender_filter)) &
        (df["Parental_Involvement"].isin(parental_filter)) &
        (df["Access_to_Resources"].isin(resource_filter)) &
        (df["Motivation_Level"].isin(motivation_filter))
    ]

    st.divider()



    st.subheader("2. Overall Student Statistics")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Students",
        len(filtered_df)
    )

    c2.metric(
        "Average Exam Score",
        round(filtered_df["Exam_Score"].mean(), 2)
        if not filtered_df.empty else 0
    )

    c3.metric(
        "Average Attendance",
        round(filtered_df["Attendance"].mean(), 2)
        if not filtered_df.empty else 0
    )

    c4, c5 = st.columns(2)

    c4.metric(
        "Average Study Hours",
        round(filtered_df["Hours_Studied"].mean(), 2)
        if not filtered_df.empty else 0
    )

    c5.metric(
        "Average Study Efficiency",
        round(filtered_df["Study_Efficiency"].mean(), 2)
        if not filtered_df.empty else 0
    )

    st.divider()

    if filtered_df.empty:

        st.warning(
            "No student records match the selected filters."
        )

    else:



        st.subheader("3. Data Visualizations")



        st.write("**3.1 Bar Chart - Average Exam Score Based on Gender**")

        gender_scores = filtered_df.groupby(
            "Gender"
        )["Exam_Score"].mean()

        fig, ax = plt.subplots()

        ax.bar(
            gender_scores.index,
            gender_scores.values
        )

        ax.set_xlabel("Gender")

        ax.set_ylabel("Average Exam Score")

        ax.set_title("Average Exam Score by Gender")

        st.pyplot(fig)

        plt.close(fig)



        st.write("**3.2 Pie Chart - Performance Category Distribution**")

        category_counts = filtered_df[
            "Performance_Category"
        ].value_counts()

        fig, ax = plt.subplots()

        ax.pie(
            category_counts.values,
            labels=category_counts.index,
            autopct="%1.1f%%",
            startangle=90
        )

        ax.set_title("Student Performance Categories")

        st.pyplot(fig)

        plt.close(fig)


        st.write("**3.3 Histogram - Examination Score Distribution**")

        fig, ax = plt.subplots()

        ax.hist(
            filtered_df["Exam_Score"],
            bins=15,
            edgecolor="black"
        )

        ax.set_xlabel("Exam Score")

        ax.set_ylabel("Number of Students")

        ax.set_title("Distribution of Examination Scores")

        st.pyplot(fig)

        plt.close(fig)


        st.write("**3.4 Scatter Plot - Study Hours vs Exam Scores**")

        fig, ax = plt.subplots()

        ax.scatter(
            filtered_df["Hours_Studied"],
            filtered_df["Exam_Score"],
            alpha=0.5
        )

        ax.set_xlabel("Hours Studied")

        ax.set_ylabel("Exam Score")

        ax.set_title("Study Hours vs Exam Scores")

        st.pyplot(fig)

        plt.close(fig)


        st.subheader(
            "4. Average Exam Scores Based on Parental Involvement"
        )

        parental_summary = (
            filtered_df.groupby("Parental_Involvement")
            ["Exam_Score"]
            .mean()
            .reset_index()
        )

        parental_summary.columns = [
            "Parental Involvement",
            "Average Exam Score"
        ]

        st.dataframe(
            parental_summary,
            use_container_width=True
        )


        st.subheader("5. Download Filtered Student Records")

        csv_data = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Filtered Records as CSV",
            data=csv_data,
            file_name="Filtered_Student_Performance.csv",
            mime="text/csv"
        )



elif menu == "Module C - Database Management":

    st.header("C. Database Programming and Management")

    st.write(
        "SQLite Database: student_performance.dashboard"
    )

    st.success(
        "Student records are stored in the SQLite database."
    )

    operation = st.selectbox(
        "Select Database Operation",
        [
            "View All Students",
            "Add Student",
            "Update Student",
            "Delete Student",
            "Search Student by ID"
        ]
    )



    if operation == "View All Students":

        st.subheader("All Student Records")

        records = refresh_database_view()

        st.metric(
            "Total Database Records",
            len(records)
        )

        st.dataframe(
            records,
            use_container_width=True
        )



    elif operation == "Add Student":

        st.subheader("Add New Student Record")

        with st.form("add_student_form"):

            new_values = {}

            for col in df.columns:

                if pd.api.types.is_numeric_dtype(df[col]):

                    new_values[col] = st.number_input(
                        col,
                        value=float(df[col].median()),
                        key="add_" + col
                    )

                else:

                    options = sorted(
                        df[col].dropna().unique().tolist()
                    )

                    new_values[col] = st.selectbox(
                        col,
                        options=options,
                        key="add_" + col
                    )

            submit = st.form_submit_button(
                "Add Student"
            )

            if submit:

                hours = new_values["Hours_Studied"]

                score = new_values["Exam_Score"]

                new_values["Study_Efficiency"] = (
                    score / hours if hours > 0 else None
                )

                new_values["Performance_Category"] = (
                    calculate_category(score)
                )

                columns = list(new_values.keys())

                placeholders = ", ".join(
                    ["?"] * len(columns)
                )

                quoted_columns = ", ".join(
                    [f'"{col}"' for col in columns]
                )

                query = f"""
                    INSERT INTO students
                    ({quoted_columns})
                    VALUES ({placeholders})
                """

                conn.execute(
                    query,
                    tuple(new_values.values())
                )

                conn.commit()

                st.success(
                    "New student added successfully!"
                )

                st.rerun()


    elif operation == "Update Student":

        st.subheader("Update Student Record")

        student_id = st.number_input(
            "Enter Student ID",
            min_value=1,
            step=1,
            key="update_id"
        )

        if st.button("Find Student"):

            student = pd.read_sql_query(
                "SELECT * FROM students WHERE Student_ID = ?",
                conn,
                params=(student_id,)
            )

            if not student.empty:

                st.session_state["selected_student"] = student.iloc[0].to_dict()

            else:

                st.session_state.pop("selected_student", None)

                st.error("Student ID not found.")

        if "selected_student" in st.session_state:

            student = st.session_state["selected_student"]

            st.write("Current Student Details")

            st.json(student)

            editable_columns = list(df.columns)

            selected_column = st.selectbox(
                "Select Column to Update",
                editable_columns
            )

            if pd.api.types.is_numeric_dtype(df[selected_column]):

                new_value = st.number_input(
                    "Enter New Value",
                    value=float(student[selected_column]),
                    key="update_value"
                )

            else:

                options = sorted(
                    df[selected_column].dropna().unique().tolist()
                )

                current_value = student[selected_column]

                new_value = st.selectbox(
                    "Select New Value",
                    options,
                    index=(
                        options.index(current_value)
                        if current_value in options else 0
                    ),
                    key="update_value"
                )

            if st.button("Save Changes"):

                query = (
                    f'UPDATE students SET "{selected_column}" = ? '
                    "WHERE Student_ID = ?"
                )

                conn.execute(
                    query,
                    (new_value, student_id)
                )


                updated = pd.read_sql_query(
                    "SELECT Hours_Studied, Exam_Score "
                    "FROM students WHERE Student_ID = ?",
                    conn,
                    params=(student_id,)
                )

                hours = updated.iloc[0]["Hours_Studied"]

                score = updated.iloc[0]["Exam_Score"]

                efficiency = (
                    score / hours if hours > 0 else None
                )

                category = calculate_category(score)

                conn.execute(
                    """
                    UPDATE students
                    SET Study_Efficiency = ?,
                        Performance_Category = ?
                    WHERE Student_ID = ?
                    """,
                    (efficiency, category, student_id)
                )

                conn.commit()

                st.success(
                    "Student record updated successfully!"
                )

                st.session_state.pop("selected_student", None)

                st.rerun()



    elif operation == "Delete Student":

        st.subheader("Delete Student Record")

        student_id = st.number_input(
            "Enter Student ID",
            min_value=1,
            step=1,
            key="delete_id"
        )

        if st.button("Delete Student Record"):

            cursor = conn.execute(
                "DELETE FROM students WHERE Student_ID = ?",
                (student_id,)
            )

            conn.commit()

            if cursor.rowcount > 0:

                st.success(
                    "Student record deleted successfully!"
                )

            else:

                st.error("Student ID not found.")



    elif operation == "Search Student by ID":

        st.subheader("Search Student Record")

        search_id = st.number_input(
            "Enter Student ID",
            min_value=1,
            step=1,
            key="search_id"
        )

        if st.button("Search Student"):

            student = pd.read_sql_query(
                """
                SELECT * FROM students
                WHERE Student_ID = ?
                """,
                conn,
                params=(search_id,)
            )

            if not student.empty:

                st.success("Student record found!")

                st.dataframe(
                    student,
                    use_container_width=True
                )

            else:

                st.error(
                    "No student found with this ID."
                )


elif menu == "Dashboard":

    st.header("Student Performance Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Students",
        len(df)
    )

    col2.metric(
        "Average Exam Score",
        round(df["Exam_Score"].mean(), 2)
    )

    col3.metric(
        "Average Attendance",
        round(df["Attendance"].mean(), 2)
    )

    col4, col5 = st.columns(2)

    col4.metric(
        "Average Study Hours",
        round(df["Hours_Studied"].mean(), 2)
    )

    col5.metric(
        "Excellent Students",
        int((df["Performance_Category"] == "Excellent").sum())
    )

    st.subheader("First 10 Student Records")

    st.dataframe(
        df.head(10),
        use_container_width=True
    )

    st.subheader("Performance Category Distribution")

    st.dataframe(
        df["Performance_Category"]
        .value_counts()
        .rename_axis("Performance Category")
        .reset_index(name="Number of Students")
    )


st.sidebar.divider()

st.sidebar.caption(
    "Student Performance Analytics and Management System"
)

st.sidebar.caption(
    "Python | NumPy | Pandas | Matplotlib | SQLite | Streamlit"
)

import streamlit as st
import pandas as pd
import os

FILE = "attendance.csv"

st.title("🎓 Student Attendance Management")

# Initialize attendance file
if not os.path.exists(FILE):
    df = pd.DataFrame(
        columns=["USN", "Name", "Subject", "Status"]
    )
    df.to_csv(FILE, index=False)

# Load records
df = pd.read_csv(FILE)

st.subheader("Mark Student Attendance")

with st.form("attendance_form"):
    usn = st.text_input("Student USN")
    name = st.text_input("Student Name")
    subject = st.selectbox(
        "Select Subject",
        ["Python", "Java", "DSA", "DBMS", "Computer Networks"]
    )
    status = st.selectbox(
        "Attendance Status",
        ["Present", "Absent"]
    )

    submit = st.form_submit_button("Submit Attendance")

    if submit:
        if usn and name:
            new_record = pd.DataFrame([{
                "USN": usn,
                "Name": name,
                "Subject": subject,
                "Status": status
            }])

            new_record.to_csv(
                FILE,
                mode="a",
                header=False,
                index=False
            )

            st.success("Attendance recorded successfully!")
            st.rerun()
        else:
            st.error("Please enter USN and Name")

st.divider()

st.subheader("Attendance Records")

df = pd.read_csv(FILE)
st.dataframe(df, use_container_width=True)

if not df.empty:
    st.subheader("Attendance Percentage")

    summary = df.groupby(
        ["USN", "Name", "Subject"]
    ).agg(
        Total=("Status", "count"),
        Present=("Status", lambda x: (x == "Present").sum())
    ).reset_index()

    summary["Percentage"] = (
        summary["Present"] / summary["Total"] * 100
    ).round(2)

    st.dataframe(summary, use_container_width=True)

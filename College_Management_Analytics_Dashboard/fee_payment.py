import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

# Store data beside this module so it works when launched through app.py.
DATA_FILE = Path(__file__).with_name("fee_records.csv")
COLUMNS = [
    "USN", "Student Name", "Department", "Semester",
    "Fee Type", "Amount", "Due Date", "Payment Status",
    "Payment Date", "Transaction ID"
]

def load_fees():
    if DATA_FILE.exists():
        try:
            df = pd.read_csv(DATA_FILE)
            for column in COLUMNS:
                if column not in df.columns:
                    df[column] = ""
            return df[COLUMNS]
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            pass
    return pd.DataFrame(columns=COLUMNS)

def save_fees(df):
    df.to_csv(DATA_FILE, index=False)

def fee_payment_page():
    st.title("💳 Fee Payment Management")
    st.write("Create fee records, track pending payments and record completed payments.")

    df = load_fees()

    with st.expander("➕ Add a student fee record", expanded=df.empty):
        with st.form("add_fee_record", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                usn = st.text_input("Student USN").strip().upper()
                student_name = st.text_input("Student Name").strip()
                department = st.selectbox(
                    "Department",
                    ["Computer Science and Engineering", "Information Science",
                     "Electronics and Communication", "Electrical and Electronics",
                     "Mechanical Engineering", "Civil Engineering"]
                )
                semester = st.selectbox("Semester", [f"{i}{'st' if i == 1 else 'nd' if i == 2 else 'rd' if i == 3 else 'th'} Semester" for i in range(1, 9)])
            with c2:
                fee_type = st.selectbox(
                    "Fee Type",
                    ["Tuition Fee", "Examination Fee", "Library Fee",
                     "Laboratory Fee", "Hostel Fee", "Transport Fee", "Other"]
                )
                amount = st.number_input("Amount (₹)", min_value=1.0, step=500.0)
                due_date = st.date_input("Due Date", value=date.today())
            submitted = st.form_submit_button("Save Fee Record", use_container_width=True)

        if submitted:
            if not usn or not student_name:
                st.error("Please enter both USN and student name.")
            elif ((df["USN"].astype(str).str.upper() == usn) &
                  (df["Fee Type"].astype(str) == fee_type) &
                  (df["Semester"].astype(str) == semester)).any():
                st.warning("A record for this USN, fee type and semester already exists.")
            else:
                new_record = {
                    "USN": usn,
                    "Student Name": student_name,
                    "Department": department,
                    "Semester": semester,
                    "Fee Type": fee_type,
                    "Amount": float(amount),
                    "Due Date": due_date.isoformat(),
                    "Payment Status": "Pending",
                    "Payment Date": "",
                    "Transaction ID": ""
                }
                df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
                save_fees(df)
                st.success("Fee record saved.")
                st.rerun()

    # Reload after a possible insert.
    df = load_fees()
    st.subheader("Fee Overview")
    total_due = pd.to_numeric(
        df.loc[df["Payment Status"] == "Pending", "Amount"], errors="coerce"
    ).fillna(0).sum()
    total_paid = pd.to_numeric(
        df.loc[df["Payment Status"] == "Paid", "Amount"], errors="coerce"
    ).fillna(0).sum()
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Fee Records", len(df))
    m2.metric("Amount Collected", f"₹{total_paid:,.2f}")
    m3.metric("Pending Amount", f"₹{total_due:,.2f}")

    st.divider()
    st.subheader("Record a Payment")
    pending = df[df["Payment Status"] == "Pending"]
    if pending.empty:
        st.info("There are no pending fee records.")
    else:
        options = {
            f"{row['USN']} | {row['Student Name']} | {row['Fee Type']} | ₹{float(row['Amount']):,.2f}": idx
            for idx, row in pending.iterrows()
        }
        with st.form("record_payment"):
            selected_label = st.selectbox("Select pending fee", list(options.keys()))
            payment_date = st.date_input("Payment Date", value=date.today())
            transaction_id = st.text_input("Transaction / Receipt ID (optional)")
            mark_paid = st.form_submit_button("Mark as Paid", use_container_width=True)
        if mark_paid:
            row_index = options[selected_label]
            df.loc[row_index, "Payment Status"] = "Paid"
            df.loc[row_index, "Payment Date"] = payment_date.isoformat()
            df.loc[row_index, "Transaction ID"] = transaction_id.strip()
            save_fees(df)
            st.success("Payment recorded successfully.")
            st.rerun()

    st.divider()
    st.subheader("Fee Records")
    if df.empty:
        st.info("No fee records have been added yet.")
    else:
        search = st.text_input("Search by USN or student name")
        status_filter = st.selectbox("Filter by payment status", ["All", "Paid", "Pending"])
        view = df.copy()
        if search.strip():
            query = search.strip().lower()
            view = view[
                view["USN"].astype(str).str.lower().str.contains(query, na=False) |
                view["Student Name"].astype(str).str.lower().str.contains(query, na=False)
            ]
        if status_filter != "All":
            view = view[view["Payment Status"] == status_filter]
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download fee records (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="fee_records.csv",
            mime="text/csv"
        )

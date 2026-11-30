import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
from io import BytesIO
from datetime import date
from fee_payment import fee_payment_page

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="College Management & Analytics Dashboard",
    page_icon="🎓",
    layout="wide"
)

# ---------------------------------------------------------
# DEMO LOGIN CREDENTIALS
# ---------------------------------------------------------
# This is a classroom demonstration. Do not use hardcoded
# credentials for a real production application.
DEMO_USERNAME = "student"
DEMO_PASSWORD = "python123"

# ---------------------------------------------------------
# SESSION STATE INITIALIZATION
# Streamlit reruns the script after widget interactions.
# Session state keeps important values during those reruns.
# ---------------------------------------------------------
defaults = {
    "logged_in": False,
    "profile": None,
    "feedback_records": [],
    "uploaded_images": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------------------------------------------------
# HELPER: SALES DATA
# ---------------------------------------------------------
def load_sample_sales():
    """Load the sample CSV bundled with this project."""
    try:
        return pd.read_csv("sales.csv")
    except FileNotFoundError:
        # Fallback data allows the app to run if the CSV is
        # accidentally moved or renamed.
        return pd.DataFrame({
            "Product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
            "Category": ["Electronics", "Accessories", "Accessories", "Electronics", "Electronics", "Accessories"],
            "Region": ["North", "South", "East", "West", "South", "North"],
            "Units": [5, 20, 15, 8, 4, 18],
            "Revenue": [250000, 10000, 22500, 96000, 200000, 9000]
        })


# ---------------------------------------------------------
# MODULE 1: LOGIN DASHBOARD
# ---------------------------------------------------------
def login_page():
    st.title("🎓 College Management & Analytics Dashboard")
    st.write("Welcome to the College Management Portal")
    st.divider()

    left, center, right = st.columns([1, 1.4, 1])

    with center:
        st.subheader("🔐 Student Login")
        st.caption("Sign in to access the dashboard modules.")

        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter password"
            )
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            if username == DEMO_USERNAME and password == DEMO_PASSWORD:
                st.session_state.logged_in = True
                st.toast("Welcome! Login successful 🎉")
                st.rerun()
            else:
                st.error("Invalid username or password. Please try again.")

        with st.expander("Demo login credentials"):
            st.write("Username: `student`")
            st.write("Password: `python123`")


# ---------------------------------------------------------
# MODULE 2: SALES ANALYSIS DASHBOARD
# ---------------------------------------------------------
def sales_analysis_page():
    st.title("📊 Sales Analysis Dashboard")
    st.write("Explore sales records, apply filters and view business insights.")

    uploaded_csv = st.file_uploader(
        "Upload a sales CSV file (optional)",
        type=["csv"],
        key="sales_csv"
    )

    if uploaded_csv is not None:
        try:
            df = pd.read_csv(uploaded_csv)
            st.success("Your CSV file was uploaded successfully.")
        except Exception as error:
            st.error(f"Could not read the CSV file: {error}")
            return
    else:
        df = load_sample_sales()
        st.info("Showing the bundled sample dataset. Upload your own CSV to analyse different data.")

    required_columns = ["Product", "Category", "Region", "Units", "Revenue"]
    missing_columns = [column for column in required_columns if column not in df.columns]

    if missing_columns:
        st.error(
            "Your CSV is missing these required columns: "
            + ", ".join(missing_columns)
        )
        st.write("Required columns:", ", ".join(required_columns))
        return

    # Clean and validate numeric columns.
    df = df.copy()
    df["Units"] = pd.to_numeric(df["Units"], errors="coerce")
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")
    df = df.dropna(subset=["Units", "Revenue", "Product", "Category", "Region"])

    if df.empty:
        st.warning("There are no valid sales records to display.")
        return

    st.subheader("Filter Sales Data")
    filter1, filter2, filter3 = st.columns(3)

    with filter1:
        products = st.multiselect(
            "Filter by product",
            options=sorted(df["Product"].astype(str).unique()),
            default=sorted(df["Product"].astype(str).unique())
        )

    with filter2:
        categories = st.multiselect(
            "Filter by category",
            options=sorted(df["Category"].astype(str).unique()),
            default=sorted(df["Category"].astype(str).unique())
        )

    with filter3:
        regions = st.multiselect(
            "Filter by region",
            options=sorted(df["Region"].astype(str).unique()),
            default=sorted(df["Region"].astype(str).unique())
        )

    filtered_df = df[
        df["Product"].astype(str).isin(products)
        & df["Category"].astype(str).isin(categories)
        & df["Region"].astype(str).isin(regions)
    ]

    st.subheader("Key Sales Metrics")
    total_revenue = filtered_df["Revenue"].sum()
    total_units = filtered_df["Units"].sum()
    average_revenue = filtered_df["Revenue"].mean() if not filtered_df.empty else 0

    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Total Revenue", f"₹{total_revenue:,.2f}")
    metric2.metric("Units Sold", f"{total_units:,.0f}")
    metric3.metric("Average Revenue / Record", f"₹{average_revenue:,.2f}")

    st.subheader("Sales Records")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    if filtered_df.empty:
        st.warning("No records match the selected filters. Select more filter options.")
        return

    # Product-wise bar chart.
    st.subheader("Product-wise Sales")
    product_sales = (
        filtered_df.groupby("Product", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )
    st.bar_chart(product_sales.set_index("Product")["Revenue"])

    # Category-wise pie chart using Matplotlib.
    st.subheader("Category-wise Revenue Distribution")
    category_sales = filtered_df.groupby("Category")["Revenue"].sum()

    if not category_sales.empty:
        fig, ax = plt.subplots()
        ax.pie(
            category_sales.values,
            labels=category_sales.index,
            autopct="%1.1f%%",
            startangle=90
        )
        ax.set_title("Revenue by Category")
        ax.axis("equal")
        st.pyplot(fig)
        plt.close(fig)

    st.caption("Note: Revenue and units are calculated from the currently filtered records.")


# ---------------------------------------------------------
# MODULE 3: STUDENT PROFILE DASHBOARD
# ---------------------------------------------------------
def student_profile_page():
    st.title("👨‍🎓 Student Profile Dashboard")
    st.write("Enter your personal and academic information.")

    departments = [
        "Computer Science and Engineering",
        "Information Science",
        "Electronics and Communication",
        "Electrical and Electronics",
        "Mechanical Engineering",
        "Civil Engineering"
    ]
    skills_list = [
        "Python", "Java", "C", "C++", "SQL",
        "HTML/CSS", "JavaScript", "Machine Learning",
        "Data Analytics", "AWS Cloud"
    ]

    with st.form("student_profile_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        mobile = st.text_input("Mobile Number")
        dob = st.date_input(
            "Date of Birth",
            value=date(2005, 1, 1),
            min_value=date(1950, 1, 1),
            max_value=date.today()
        )

        department = st.selectbox("Department", departments)
        semester = st.selectbox(
            "Semester",
            ["1st Semester", "2nd Semester", "3rd Semester", "4th Semester",
             "5th Semester", "6th Semester", "7th Semester", "8th Semester"]
        )
        gender = st.radio("Gender", ["Male", "Female", "Prefer not to say"], horizontal=True)
        skills = st.multiselect("Technical Skills", skills_list)
        description = st.text_area("About Yourself", placeholder="Write a short description...")

        save_profile = st.form_submit_button("Save Student Profile")

    if save_profile:
        if not name.strip() or not email.strip() or not mobile.strip():
            st.warning("Please complete your name, email address and mobile number.")
        elif "@" not in email or "." not in email.split("@")[-1]:
            st.warning("Please enter a valid email address.")
        elif not mobile.isdigit() or len(mobile) != 10:
            st.warning("Please enter a valid 10-digit mobile number.")
        else:
            st.session_state.profile = {
                "Full Name": name.strip(),
                "Email Address": email.strip(),
                "Mobile Number": mobile,
                "Date of Birth": dob.strftime("%d %B %Y"),
                "Department": department,
                "Semester": semester,
                "Gender": gender,
                "Technical Skills": ", ".join(skills) if skills else "Not specified",
                "About": description if description.strip() else "Not provided"
            }
            st.success("Student profile saved successfully!")

    if st.session_state.profile:
        st.divider()
        st.subheader("Saved Student Profile")
        profile = st.session_state.profile
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Name:**", profile["Full Name"])
            st.write("**Email:**", profile["Email Address"])
            st.write("**Mobile:**", profile["Mobile Number"])
            st.write("**Date of Birth:**", profile["Date of Birth"])
            st.write("**Gender:**", profile["Gender"])
        with col2:
            st.write("**Department:**", profile["Department"])
            st.write("**Semester:**", profile["Semester"])
            st.write("**Technical Skills:**", profile["Technical Skills"])
        st.write("**About:**", profile["About"])


# ---------------------------------------------------------
# MODULE 4: STUDENT FEEDBACK DASHBOARD
# ---------------------------------------------------------
def student_feedback_page():
    st.title("💬 Student Feedback Dashboard")
    st.write("Share feedback about teaching, course content and laboratories.")

    departments = [
        "Computer Science and Engineering",
        "Information Science",
        "Electronics and Communication",
        "Electrical and Electronics",
        "Mechanical Engineering",
        "Civil Engineering"
    ]
    subjects = [
        "Python Programming",
        "Java Programming",
        "Data Structures",
        "Database Management Systems",
        "Computer Networks",
        "Mathematics"
    ]

    with st.form("feedback_form"):
        student_name = st.text_input("Student Name")
        department = st.selectbox("Department", departments, key="feedback_department")
        subject = st.selectbox("Subject", subjects)

        st.write("Rate each area from 1 (Poor) to 5 (Excellent).")
        teaching = st.slider("Teaching Quality", 1, 5, 3)
        content = st.slider("Course Content", 1, 5, 3)
        laboratory = st.slider("Laboratory Experience", 1, 5, 3)
        suggestions = st.text_area("Suggestions / Comments")

        submit_feedback = st.form_submit_button("Submit Feedback")

    if submit_feedback:
        if not student_name.strip():
            st.warning("Please enter your name before submitting feedback.")
        else:
            average = (teaching + content + laboratory) / 3
            record = {
                "Student": student_name.strip(),
                "Department": department,
                "Subject": subject,
                "Teaching": teaching,
                "Content": content,
                "Laboratory": laboratory,
                "Average Rating": round(average, 2),
                "Suggestions": suggestions.strip() or "No suggestions"
            }
            st.session_state.feedback_records.append(record)
            st.success("Thank you! Your feedback has been submitted.")

    records = st.session_state.feedback_records

    if records:
        st.divider()
        st.subheader("Feedback Summary")
        feedback_df = pd.DataFrame(records)

        avg_teaching = feedback_df["Teaching"].mean()
        avg_content = feedback_df["Content"].mean()
        avg_lab = feedback_df["Laboratory"].mean()
        overall_average = feedback_df["Average Rating"].mean()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Teaching Average", f"{avg_teaching:.2f}/5")
        m2.metric("Content Average", f"{avg_content:.2f}/5")
        m3.metric("Lab Average", f"{avg_lab:.2f}/5")
        m4.metric("Overall Average", f"{overall_average:.2f}/5")

        st.subheader("Average Rating Trend")
        trend_df = feedback_df[["Average Rating"]].reset_index()
        trend_df = trend_df.rename(columns={"index": "Submission"})
        trend_df["Submission"] = trend_df["Submission"] + 1
        st.line_chart(trend_df.set_index("Submission")["Average Rating"])

        st.subheader("Submitted Feedback")
        st.dataframe(feedback_df, use_container_width=True, hide_index=True)
    else:
        st.info("No feedback has been submitted yet.")


# ---------------------------------------------------------
# MODULE 5: IMAGE UPLOAD DASHBOARD
# ---------------------------------------------------------
def image_upload_page():
    st.title("🖼️ Image Upload Dashboard")
    st.write("Upload one or more JPG, JPEG or PNG images to create a gallery.")

    uploaded_files = st.file_uploader(
        "Choose images",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        key="image_uploader"
    )

    if uploaded_files:
        existing_names = {item["name"] for item in st.session_state.uploaded_images}

        for uploaded_file in uploaded_files:
            if uploaded_file.name not in existing_names:
                image_bytes = uploaded_file.getvalue()
                try:
                    with Image.open(BytesIO(image_bytes)) as img:
                        img.verify()
                    st.session_state.uploaded_images.append({
                        "name": uploaded_file.name,
                        "bytes": image_bytes
                    })
                    existing_names.add(uploaded_file.name)
                except Exception:
                    st.warning(f"{uploaded_file.name} is not a valid image and was skipped.")

    images = st.session_state.uploaded_images

    if images:
        st.subheader(f"Image Gallery ({len(images)} images)")
        columns_per_row = 3

        for start in range(0, len(images), columns_per_row):
            columns = st.columns(columns_per_row)

            for offset, item in enumerate(images[start:start + columns_per_row]):
                with columns[offset]:
                    with Image.open(BytesIO(item["bytes"])) as img:
                        width, height = img.size
                        image_format = img.format or "Unknown"
                        st.image(img.copy(), caption=item["name"], use_container_width=True)

                    size_kb = len(item["bytes"]) / 1024
                    st.write(f"**Dimensions:** {width} × {height} px")
                    st.write(f"**Format:** {image_format}")
                    st.write(f"**File size:** {size_kb:.2f} KB")

        if st.button("Clear Image Gallery"):
            st.session_state.uploaded_images = []
            st.rerun()
    else:
        st.info("Upload images to see them displayed in your gallery.")


# ---------------------------------------------------------
# MAIN APPLICATION: LOGIN GATE + SIDEBAR NAVIGATION
# ---------------------------------------------------------
if not st.session_state.logged_in:
    login_page()

else:
    st.sidebar.title("🎓 College Portal")
    st.sidebar.write("Welcome, Student!")

    menu = st.sidebar.selectbox(
        "Choose a Module",
        [
            "Home",
            "Sales Analysis",
            "Student Profile",
            "Student Feedback",
            "Image Upload",
            "Fee Payment"
        ]
    )

    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

    st.sidebar.divider()
    st.sidebar.caption("College Management & Analytics Dashboard")

    if menu == "Home":
        st.title("🎓 College Management & Analytics Dashboard")
        st.subheader("Welcome to your student portal!")
        st.write(
            "Use the navigation menu on the left to explore the five modules "
            "of this application."
        )

        card1, card2, card3 = st.columns(3)
        card1.metric("Application Modules", "5")
        card2.metric("Login Status", "Active")
        card3.metric("Project", "Python + Streamlit")

        st.divider()
        st.subheader("Available Modules")
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Sales", "👨‍🎓 Profile", "💬 Feedback", "🖼️ Images", "🔐 Account"
        ])
        with tab1:
            st.write("Analyse sales records, apply filters and view charts.")
        with tab2:
            st.write("Create and view a student profile.")
        with tab3:
            st.write("Submit ratings and suggestions.")
        with tab4:
            st.write("Upload multiple images and view the gallery.")
        with tab5:
            st.write("You are currently logged in.")

    elif menu == "Sales Analysis":
        sales_analysis_page()

    elif menu == "Student Profile":
        student_profile_page()

    elif menu == "Student Feedback":
        student_feedback_page()

    elif menu == "Image Upload":
        image_upload_page()
    elif menu == "Fee Payment":
        fee_payment_page()

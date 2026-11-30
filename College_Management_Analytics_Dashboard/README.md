# College Management & Analytics Dashboard

A beginner-friendly five-module Streamlit mini-project based on the trainer's project brief.

## Modules

1. **Login** – username/password validation, `st.session_state`, success/error messages and logout.
2. **Sales Analysis** – bundled sample CSV or CSV upload, product/category/region filters, revenue/units/average metrics, sales table, product-wise bar chart and category-wise pie chart.
3. **Student Profile** – personal and academic information form, validation, and saved profile display.
4. **Student Feedback** – student/department/subject details, three 1-to-5 ratings, suggestions, stored submissions, average metrics and rating trend.
5. **Image Upload** – multiple JPG/JPEG/PNG uploads, gallery layout, filename, dimensions, format and file size.

## Requirements

- Python 3.10 or newer recommended
- VS Code (optional)
- Internet access for installing packages

## Setup on Windows (PowerShell)

1. Extract the ZIP file.
2. Open the extracted `College_Management_Analytics_Dashboard` folder in VS Code.
3. Open the VS Code terminal in that folder.
4. (Optional but recommended) Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

5. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

6. Run the app:

```powershell
python -m streamlit run app.py
```

The app normally opens at `http://localhost:8501`.

## Demo login

- Username: `student`
- Password: `python123`

These credentials are hardcoded only for this educational demonstration. This is not production-grade authentication.

## Sales CSV format

The sales CSV must contain these exact column names:

- `Product`
- `Category`
- `Region`
- `Units`
- `Revenue`

A sample `sales.csv` is included.

## Notes

- Profile, feedback and image data are stored in Streamlit session state. They remain available during the current browser session but are not saved permanently to a database.
- Uploaded sales data is analysed in memory; the source CSV is not modified.
- If you change the CSV column names, update the required-column check and the corresponding analysis code in `app.py`.
- This is a learning project. For real deployment, add secure authentication, persistent database storage, access controls and file-upload limits.

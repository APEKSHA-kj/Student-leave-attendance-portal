 Student Leave & Attendance Management Portal

A web-based application that helps students manage their attendance and submit leave requests, while allowing faculty members to review, approve, or reject those requests.

 Project Overview

The Student Leave & Attendance Management Portal is developed to simplify attendance monitoring and leave management in an academic environment.

Students can view their attendance records, apply for leave, and track request statuses. Faculty members can view submitted leave applications and approve or reject them.

 Features

 Student Module
- Student login and authentication.
- View attendance records.
- View attendance percentage.
- Select courses from a dropdown.
- Submit leave applications.
- View leave request history.
- Track pending, approved, and rejected requests.

 Faculty Module
- Faculty login and authentication.
- View student leave requests.
- View course and leave details.
- Approve leave applications.
- Reject leave applications.

 Technologies Used

| Category | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | MySQL |
| Database Connector | MySQL Connector/Python |
| Environment Configuration | python-dotenv |
| Code Editor | Visual Studio Code |

 Project Structure

text
Student-leave-attendance-portal/
│
├── backend/
│   ├── app.py
│   ├── seed.py
│   └── requirements.txt
│
├── database/
│   └── schema.sql
│
├── frontend/
│   ├── index.html
│   ├── dashboard.html
│   ├── styles.css
│   └── app.js
│
├── .env
├── .env.example
├── .gitignore
└── README.md
```

 Installation and Setup

 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

 2. Navigate to the project folder

```bash
cd Student-leave-attendance-portal
```

 3. Create a virtual environment

```bash
python -m venv .venv
```

 4. Activate the virtual environment (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

 5. Install dependencies

```bash
python -m pip install -r backend/requirements.txt
```

 6. Configure environment variables

Create your `.env` file using `.env.example` as a reference.

Configure your MySQL connection details using the variable names already defined in the example file.

 7. Set up the database

Open MySQL and execute:

```sql
SOURCE path/to/Student-leave-attendance-portal/database/schema.sql;
```

 8. Insert sample data

```bash
python backend/seed.py
```

 9. Run the application

```bash
python backend/app.py
```

 10. Open in your browser

```text
http://127.0.0.1:5000
```

 Sample Login Credentials

For local demonstration (if the sample accounts are created by the seed script):

Student
- Email: student@example.com
- Password: Student@123

**Faculty**
- Email: faculty@example.com
- Password: Faculty@123

 Application Workflow

1. Student logs into the portal.
2. Student views attendance details.
3. Student selects a course and submits a leave application.
4. The application is stored in the MySQL database.
5. Faculty logs into the portal.
6. Faculty reviews the leave application.
7. Faculty approves or rejects the request.
8. Student views the updated request status.

 Future Enhancements

- Email notifications for leave request updates.
- Attendance reports and downloadable summaries.
- Additional faculty and administrator roles.
- Improved reporting and analytics.

 Project Status

Core student and faculty workflows have been implemented and tested locally, including attendance display, leave submission, approval, and rejection.



Developed as an academic project.
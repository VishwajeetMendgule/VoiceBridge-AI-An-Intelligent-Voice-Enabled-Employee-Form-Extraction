# WTFix -- Employee Bottleneck Feedback

WTFix is a Flask-based application that helps employees report workplace
bottlenecks using voice or text. A Groq-powered AI extraction step
converts the transcript into structured form fields. Employees can
review and edit the answers before submitting them.

## Features

-   Voice input using the browser's Web Speech API
-   English (India), Hindi, and Marathi speech recognition options
-   AI-powered extraction using Groq
-   Editable answers before submission
-   SQLite storage for employee responses
-   Admin login and dashboard
-   Excel export of submissions

## Project Structure

``` text
WTFix/
├── app.py
├── agent.py
├── database.py
├── excel_handler.py
├── requirements.txt
├── .env
├── template/
│   ├── form.html
│   ├── admin_login.html
│   └── admin_dashboard.html
└── static/
    ├── style.css
    └── speech.js
```

## Requirements

-   Python 3
-   Groq API key
-   Dependencies listed in `requirements.txt`

## Setup

1.  Open a terminal in the project directory.

2.  Create and activate a Python virtual environment.

3.  Install dependencies:

    ``` bash
    uv add -r requirements.txt
    ```

4.  Create a `.env` file in the project root:

    ``` env
    GROQ_API_KEY=your_groq_api_key
    ADMIN_USERNAME=admin
    ADMIN_PASSWORD=your_werkzeug_password_hash
    SECRET_KEY=your_random_secret_key
    FLASK_ENV=development
    ```

    `ADMIN_PASSWORD` must be a Werkzeug password hash because the
    application uses `check_password_hash()`.

5.  Start the application:

    ``` bash
    python app.py
    ```

6.  Open `http://127.0.0.1:5000/` in your browser.

## How to Use

1.  Open the employee form.
2.  Select a speech language and record a response, or type into the
    transcript box.
3.  Click **Extract Form Answers**.
4.  Review and edit the extracted answers.
5.  Click **Submit Response**.

The administrator can sign in at `/admin/login`, view submissions at
`/admin`, and download the Excel file from the dashboard.

## Database

Employee responses are stored in `responses.db` (SQLite). Keep this file
safe and do not delete it when updating the application.

## PythonAnywhere Deployment

The application can be hosted on PythonAnywhere. Configure the virtual
environment, WSGI file, static-file mapping, and environment variables
in the PythonAnywhere Web tab.

Hosted browser speech recognition requires a supported browser and
HTTPS.

## Notes

-   Do not commit `.env`, API keys, password hashes, or the production
    database to a public repository.
-   Use a strong, unique Flask `SECRET_KEY`.
-   After deployment, test voice recognition, Groq extraction, form
    submission, admin login, and Excel export.

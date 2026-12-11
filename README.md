# Student Management System

A small beginner-friendly web application for managing student records. The frontend uses HTML, CSS, and JavaScript; Flask provides a REST API; SQLite stores records in `database/students.db`.

## Project structure

```text
student-management-system/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── backend/
│   ├── app.py
│   └── database.py
├── database/
│   └── students.db       # Created automatically when the app starts
├── requirements.txt
├── README.md
└── .gitignore
```

The empty `database` folder is kept in Git with `.gitkeep`. The generated SQLite database is ignored by Git so each clone gets its own local records.

## Run locally

You need Python 3.8 or newer.

1. Open a terminal in the `student-management-system` folder.
2. Create and activate a virtual environment (recommended):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, activate it with `source .venv/bin/activate`.
3. Install Flask:

   ```powershell
   python -m pip install -r requirements.txt
   ```
4. Start the server:

   ```powershell
   python backend/app.py
   ```
5. Open <http://127.0.0.1:5000> in your browser.

The app creates the `database` folder and `students.db` file, including the `students` table, automatically. Stop the development server with `Ctrl+C`.

## Use the application

- **Add:** Fill in all six fields and select **Add student**. USN and email must be unique.
- **View:** Registered students appear in the directory table. Refreshing the page reloads them from SQLite.
- **Search:** Type part of a name, USN, email, department, or phone number into the search field.
- **Update:** Select **Edit** in a student's row, change the form values, and select **Save changes**. Use **Cancel** to leave edit mode.
- **Delete:** Select **Delete** and confirm the prompt.

Semester must be from 1 to 8. Email and phone number are checked before a record is saved.

## REST API

The API uses JSON and is served by the same Flask application as the frontend.

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/api/students` | Return all students |
| `POST` | `/api/students` | Add a student |
| `PUT` | `/api/students/<id>` | Update a student's details |
| `DELETE` | `/api/students/<id>` | Delete a student |

A student JSON object looks like this:

```json
{
  "name": "Asha Rao",
  "usn": "1AB23CS001",
  "email": "asha@example.com",
  "department": "Computer Science",
  "semester": "5",
  "phone": "+91 98765 43210"
}
```

## Git and GitHub workflow

The commands below assume this is a new local project and that you want `main` as the primary branch. Run them from the `student-management-system` folder. First create a small setup commit on `main`, then put the application implementation in the requested feature branch.

```bash
git init
git branch -M main
git add README.md .gitignore requirements.txt
git commit -m "Add project setup files"
git switch -c feature/student-crud
git add .
git commit -m "Build student CRUD application"
git switch main
git merge feature/student-crud
git remote add origin https://github.com/<your-username>/<your-repository>.git
git push -u origin main
git push -u origin feature/student-crud
```

What each command does:

- `git init` starts version control in this folder.
- `git branch -M main` names the primary branch `main`.
- `git add README.md .gitignore requirements.txt` stages the initial setup files.
- `git commit -m "Add project setup files"` saves those staged files as the initial commit.
- `git switch -c feature/student-crud` creates and switches to the feature branch.
- `git add .` stages all new and changed project files. The generated `students.db` is excluded by `.gitignore`.
- `git commit -m "Build student CRUD application"` saves the application as a separate feature commit.
- `git switch main` returns to the primary branch.
- `git merge feature/student-crud` brings the feature branch changes into `main`.
- `git remote add origin ...` connects this local project to your GitHub repository. Replace both placeholders with your repository details.
- `git push -u origin main` uploads `main` and remembers its GitHub upstream.
- `git push -u origin feature/student-crud` uploads the feature branch too.

If your course requires `master`, replace `main` with `master` consistently. Create an empty repository on GitHub first; do not initialize it there with a README if you are following these commands exactly.

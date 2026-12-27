
# Personal Garage 🚗

A multi-user Garage Management System built with **Python and Django**. Users can register, manage their personal vehicle collections, upload vehicle images, and search and filter their vehicles through a responsive dashboard.

## Features

- **User Authentication:** Account registration, login and logout.
- **Personal Dashboards:** Each user sees only their own vehicles.
- **Vehicle Management:** Add, view, edit and delete vehicles (CRUD).
- **Image Uploads:** Upload and display vehicle photographs.
- **Live Search:** Search vehicles dynamically without refreshing the page.
- **Filtering:** Filter vehicles by model year and engine type.
- **Form Validation:** Validate vehicle information and prevent duplicate registration numbers per user.
- **Ownership Security:** Users cannot access or modify another user's vehicles.
- **Automated Tests:** 12 tests covering security, ownership and form validation.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Programming language |
| Django 6.1.4 | Backend web framework |
| SQLite | Database |
| HTML5 | Page structure |
| CSS3 | Styling |
| JavaScript | Live search |
| Pillow | Image handling |
| Git & GitHub | Version control |

## Project Structure

```text
Personal-Garage/
├── accounts/
│   ├── migrations/
│   ├── forms.py
│   ├── urls.py
│   └── views.py
├── config/
│   ├── settings.py
│   └── urls.py
├── garage/
│   ├── migrations/
│   ├── tests.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── static/
│   ├── css/style.css
│   └── js/live-search.js
├── templates/
│   ├── partials/
│   └── registration/
├── manage.py
├── requirements.txt
└── README.md
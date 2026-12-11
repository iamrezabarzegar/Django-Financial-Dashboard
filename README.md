# Payments and Installments Dashboard

A Django staff dashboard for the money side of a teaching business: payments in and out, agreements with students and teachers, and the installment schedules that follow from them. Staff sign in to a dashboard with Chart.js summaries, searchable lists with print and CSV export, and an Excel upload in the Django admin for adding records in bulk.

![Dashboard with fictional data: summary rows per payment, a list of recent activity, a line chart of profit, loss and income per day, and pie charts of incoming against outgoing amounts and of the largest payments](docs/images/dashboard.png)

*The staff dashboard on a fresh database filled with fictional records by the `load_demo_data` command.*

## What it does

- **Sign-in for staff only.** Every page except the sign-in page requires a staff or superuser account. After five failed attempts in one browser session, the page refuses further tries.
- **Dashboard.** A list of recent activity with search by name, a date range and a "last N" control; a summary of profit, loss and income for each payment name; a line chart grouped by day, week, month or year; and two pie charts, incoming against outgoing amounts and the largest payments by name.
- **Lists and detail pages** for payments, products, courses, students, teachers, bank accounts and installments. Each list can be searched, sorted and filtered, rows can be selected, and the selection or the filtered list can be printed or downloaded as CSV.
- **Excel upload.** In the Django admin, a workbook can be uploaded for a model. pandas reads it, blank rows are skipped, and each row is turned into a record, with related records looked up by their IDs.

## Data model

All 18 models live in the `payments` app:

| Group | Models |
|---|---|
| People | `Person`, `Student`, `Teacher` (students and teachers point to a person) |
| Payments | `Payment`, `PaymentFile`, `PaymentMethod`, `PaymentType`, `PaymentCategory`, `Status`, `BankAccount` |
| Teaching | `Olympiad`, `Product`, `Course`, `StudentAgreement`, `TeacherAgreement` |
| Installments | `PaymentAgreement`, `Installment`, `InstallmentStatus` |

A payment has a name, a two-decimal amount, a creation time set when it is saved, and links to a person, a method, a status, a category, a type and optionally a bank account. A payment agreement belongs to one student or teacher agreement, has a direction (in or out) and a total, and owns its installments, each with an amount, a due date, an optional received date and a status.

The dashboard's net figure for a period is

$$\text{net} = \sum_{\text{type} = \text{incoming}} a_i - \sum_{\text{type} = \text{outgoing}} a_j,$$

where the sums run over payments whose type title is exactly `incoming` or `outgoing`; payments of any other type appear only in the type chart.

## Screens

<img src="docs/images/payment-list.png" alt="Payment list with names, amounts and dates of fictional tuition payments, page controls, and Print and Download CSV buttons" width="49%"> <img src="docs/images/installment-list.png" alt="Installment list with amounts, due dates, received dates, statuses and the payment agreement of each installment" width="49%">

*Left: the payment list. Right: the installment list, with paid, pending and overdue installments.*

<img src="docs/images/course-list.png" alt="Course list with two fictional courses, their teachers, olympiads, session times and dates" width="49%">

*The course list.*

## Checks

The project report describes checks with fictional data on a new SQLite database: uploading a four-row workbook twice left four payments; a workbook whose second row had an unknown payment type reported failure but kept its first row; and incoming payments of 120.50 and 20.00 against an outgoing 45.25 gave a net of 95.25, with a payment of another type left out.

On 11 December 2026 I set the project up from scratch with Python 3.11 and Django 5.1.4: `manage.py check` found no issues, `migrate` built the database from the migrations, `load_demo_data` added 10 people, 2 courses, 23 payments and 32 installments, and every page above rendered after signing in with a staff account. Without signing in, the dashboard redirected to the sign-in page. Django 5.1.4 and sqlparse 0.5.2 have published security advisories, so I then moved the pins to Django 5.2.20, the long-term support release, and sqlparse 0.6.1. With them, the same setup passed again, and all 23 staff pages and data feeds answered with status 200 after signing in.

## Running it

```bash
cd first_project
python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
python manage.py migrate
python manage.py load_demo_data      # optional: fictional records for a first look
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/ and sign in with the account you created. `load_demo_data` refuses to run on a database that already holds payments.

| Variable | Meaning |
|---|---|
| `DJANGO_SECRET_KEY` | the secret key; without it a random key is made at start-up, which signs everyone out on every restart |
| `DJANGO_DEBUG` | `True` by default; set to `False` in production |
| `DJANGO_ALLOWED_HOSTS` | comma-separated host names, needed when `DJANGO_DEBUG` is `False` |

`.env.example` lists the same variables.

The [notebook](Django_Financial_Dashboard_Project_Reza_Barzegar.ipynb) walks through the project file by file, with screenshots from 2025.

## Project layout

```
first_project/
  manage.py
  requirements.txt
  first_project/          settings and root URLs
  payments/
    models.py             the 18 models
    admin.py              admin registration and the Excel upload
    views.py              pages and the JSON feeds they read
    urls.py               page and feed routes
    templates/            dashboard, lists, detail pages and admin templates
    static/               CSS, JavaScript and icons
    management/commands/  load_demo_data
    migrations/
docs/                     project report (PDF and Word) and README images
Django_Financial_Dashboard_Project_Reza_Barzegar.ipynb   walkthrough notebook
```

## Limitations

- The two tests in `payments/tests.py` predate the current models and fail: they assign plain text to fields that are now foreign keys and call a URL that no longer exists.
- Migrations 0009 and 0010 add an `ExcelUpload` model and links to it that `models.py` no longer declares. `migrate` works on a fresh database, but `makemigrations` proposes removing them.
- The Excel upload saves rows one by one, so a workbook that fails part-way keeps the rows before the failure.
- The weekly grouping in the chart builds its key from the year and the day of the month of the week's first day, so weeks from different months can share a bucket.
- The net figure is the difference between recorded incoming and outgoing payments; it does not include installments that are still due.
- `views.py` defines four views twice; the later definitions are the ones in use.
- The limit of five sign-in attempts is kept in the browser session, so a new session starts the count again.

## Report

[Project report (PDF)](docs/Payments%20and%20Installments%20Dashboard%20-%20Project%20Report.pdf) · [Word version](docs/Payments%20and%20Installments%20Dashboard%20-%20Project%20Report.docx)

## License

This project is released under the MIT License. See [LICENSE](LICENSE).

---

Reza Barzegar, B.Sc. student in Mechanical Engineering, Sharif University of Technology

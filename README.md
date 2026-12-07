# Payments and Installments Dashboard

This is a Django staff dashboard for payment activity and installment schedules. It includes a Chart.js payment summary, separate lists and detail pages, and Excel intake through Django admin. The verified source dates to September 2025.

[Project report (PDF)](docs/Payments%20and%20Installments%20Dashboard%20-%20Project%20Report.pdf) · [Editable report (Word)](docs/Payments%20and%20Installments%20Dashboard%20-%20Project%20Report.docx)

## Workflows

- Use the payment dashboard to review recent records and summarize incoming and outgoing amounts by date. The displayed net is the sum of incoming amounts minus the sum of outgoing amounts.
- Review agreement-linked installments in a separate list with due dates, optional received dates, and status. Search or filter the list and export selected or filtered rows as CSV.
- Add supported records from an Excel workbook through the corresponding Django admin model. Payment import resolves related records by identifier.

## Source map

| Path | Contents |
| --- | --- |
| `first_project/payments/models.py` | Payments, agreements, installments, and supporting records |
| `first_project/payments/admin.py` | Model-specific Excel upload and row handling |
| `first_project/payments/views.py` | Staff pages and JSON feeds |
| `first_project/payments/templates/payments/` | Payment dashboard and installment interface |

The report documents checks with fictional records in an in-memory database. It records both a partial-write case in workbook intake and a collision between different weeks in the weekly chart grouping.

"""Load fictional demo records so the dashboard can be explored on a fresh database.

Usage, from first_project/:
    python manage.py migrate
    python manage.py load_demo_data
    python manage.py createsuperuser

Every name, ID and account number here is invented. The command refuses to run
when the database already holds payments, so it cannot mix demo rows into real data.
"""
import datetime
import random
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from payments.models import (
    BankAccount, Course, Installment, InstallmentStatus, Olympiad, Payment, PaymentAgreement,
    PaymentCategory, PaymentMethod, PaymentType, Person, Product, Status, Student, StudentAgreement,
    Teacher, TeacherAgreement,
)

STUDENTS = ["Ava North", "Ben Rivers", "Cleo Stone", "Dan Brooks", "Eli Woods", "Fay Lane", "Gus Hill", "Ivy Marsh"]
TEACHERS = ["Iris Vale", "Omar Reed"]


class Command(BaseCommand):
    help = "Loads fictional students, teachers, courses, payments and installments."

    def add_arguments(self, parser):
        parser.add_argument("--seed", type=int, default=7, help="random seed for amounts and dates")

    @transaction.atomic
    def handle(self, *args, **options):
        if Payment.objects.exists():
            raise CommandError("The database already has payments; load the demo data into a fresh database.")
        rng = random.Random(options["seed"])
        now = timezone.now()

        method = {t: PaymentMethod.objects.create(title=t) for t in ("Bank transfer", "Card", "Cash")}
        ptype = {t: PaymentType.objects.create(title=t) for t in ("incoming", "outgoing")}
        status = {t: Status.objects.create(title=t) for t in ("Confirmed", "Pending")}
        category = {n: PaymentCategory.objects.create(name=n, type=k) for n, k in
                    (("Tuition", "incoming"), ("Teacher fees", "outgoing"), ("Books", "outgoing"), ("Rent", "outgoing"))}
        inst_status = {t: InstallmentStatus.objects.create(title=t) for t in ("Paid", "Pending", "Overdue")}
        bank = [BankAccount.objects.create(name="Demo Bank checking", bank_number="1000200030", description="Fictional account"),
                BankAccount.objects.create(name="Demo Bank savings", bank_number="1000200040", description="Fictional account")]

        def person(name, n):
            return Person.objects.create(name=name, national_id=str(9000000000 + n))

        teachers = []
        for i, name in enumerate(TEACHERS, start=1):
            p = person(name, 100 + i)
            teachers.append(Teacher.objects.create(person=p, name=name, national_id=p.national_id))
        students = []
        for i, name in enumerate(STUDENTS, start=1):
            p = person(name, i)
            students.append(Student.objects.create(person=p, name=name, national_id=p.national_id))

        olympiads = [Olympiad.objects.create(title="Physics olympiad preparation"),
                     Olympiad.objects.create(title="Mathematics olympiad preparation")]
        courses = []
        for k, (title, teacher, olympiad, fee) in enumerate((("Mechanics, autumn term", teachers[0], olympiads[0], 900),
                                                             ("Number theory, autumn term", teachers[1], olympiads[1], 750))):
            product = Product.objects.create(title=title + " package", description="Fictional course package",
                                             amount=Decimal(fee), teacher=teacher)
            start = (now - datetime.timedelta(days=60)).date()
            courses.append(Course.objects.create(related_product=product, title=title, session_time=datetime.time(16 + k, 0),
                                                 start_date=start, end_date=start + datetime.timedelta(days=120),
                                                 teacher=teacher, olympiad=olympiad))
            share = TeacherAgreement.objects.create(teacher=teacher, product=product, amount=Decimal(fee * 2))
            pa = PaymentAgreement.objects.create(teacher_agreement=share, payment_direction="out", total_amount=fee * 2)
            for m in range(4):
                due = now + datetime.timedelta(days=30 * (m - 2))
                paid = m < 2
                Installment.objects.create(payment_agreement=pa, amount=fee / 2, due_date=due,
                                           received_date=due if paid else None,
                                           status=inst_status["Paid" if paid else "Pending"])

        for i, student in enumerate(students):
            course = courses[i % 2]
            fee = course.related_product.amount
            agreement = StudentAgreement.objects.create(student=student, course=course, amount=fee)
            pa = PaymentAgreement.objects.create(student_agreement=agreement, payment_direction="in", total_amount=int(fee))
            for m in range(3):
                due = now + datetime.timedelta(days=30 * (m - 1) + i)
                if m == 0:
                    received, st = due - datetime.timedelta(days=rng.randint(0, 3)), "Paid"
                elif due < now:
                    received, st = None, "Overdue"
                else:
                    received, st = None, "Pending"
                Installment.objects.create(payment_agreement=pa, amount=float(fee) / 3, due_date=due,
                                           received_date=received, status=inst_status[st])

        rows = []
        for i, student in enumerate(students):
            for m in range(2):
                rows.append((f"Tuition, {student.name}", Decimal(rng.randint(240, 320)), student.person, "incoming", "Tuition",
                             rng.randint(1, 55)))
        for teacher in teachers:
            for m in range(2):
                rows.append((f"Teacher fee, {teacher.name}", Decimal(rng.randint(400, 520)), teacher.person, "outgoing",
                             "Teacher fees", rng.randint(1, 55)))
        rows.append(("Classroom rent", Decimal(600), teachers[0].person, "outgoing", "Rent", 20))
        rows.append(("Classroom rent", Decimal(600), teachers[0].person, "outgoing", "Rent", 50))
        rows.append(("Problem books", Decimal(135), teachers[1].person, "outgoing", "Books", 33))
        # Oldest first, so that record IDs follow the dates as they would in real use, where the
        # creation time is set automatically when a payment is saved.
        rows.sort(key=lambda row: -row[5])
        for name, amount, who, kind, cat, days_ago in rows:
            pay = Payment.objects.create(name=name, amount=amount, related_person=who, payment_method=rng.choice(list(method.values())),
                                         status=status["Confirmed"], category=category[cat], payment_type=ptype[kind],
                                         related_bank_account=rng.choice(bank), info_text="Fictional demo record")
            Payment.objects.filter(pk=pay.pk).update(datetime=now - datetime.timedelta(days=days_ago, hours=9))

        self.stdout.write(self.style.SUCCESS(
            f"Loaded {Person.objects.count()} people, {Course.objects.count()} courses, {Payment.objects.count()} payments "
            f"and {Installment.objects.count()} installments."))


from datetime import datetime
from decimal import Decimal

from sqlalchemy import select, func, text

from database import init_db, get_session
from models import (
    AdminStaff,
    ClassRegistration,
    Equipment,
    EquipmentIssue,
    FitnessClass,
    FitnessGoal,
    HealthMetric,
    Invoice,
    InvoiceLine,
    Member,
    PTSession,
    Payment,
    Room,
    Trainer,
    TrainerAvailability,
)

# Logged-in member state (CLI-level, not DB session)
current_member_id = None


# Helpers

def parse_datetime(prompt, fmt="%Y-%m-%d %H:%M"):
    while True:
        s = input(f"{prompt} (format {fmt}): ").strip()
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            print("Invalid datetime format, please try again.")


def parse_date(prompt, fmt="%Y-%m-%d"):
    while True:
        s = input(f"{prompt} (format {fmt}, blank to skip): ").strip()
        if not s:
            return None
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            print("Invalid date format, please try again.")


def parse_int(prompt, allow_blank=False):
    while True:
        s = input(prompt).strip()
        if allow_blank and s == "":
            return None
        try:
            return int(s)
        except ValueError:
            print("Please enter a valid integer.")


def parse_decimal(prompt):
    while True:
        s = input(prompt).strip()
        try:
            return Decimal(s)
        except Exception:
            print("Please enter a valid number.")


def require_logged_in_member():
    global current_member_id
    if current_member_id is None:
        print("You must be logged in as a member to do this.")
        return None
    return current_member_id


# Seeding

def seed_data():
    with get_session() as session:
        trainer_count = session.execute(select(func.count(Trainer.id))).scalar_one()
        room_count = session.execute(select(func.count(Room.id))).scalar_one()
        admin_count = session.execute(select(func.count(AdminStaff.id))).scalar_one()
        eq_count = session.execute(select(func.count(Equipment.id))).scalar_one()

        if trainer_count == 0:
            t1 = Trainer(name="Alex Strong", email="alex.trainer@example.com", specialty="Strength")
            t2 = Trainer(name="Bella Cardio", email="bella.trainer@example.com", specialty="Cardio")
            session.add_all([t1, t2])
            print("Seeded trainers.")

        if room_count == 0:
            r1 = Room(name="Studio A", capacity=20, location="1st Floor")
            r2 = Room(name="Studio B", capacity=15, location="1st Floor")
            session.add_all([r1, r2])
            print("Seeded rooms.")

        if admin_count == 0:
            a1 = AdminStaff(name="Admin One", email="admin1@example.com", role="Manager")
            session.add(a1)
            print("Seeded admin staff.")

        if eq_count == 0:
            r1 = session.execute(select(Room).where(Room.name == "Studio A")).scalar_one_or_none()
            r2 = session.execute(select(Room).where(Room.name == "Studio B")).scalar_one_or_none()
            if r1:
                session.add_all([
                    Equipment(room_id=r1.id, name="Treadmill #1", status="OK"),
                    Equipment(room_id=r1.id, name="Bike #1", status="OK"),
                ])
            if r2:
                session.add(Equipment(room_id=r2.id, name="Rowing Machine #1", status="OK"))
            print("Seeded equipment.")


# Member Operations

def member_view_profile():
    member_id = require_logged_in_member()
    if member_id is None:
        return
    with get_session() as session:
        m = session.get(Member, member_id)
        if not m:
            print("Member not found (did it get deleted?).")
            return
        print(f"\n=== Member Profile ===")
        print(f"ID: {m.id}")
        print(f"Name: {m.name}")
        print(f"Email: {m.email}")
        print(f"Phone: {m.phone}")
        print(f"Gender: {m.gender}")
        print(f"DOB: {m.date_of_birth}")
        print(f"Created at: {m.created_at}")


def member_update_profile():
    member_id = require_logged_in_member()
    if member_id is None:
        return
    with get_session() as session:
        m = session.get(Member, member_id)
        if not m:
            print("Member not found.")
            return

        print(f"Updating profile for {m.name} (leave blank to keep current value).")
        new_email = input(f"Email [{m.email}]: ").strip() or m.email
        new_phone = input(f"Phone [{m.phone or ''}]: ").strip() or m.phone
        new_gender = input(f"Gender [{m.gender or ''}]: ").strip() or m.gender
        dob_str = input(f"Date of birth [{m.date_of_birth or ''}] (YYYY-MM-DD, blank to keep): ").strip()
        if dob_str:
            try:
                m.date_of_birth = datetime.strptime(dob_str, "%Y-%m-%d").date()
            except ValueError:
                print("Invalid date, keeping old value.")
        m.email = new_email
        m.phone = new_phone
        m.gender = new_gender
        print("Profile updated.")


def member_add_goal():
    member_id = require_logged_in_member()
    if member_id is None:
        return
    with get_session() as session:
        m = session.get(Member, member_id)
        if not m:
            print("Member not found.")
            return

        desc = input("Goal description: ").strip()
        tw_str = input("Target weight (blank if none): ").strip()
        tbf_str = input("Target body fat % (blank if none): ").strip()

        tw = float(tw_str) if tw_str else None
        tbf = float(tbf_str) if tbf_str else None

        goal = FitnessGoal(
            member_id=member_id,
            description=desc,
            target_weight=tw,
            target_body_fat=tbf,
            is_active=True,
        )
        session.add(goal)
        print("Goal added.")


def member_add_metric():
    member_id = require_logged_in_member()
    if member_id is None:
        return
    with get_session() as session:
        m = session.get(Member, member_id)
        if not m:
            print("Member not found.")
            return

        w_str = input("Weight (kg, blank to skip): ").strip()
        hr_str = input("Heart rate (bpm, blank to skip): ").strip()
        notes = input("Notes (blank to skip): ").strip() or None

        weight = float(w_str) if w_str else None
        heart_rate = int(hr_str) if hr_str else None

        metric = HealthMetric(
            member_id=member_id,
            weight=weight,
            heart_rate=heart_rate,
            notes=notes,
        )
        session.add(metric)
        print("Health metric added.")


def member_view_dashboard():
    member_id = require_logged_in_member()
    if member_id is None:
        return
    with get_session() as session:
        m = session.get(Member, member_id)
        if not m:
            print("Member not found.")
            return

        row = session.execute(
            text("SELECT * FROM member_dashboard_view WHERE member_id = :mid"),
            {"mid": member_id},
        ).mappings().first()

        print(f"\nMember: {m.name} (ID: {m.id})")
        if row:
            print(f"Latest weight: {row['latest_weight']}")
            print(f"Latest heart rate: {row['latest_heart_rate']}")
            print(f"Last metric time: {row['last_metric_time']}")
            print(f"Total classes attended: {row['total_classes_attended']}")
        else:
            print("No metrics or classes yet.")

        goals = session.execute(
            select(FitnessGoal).where(
                FitnessGoal.member_id == member_id,
                FitnessGoal.is_active == True,
            )
        ).scalars().all()
        print("\nActive goals:")
        if not goals:
            print("  (none)")
        else:
            for g in goals:
                print(f"- {g.description} (target wt: {g.target_weight}, target BF: {g.target_body_fat})")


def member_register_class():
    member_id = require_logged_in_member()
    if member_id is None:
        return
    with get_session() as session:
        member = session.get(Member, member_id)
        if not member:
            print("Member not found.")
            return

        now = datetime.utcnow()
        classes = session.execute(
            select(FitnessClass).where(FitnessClass.start_time >= now).order_by(FitnessClass.start_time)
        ).scalars().all()
        if not classes:
            print("No upcoming classes.")
            return

        print("\nUpcoming classes:")
        for c in classes:
            count = session.execute(
                select(func.count(ClassRegistration.id)).where(ClassRegistration.class_id == c.id)
            ).scalar_one()
            print(f"ID {c.id}: {c.name} | {c.start_time} - {c.end_time} | room {c.room_id} | cap {c.capacity} | registered {count}")

        class_id = parse_int("Class ID to register: ")
        fc = session.get(FitnessClass, class_id)
        if not fc:
            print("Class not found.")
            return

        current_count = session.execute(
            select(func.count(ClassRegistration.id)).where(ClassRegistration.class_id == class_id)
        ).scalar_one()
        if current_count >= fc.capacity:
            print("Class is full.")
            return

        existing = session.execute(
            select(ClassRegistration).where(
                ClassRegistration.member_id == member_id,
                ClassRegistration.class_id == class_id,
            )
        ).scalar_one_or_none()
        if existing:
            print("You are already registered in this class.")
            return

        reg = ClassRegistration(member_id=member_id, class_id=class_id)
        session.add(reg)
        print("Registered in class.")


def member_schedule_pt():
    member_id = require_logged_in_member()
    if member_id is None:
        return
    with get_session() as session:
        member = session.get(Member, member_id)
        if not member:
            print("Member not found.")
            return

        trainers = session.execute(select(Trainer).order_by(Trainer.name)).scalars().all()
        if not trainers:
            print("No trainers available.")
            return

        print("Available trainers:")
        for t in trainers:
            print(f"ID {t.id}: {t.name} ({t.specialty or 'N/A'})")

        trainer_id = parse_int("Trainer ID: ")
        trainer = session.get(Trainer, trainer_id)
        if not trainer:
            print("Trainer not found.")
            return

        start = parse_datetime("Session start time")
        end = parse_datetime("Session end time")

        overlap = session.execute(
            select(PTSession).where(
                PTSession.trainer_id == trainer_id,
                PTSession.start_time < end,
                PTSession.end_time > start,
            )
        ).scalars().first()
        if overlap:
            print("Cannot schedule: trainer already has a PT session in this time range.")
            return

        notes = input("Notes (blank to skip): ").strip() or None

        sess = PTSession(
            member_id=member_id,
            trainer_id=trainer_id,
            start_time=start,
            end_time=end,
            notes=notes,
        )
        session.add(sess)
        print("PT session scheduled.")


# Member Registration/Login

def member_register():
    print("\n=== Register New Member ===")
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    dob = parse_date("Date of birth")
    gender = input("Gender (blank to skip): ").strip() or None
    phone = input("Phone (blank to skip): ").strip() or None

    with get_session() as session:
        existing = session.execute(select(Member).where(Member.email == email)).scalar_one_or_none()
        if existing:
            print("A member with that email already exists. ID:", existing.id)
            return

        m = Member(
            name=name,
            email=email,
            date_of_birth=dob,
            gender=gender,
            phone=phone,
        )
        session.add(m)
        session.flush()
        print(f"Member registered with ID: {m.id}")


def member_login():
    global current_member_id
    print("\n=== Member Login ===")
    member_id = parse_int("Member ID: ")
    with get_session() as session:
        m = session.get(Member, member_id)
        if not m:
            print("Member not found.")
            return
        current_member_id = m.id
        print(f"Logged in as {m.name} (ID: {m.id}).")


def member_logout():
    global current_member_id
    if current_member_id is None:
        print("No member is currently logged in.")
    else:
        print(f"Member ID {current_member_id} logged out.")
        current_member_id = None


# Trainer Operations

def trainer_set_availability():
    print("\n=== Set Trainer Availability ===")
    trainer_id = parse_int("Trainer ID: ")
    with get_session() as session:
        trainer = session.get(Trainer, trainer_id)
        if not trainer:
            print("Trainer not found.")
            return

        start = parse_datetime("Availability start")
        end = parse_datetime("Availability end")

        overlap = session.execute(
            select(TrainerAvailability).where(
                TrainerAvailability.trainer_id == trainer_id,
                TrainerAvailability.start_time < end,
                TrainerAvailability.end_time > start,
            )
        ).scalars().first()
        if overlap:
            print("This overlaps with an existing availability block. Not adding.")
            return

        av = TrainerAvailability(trainer_id=trainer_id, start_time=start, end_time=end)
        session.add(av)
        print("Availability added.")


def trainer_view_schedule():
    print("\n=== View Trainer Schedule ===")
    trainer_id = parse_int("Trainer ID: ")
    with get_session() as session:
        trainer = session.get(Trainer, trainer_id)
        if not trainer:
            print("Trainer not found.")
            return

        print(f"\nSchedule for {trainer.name}\n")

        classes = session.execute(
            select(FitnessClass).where(FitnessClass.trainer_id == trainer_id).order_by(FitnessClass.start_time)
        ).scalars().all()
        print("Group classes:")
        if not classes:
            print("  (none)")
        else:
            for c in classes:
                print(f"- {c.name}: {c.start_time} - {c.end_time} in room {c.room_id}")

        pts = session.execute(
            select(PTSession).where(PTSession.trainer_id == trainer_id).order_by(PTSession.start_time)
        ).scalars().all()
        print("\nPT sessions:")
        if not pts:
            print("  (none)")
        else:
            for s in pts:
                print(f"- Member {s.member_id}: {s.start_time} - {s.end_time} ({s.notes or ''})")


def trainer_lookup_member():
    print("\n=== Trainer Lookup Member ===")
    name = input("Search by member name (partial OK): ").strip()
    with get_session() as session:
        members = session.execute(
            select(Member).where(Member.name.ilike(f"%{name}%")).order_by(Member.name)
        ).scalars().all()
        if not members:
            print("No members found.")
            return

        for m in members:
            print(f"\nMember {m.id}: {m.name} ({m.email})")
            metric = session.execute(
                select(HealthMetric).where(HealthMetric.member_id == m.id).order_by(HealthMetric.recorded_at.desc())
            ).scalars().first()
            if metric:
                print(f"  Latest metric: wt {metric.weight}, HR {metric.heart_rate} at {metric.recorded_at}")
            else:
                print("  No metrics yet.")

            goals = session.execute(
                select(FitnessGoal).where(
                    FitnessGoal.member_id == m.id,
                    FitnessGoal.is_active == True,
                )
            ).scalars().all()
            print("  Active goals:")
            if not goals:
                print("    (none)")
            else:
                for g in goals:
                    print(f"    - {g.description} (target wt {g.target_weight}, BF {g.target_body_fat})")


# Admin Operations

def admin_create_class():
    print("\n=== Create Fitness Class ===")
    with get_session() as session:
        trainers = session.execute(select(Trainer).order_by(Trainer.name)).scalars().all()
        rooms = session.execute(select(Room).order_by(Room.name)).scalars().all()

        if not trainers or not rooms:
            print("Need trainers and rooms to create classes. Make sure seeding ran.")
            return

        print("Available trainers:")
        for t in trainers:
            print(f"ID {t.id}: {t.name} ({t.specialty or 'N/A'})")

        print("\nAvailable rooms:")
        for r in rooms:
            print(f"ID {r.id}: {r.name} (capacity {r.capacity})")

        name = input("Class name: ").strip()
        trainer_id = parse_int("Trainer ID: ")
        room_id = parse_int("Room ID: ")
        capacity = parse_int("Capacity: ")
        start = parse_datetime("Class start time")
        end = parse_datetime("Class end time")

        trainer = session.get(Trainer, trainer_id)
        room = session.get(Room, room_id)
        if not trainer or not room:
            print("Trainer or room not found.")
            return

        if capacity > room.capacity:
            print(f"Capacity cannot exceed room capacity ({room.capacity}).")
            return

        conflict = session.execute(
            select(FitnessClass).where(
                FitnessClass.room_id == room_id,
                FitnessClass.start_time < end,
                FitnessClass.end_time > start,
            )
        ).scalars().first()
        if conflict:
            print("Room is already booked for another class in that time range.")
            return

        fc = FitnessClass(
            name=name,
            trainer_id=trainer_id,
            room_id=room_id,
            start_time=start,
            end_time=end,
            capacity=capacity,
        )
        session.add(fc)
        session.flush()
        print(f"Class created with ID {fc.id}.")


def admin_log_equipment_issue():
    print("\n=== Log or Resolve Equipment Issue ===")
    with get_session() as session:
        eqs = session.execute(select(Equipment).order_by(Equipment.id)).scalars().all()
        if not eqs:
            print("No equipment found.")
            return

        print("Equipment list:")
        for e in eqs:
            print(f"ID {e.id}: {e.name} (room {e.room_id}, status {e.status})")

        eq_id = parse_int("Equipment ID: ")
        eq = session.get(Equipment, eq_id)
        if not eq:
            print("Equipment not found.")
            return

        print("Enter an issue description to LOG a new issue.")
        print("Leave blank to RESOLVE all open issues for this equipment and mark it OK.")
        desc = input("Issue description (blank to resolve): ").strip()

        if desc == "":
            open_issues = session.execute(
                select(EquipmentIssue).where(
                    EquipmentIssue.equipment_id == eq_id,
                    EquipmentIssue.status != "RESOLVED",
                )
            ).scalars().all()
            if not open_issues:
                print("No open issues to resolve for this equipment.")
                return
            for issue in open_issues:
                issue.status = "RESOLVED"
            eq.status = "OK"
            print(f"Resolved {len(open_issues)} issue(s) and marked equipment as OK.")
        else:
            issue = EquipmentIssue(
                equipment_id=eq_id,
                description=desc,
                status="OPEN",
            )
            eq.status = "OUT_OF_ORDER"
            session.add(issue)
            print("Issue logged and equipment marked OUT_OF_ORDER.")


def admin_create_invoice():
    print("\n=== Create Invoice ===")
    member_id = parse_int("Member ID: ")
    with get_session() as session:
        member = session.get(Member, member_id)
        if not member:
            print("Member not found.")
            return

        inv = Invoice(member_id=member_id, total_amount=Decimal("0.00"), status="PENDING")
        session.add(inv)
        session.flush()

        total = Decimal("0.00")
        while True:
            desc = input("Line description (blank to finish): ").strip()
            if not desc:
                break
            amt = parse_decimal("Amount: ")
            line = InvoiceLine(invoice_id=inv.id, description=desc, amount=amt)
            session.add(line)
            total += amt

        if total == 0:
            print("No lines added; deleting empty invoice.")
            session.delete(inv)
            return

        inv.total_amount = total
        print(f"Invoice {inv.id} created for {member.name} with total {total}.")


def admin_record_payment():
    print("\n=== Record Payment ===")
    invoice_id = parse_int("Invoice ID: ")
    with get_session() as session:
        inv = session.get(Invoice, invoice_id)
        if not inv:
            print("Invoice not found.")
            return

        print(f"Invoice {inv.id} for member {inv.member_id}, total {inv.total_amount}, status {inv.status}")
        amt = parse_decimal("Payment amount: ")
        method = input("Payment method (CASH/CARD/etc.): ").strip() or "CASH"

        pay = Payment(
            invoice_id=invoice_id,
            amount=amt,
            method=method,
        )
        session.add(pay)
        print("Payment recorded; trigger will update invoice status in DB.")


# Menus

def member_menu():
    while True:
        print("""\n=== Member Menu (Logged In) ===
1. View profile
2. Update profile
3. Add fitness goal
4. Add health metric
5. View dashboard
6. Register for group class
7. Schedule PT session
8. Logout
0. Back to main menu
""")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            member_view_profile()
        elif choice == "2":
            member_update_profile()
        elif choice == "3":
            member_add_goal()
        elif choice == "4":
            member_add_metric()
        elif choice == "5":
            member_view_dashboard()
        elif choice == "6":
            member_register_class()
        elif choice == "7":
            member_schedule_pt()
        elif choice == "8":
            member_logout()
            break
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def trainer_menu():
    while True:
        print("""\n=== Trainer Menu ===
1. Set availability
2. View schedule
3. Lookup member by name
0. Back to main menu
""")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            trainer_set_availability()
        elif choice == "2":
            trainer_view_schedule()
        elif choice == "3":
            trainer_lookup_member()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def admin_menu():
    while True:
        print("""\n=== Admin Menu ===
1. Create fitness class
2. Log or resolve equipment issue
3. Create invoice
4. Record payment
0. Back to main menu
""")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            admin_create_class()
        elif choice == "2":
            admin_log_equipment_issue()
        elif choice == "3":
            admin_create_invoice()
        elif choice == "4":
            admin_record_payment()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


# Main (Main Menu)

def main():
    global current_member_id
    print("Initializing database (tables, view, trigger, index)...")
    init_db()
    seed_data()

    while True:
        print("""\n=== Health & Fitness Club Management System ===
1. Register new member
2. Member login
3. Member menu (logged-in member only)
4. Trainer menu
5. Admin menu
0. Exit
""")
        if current_member_id is not None:
            print(f"Currently logged in as member ID {current_member_id}")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            member_register()
        elif choice == "2":
            member_login()
        elif choice == "3":
            if current_member_id is None:
                print("Please log in as a member first.")
            else:
                member_menu()
        elif choice == "4":
            trainer_menu()
        elif choice == "5":
            admin_menu()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()

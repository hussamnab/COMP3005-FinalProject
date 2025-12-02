# Health & Fitness Club Management System  
CLI Application — SQLAlchemy ORM — PostgreSQL

Hussam Al-Nabtiti
101267733

=====================================================================

This project is a fully functional Health & Fitness Club Management System implemented using:

- Python 3
- SQLAlchemy ORM
- PostgreSQL
- Command-Line Interface (CLI)

It includes:
- 3 user roles (Member, Trainer, Admin)
- Full CRUD operations
- SQL View
- SQL Trigger + Trigger Function
- Database Index
- Member login/logout
- Equipment issue logging + resolution
- Validation & scheduling logic

=====================================================================

# FEATURES

## MEMBER FEATURES (LOGIN REQUIRED)
- View profile  
- Update profile  
- Add fitness goals  
- Add health metrics  
- View dashboard (via SQL VIEW)  
- Register for group fitness classes  
- Schedule personal training sessions  
- Logout  

## TRAINER FEATURES
- Set availability  
- View upcoming schedule  
- Look up member goals & metrics  

## ADMIN FEATURES
- Create fitness classes  
- Log OR resolve equipment issues  
  - If description entered, new issue  
  - If left blank, resolve all open issues  
- Create invoices  
- Record payments (trigger updates status)  

=====================================================================

# DATABASE / ORM FEATURES

## ORM ENTITIES
Members, Trainers, AdminStaff, FitnessClass, FitnessGoal, HealthMetric, ClassRegistration, PTSession,
TrainerAvailability, Room, Equipment, EquipmentIssue, Invoice, InvoiceLine, Payment

## SQL VIEW (member_dashboard_view)
Aggregates:
- Latest health metric
- Total classes attended
- Member details

Used in:
member_view_dashboard()

## SQL TRIGGER + FUNCTION
Automatically updates invoice status after payment:
- PAID
- PARTIAL
- UNPAID

## DATABASE INDEX
CREATE INDEX idx_fitnessclass_start_time ON fitness_classes(start_time);

=====================================================================

# PROJECT STRUCTURE

COMP3005-FinalProject/
app.py
database.py
models.py
requirements.txt
Docs/
  ERD.png
  Report.pdf <-- Includes Normalization and Mapping
README.md

=====================================================================

# INSTALLATION

## 1. Install Python Packages
Inside the project folder:

pip install -r requirements.txt

## 2. Create PostgreSQL Database

CREATE DATABASE health_club_db;

## 3. Configure Database URL
In database.py:

Default:

"postgresql+psycopg2://postgres@localhost/health_club_db"

If you have a password:

"postgresql+psycopg2://postgres:YOURPASSWORD@localhost/health_club_db"

=====================================================================

# RUNNING THE APPLICATION

python app.py

On first run:
- Tables are created  
- View, trigger, and index are created  
- Seeded trainers, rooms, and equipment may appear  

=====================================================================

# HOW TO USE THE APPLICATION

## MAIN MENU

1. Register new member  
2. Member login  
3. Member menu (requires login)  
4. Trainer menu  
5. Admin menu  
0. Exit  

=====================================================================

# MEMBER WORKFLOW

### STEP 1 — REGISTER MEMBER
Select:
1. Register new member  
Receive a member ID (e.g., 3)

### STEP 2 — LOGIN
Choose:
2. Member login  
Enter: Member ID

### STEP 3 — MEMBER MENU
Choose:
3. Member menu

There you can:
- Add goals  
- Add metrics  
- View dashboard  
- Register for classes  
- Schedule PT sessions  
- Logout  

=====================================================================

# TRAINER MENU
Choose:
4. Trainer menu

Actions:
- Set availability  
- View schedule  
- Lookup member details  

=====================================================================

# ADMIN MENU
Choose:
5. Admin menu

Actions:
- Create class  
- Log or resolve equipment issue  
- Create invoice  
- Record payment  

### RESOLVING EQUIPMENT ISSUES
When prompted for description:
- Enter text --> log new issue  
- Leave blank --> resolve all open issues  

=====================================================================

Video Link: https://youtu.be/ytZnbN5I_A0



# PostgreSQL DDL Audit & Monitoring Dashboard

A Streamlit-based dashboard for tracking PostgreSQL database object changes and DDL activity.

## Features

- Track creation and modification of:
  - Tables
  - Views
  - Functions
  - Procedures
  - User Defined Types (UDTs)
- Maintain latest modification details for database objects
- Keep complete DDL audit history
- Track:
  - Object Name
  - Schema Name
  - DDL Command
  - Username
  - Client IP
  - Modified Timestamp
- Filter by:
  - Date Range
  - Object Type
  - Schema
- Search functionality
- Dashboard summary metrics
- Pagination support

---

## Project Structure

```text
Python-Tools/
│
├── main.py
├── Setup.bat
├── PostgreSQL DB objects Last Modified Track.sql
├── .streamlit/
└── README.md
```

---

## Database Setup

Execute the script:

```sql
PostgreSQL DB objects Last Modified Track.sql
```

This script creates:

### Audit History Table

```sql
ddl_audit_log
```

Stores complete DDL change history.

### Object Tracking Table

```sql
ddl_objects_last_modified
```

Stores latest modified date and details for each object.

### Event Trigger

```sql
ddl_audit_trigger
```

Automatically captures DDL operations such as:

- CREATE
- ALTER
- DROP

for supported database objects.

---

## Python Dependencies

Install required packages:

```bash
pip install streamlit pandas psycopg2-binary
```

---

## Database Configuration

Update PostgreSQL connection details in:

```python
def get_connection():
```

Example:

```python
host="SERVER_NAME"
port=5432
database="DATABASE_NAME"
user="USERNAME"
password="PASSWORD"
```

---

## Run Application

Navigate to the project folder and execute:

```bash
streamlit run main.py
```

The dashboard will open automatically in your browser.

---

## Login Credentials

Current application login:

```text
Username : ram01
Password : P@ssw0rd
```

Update them in `main.py` as needed.

---

## Dashboard Sections

### Objects Last Modified

Displays:

- Object Type
- Schema Name
- Object Name
- Last Modified Date
- Last Command
- User Name

### Audit History

Displays complete DDL activity history including:

- Event Time
- Command Type
- Object Information
- User Name
- Client IP

---

## Supported PostgreSQL Objects

- Tables
- Views
- Functions
- Procedures
- User Defined Types

---

## Technology Stack

- Python
- Streamlit
- PostgreSQL
- Pandas
- Psycopg2

---

## Author

Pagadala Ramakrishna
# Employee Management System (Flask + MySQL)

A simple, beginner-friendly **Employee Management System** built with
**Flask**, **PyMySQL**, and **Bootstrap 5**. This project is designed to
demonstrate how a **Public EC2 instance** (running Flask) can communicate
with a **Private EC2 instance** (running MySQL) inside an AWS VPC.

No Docker, no Jenkins, no Kubernetes, no SQLAlchemy, no authentication,
no JavaScript frameworks — just plain Flask, PyMySQL, HTML, CSS, and
Bootstrap.

---

## 1. Project Overview

This application allows you to:

- View all employees in a table (Home Page)
- Add a new employee
- Edit an existing employee's details
- Delete an employee

The architecture demonstrates a real-world AWS networking pattern:

```
                 ┌───────────────────────────┐
                 │        AWS VPC            │
                 │                           │
   Internet ───► │  Public Subnet            │
                 │  ┌─────────────────────┐  │
                 │  │  Public EC2         │  │
                 │  │  (Flask App)        │  │
                 │  │  Private IP:        │  │
                 │  │  10.0.1.254         │  │
                 │  └─────────┬───────────┘  │
                 │            │ MySQL (3306) │
                 │            ▼              │
                 │  Private Subnet           │
                 │  ┌─────────────────────┐  │
                 │  │  Private EC2        │  │
                 │  │  (MySQL Database)   │  │
                 │  │  Private IP:        │  │
                 │  │  10.0.2.149         │  │
                 │  └─────────────────────┘  │
                 └───────────────────────────┘
```

The Flask app (Public EC2) connects to MySQL (Private EC2) using the
**private IP address** of the database server — never `localhost` and
never the public internet.

---

## 2. Folder Structure

```
Employee-Management-System/
│── app.py                # Flask routes (CRUD operations)
│── database.py           # MySQL connection + all DB queries
│── requirements.txt       # Python dependencies
│── init.sql               # Database + table creation script
│── README.md              # This file
│
├── templates/
│     ├── index.html       # Home page (employee list)
│     ├── add.html         # Add employee form
│     └── edit.html        # Edit employee form
│
├── static/
│     └── style.css        # Custom CSS on top of Bootstrap 5
```

---

## 3. Installation

Clone or copy this project folder onto **both** EC2 instances as follows:

- **Public EC2** → needs the entire project folder (Flask app).
- **Private EC2** → only needs `init.sql` to set up MySQL.

---

## 4. Create Virtual Environment

On the **Public EC2 instance**, navigate into the project folder and
create a Python virtual environment:

```bash
cd Employee-Management-System
python3 -m venv venv
source venv/bin/activate
```

---

## 5. Install Requirements

With the virtual environment activated, install the required Python
packages:

```bash
pip install -r requirements.txt
```

---

## 6. Configure Database

Open `database.py` and confirm/update the connection variables to match
your environment:

```python
DB_HOST = "10.0.2.149"        # Private IP of the MySQL EC2 instance
DB_PORT = 3306
DB_USER = "flaskuser"
DB_PASSWORD = "Password@123"
DB_NAME = "employee_management"
```

> ⚠️ These values must point to the **private IP** of your MySQL
> (Private EC2) instance, not `localhost` and not the public IP.

---

## 7. Run MySQL

On the **Private EC2 instance**, install and start MySQL Server (if not
already installed):

```bash
sudo apt update
sudo apt install mysql-server -y
sudo systemctl start mysql
sudo systemctl enable mysql
```

Make sure MySQL is configured to listen on the private network
interface (not just `127.0.0.1`). Edit the MySQL config file
(typically `/etc/mysql/mysql.conf.d/mysqld.cnf`) and set:

```
bind-address = 0.0.0.0
```

Then restart MySQL:

```bash
sudo systemctl restart mysql
```

---

## 8. Execute init.sql

Log in to MySQL as root and run the provided script to create the
database, table, sample data, and the `flaskuser` account:

```bash
mysql -u root -p < init.sql
```

This script will:

1. Create the `employee_management` database.
2. Create the `employees` table.
3. Create a MySQL user `flaskuser` with password `Password@123`,
   granted access from any host (`%`) so the Public EC2 instance can
   connect over the private network.
4. Insert a few sample employee records.

---

## 9. Run Flask

Back on the **Public EC2 instance**, with the virtual environment
still activated, start the Flask application:

```bash
python app.py
```

You should see output similar to:

```
 * Running on all addresses (0.0.0.0)
 * Running on http://0.0.0.0:5000
```

---

## 10. Open Browser

Open a web browser and go to:

```
http://<PUBLIC_EC2_PUBLIC_IP>:5000
```

Replace `<PUBLIC_EC2_PUBLIC_IP>` with the actual public IP address of
your Public EC2 instance.

---

## AWS Deployment Instructions

### Public EC2 (Flask Application Server)

- **Private IP:** `10.0.1.254`
- Subnet: Public Subnet (has a route to an Internet Gateway)
- Security Group Inbound Rules:
  - Port `22` (SSH) — from your IP, for management
  - Port `5000` (Flask) — from `0.0.0.0/0` or your IP, for browser access
- Security Group Outbound Rules:
  - Port `3306` (MySQL) — to the Private Subnet CIDR, so Flask can reach MySQL

### Private EC2 (MySQL Database Server)

- **Private IP:** `10.0.2.149`
- Subnet: Private Subnet (no direct route to the Internet Gateway)
- Security Group Inbound Rules:
  - Port `3306` (MySQL) — from the Public Subnet CIDR (or specifically
    from `10.0.1.254/32`), so only the Flask server can connect
  - Port `22` (SSH) — only from a bastion host or the Public EC2, for management

### Application URL

Once both servers are running and configured:

```
http://<PUBLIC_EC2_PUBLIC_IP>:5000
```

### Key Networking Concept

- The Flask app on the **Public EC2** instance connects to MySQL using
  the **private IP** `10.0.2.149` of the Private EC2 instance.
- This connection travels entirely within the VPC's private network —
  it never goes over the public internet.
- The MySQL server itself has **no public IP** and is not reachable
  directly from the internet, which is a security best practice for
  database servers.

---

## Notes

- This project intentionally has **no authentication/login system** to
  keep it simple and focused on demonstrating the Flask ↔ MySQL /
  Public ↔ Private subnet communication pattern.
- For a real production deployment, consider:
  - Using environment variables or AWS Secrets Manager instead of
    hard-coded credentials in `database.py`.
  - Running Flask behind a production WSGI server (e.g., Gunicorn) and
    a reverse proxy (e.g., Nginx).
  - Restricting the MySQL security group to only the exact private IP
    of the Public EC2 instance.

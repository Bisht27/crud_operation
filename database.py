"""
database.py
------------------------------------------------------------
This module manages the MySQL database connection for the
Employee Management System.

It is the ONLY file in the project that should ever create a
raw database connection. All Flask routes must import the
helper functions from this file instead of talking to PyMySQL
directly. This keeps the code modular and easy to maintain.

Architecture note:
    - Flask runs on a PUBLIC EC2 instance.
    - MySQL runs on a PRIVATE EC2 instance.
    - Flask connects to MySQL using the PRIVATE IP address of
      the database server (never "localhost"), because the
      two servers are on different machines inside the same
      AWS VPC.
------------------------------------------------------------
"""

import pymysql
import pymysql.cursors

# ------------------------------------------------------------
# Database configuration
# ------------------------------------------------------------
# These variables are intentionally kept simple (plain
# constants) so beginners can easily find and change them.
# In a production system, these would normally come from
# environment variables or a config file instead of being
# hard-coded here.
# ------------------------------------------------------------
DB_HOST = "10.0.2.149"        # Private IP of the MySQL EC2 instance
DB_PORT = 3306                # Default MySQL port
DB_USER = "flaskuser"         # MySQL username created in init.sql
DB_PASSWORD = "Password@123"  # MySQL password created in init.sql
DB_NAME = "employee_management"  # Database name


def get_db_connection():
    """
    Create and return a new PyMySQL database connection.

    Using DictCursor means every row returned from a query will
    be a Python dictionary (e.g. row["name"]) instead of a plain
    tuple, which is much easier for beginners to read in
    templates and route code.

    Returns:
        pymysql.connections.Connection: An open database connection.

    Raises:
        pymysql.MySQLError: If the connection cannot be established.
    """
    connection = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,  # Automatically commit INSERT/UPDATE/DELETE
    )
    return connection


def get_all_employees():
    """
    Fetch all employee records from the database.

    Returns:
        list[dict]: A list of employee rows as dictionaries.
    """
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = "SELECT id, name, email, department, salary FROM employees ORDER BY id ASC"
            cursor.execute(sql)
            employees = cursor.fetchall()
        return employees
    except pymysql.MySQLError as error:
        print(f"[Database Error] Failed to fetch employees: {error}")
        return []
    finally:
        # Always close the connection, even if an error occurred
        if connection:
            connection.close()


def get_employee_by_id(employee_id):
    """
    Fetch a single employee record by its ID.

    Args:
        employee_id (int): The ID of the employee to fetch.

    Returns:
        dict or None: The employee row as a dictionary, or None
        if not found or an error occurred.
    """
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = "SELECT id, name, email, department, salary FROM employees WHERE id = %s"
            # Parameterized query prevents SQL injection
            cursor.execute(sql, (employee_id,))
            employee = cursor.fetchone()
        return employee
    except pymysql.MySQLError as error:
        print(f"[Database Error] Failed to fetch employee {employee_id}: {error}")
        return None
    finally:
        if connection:
            connection.close()


def add_employee(name, email, department, salary):
    """
    Insert a new employee record into the database.

    Args:
        name (str): Employee name.
        email (str): Employee email.
        department (str): Employee department.
        salary (float): Employee salary.

    Returns:
        bool: True if the insert succeeded, False otherwise.
    """
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO employees (name, email, department, salary)
                VALUES (%s, %s, %s, %s)
            """
            # Parameterized query prevents SQL injection
            cursor.execute(sql, (name, email, department, salary))
        return True
    except pymysql.MySQLError as error:
        print(f"[Database Error] Failed to add employee: {error}")
        return False
    finally:
        if connection:
            connection.close()


def update_employee(employee_id, name, email, department, salary):
    """
    Update an existing employee record.

    Args:
        employee_id (int): The ID of the employee to update.
        name (str): Updated name.
        email (str): Updated email.
        department (str): Updated department.
        salary (float): Updated salary.

    Returns:
        bool: True if the update succeeded, False otherwise.
    """
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = """
                UPDATE employees
                SET name = %s, email = %s, department = %s, salary = %s
                WHERE id = %s
            """
            # Parameterized query prevents SQL injection
            cursor.execute(sql, (name, email, department, salary, employee_id))
        return True
    except pymysql.MySQLError as error:
        print(f"[Database Error] Failed to update employee {employee_id}: {error}")
        return False
    finally:
        if connection:
            connection.close()


def delete_employee(employee_id):
    """
    Delete an employee record by its ID.

    Args:
        employee_id (int): The ID of the employee to delete.

    Returns:
        bool: True if the delete succeeded, False otherwise.
    """
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = "DELETE FROM employees WHERE id = %s"
            # Parameterized query prevents SQL injection
            cursor.execute(sql, (employee_id,))
        return True
    except pymysql.MySQLError as error:
        print(f"[Database Error] Failed to delete employee {employee_id}: {error}")
        return False
    finally:
        if connection:
            connection.close()

import pymysql
from tkinter import messagebox
import database

conn = None
mycursor = None
# Define a function to connect to the database
def connect_database():
    # Declare global variables
    global mycursor,conn
    try:
        # Connect to the database
        conn = pymysql.connect(host='localhost', user='root', password='WJ9388@Krhps')
        # Create a cursor object
        mycursor = conn.cursor()
        
    except:
        # Show an error message if the connection fails
        messagebox.showerror('Error', 'Something went wrong, please open MySQL server before running again')
        return

    # Create a database if it doesn't exist
    mycursor.execute('CREATE DATABASE IF NOT EXISTS employee_data')
    # Use the database
    mycursor.execute('USE employee_data')
    # Create a table if it doesn't exist
    mycursor.execute('CREATE TABLE IF NOT EXISTS data (id VARCHAR(20),name VARCHAR(50),phone VARCHAR(15),role VARCHAR(50),gender VARCHAR(20),salary DECIMAL(10,2))')
    

    # Commit the changes
    conn.commit()

def insert(id, name, phone, role, gender, salary):
    global mycursor,conn
   # mycursor.execute('USE employee_data')
    # Execute an INSERT statement to insert the values into the data table
    mycursor.execute('INSERT INTO data VALUES (%s, %s, %s, %s, %s, %s)',(id, name, phone, role, gender, salary))
    # Commit the changes to the database
    conn.commit()
# Define a function to check if an id exists in the database
def id_exists(id):
    # Execute a SQL query to count the number of rows in the 'data' table where the id matches the given id
    # Fetch the result of the query
    mycursor.execute('SELECT COUNT(*) FROM data WHERE id = %s',id) 
    result=mycursor.fetchone()
    # Return True if the result is greater than 0, otherwise return False
    return result[0]>0

#Define a function called fetch_employees
def fetch_employees():
    #Execute a SQL query to select all data from the data table
    mycursor.execute('SELECT * FROM data')
    #Fetch all the data from the query result
    result=mycursor.fetchall()
    #Return the result
    return result

def update(id, new_name, new_phone, new_role, new_gender, new_salary):
    # Check if the phone number is 10 digits
    if len(new_phone) != 10 or not new_phone.isdigit():
        messagebox.showerror('Error', 'Phone number must be exactly 10 digits')
        return

    # Salary validation (same as before)
    if new_salary < 20000 or new_salary > 2500000:
        messagebox.showerror('Error', 'Salary must be between ₹20,000 and ₹25,00,000')
        return
    
    try:
        mycursor.execute('UPDATE data SET name=%s, phone=%s, role=%s, gender=%s, salary=%s WHERE id=%s',
                         (new_name, new_phone, new_role, new_gender, new_salary, id))
        conn.commit()
    except pymysql.MySQLError as e:
        messagebox.showerror('Error', f'Failed to update data: {e}')
    print(f"Updating employee {id}: Name={new_name}, Phone={new_phone}, Role={new_role}, Gender={new_gender}, Salary={new_salary}")



#Define a function called delete that takes in an id as a parameter
def delete(id):
    #Execute a SQL query to delete a row from the data table where the id matches the parameter
    mycursor.execute('DELETE FROM data WHERE id=%s',id)
    #Commit the changes to the database
    conn.commit()

#Define a function called search that takes two parameters, option and value
def search(option,value):
    #Execute a SQL query to select all data from the data table where the option is equal to the value
    mycursor.execute(f'SELECT * FROM data WHERE {option}=%s',value)
    #Fetch all the results from the query
    result=mycursor.fetchall()
    #Return the results
    return result



#Define a function called deleteall_records
def deleteall_records():
    #Execute a SQL command to delete all records from the data table
    mycursor.execute('TRUNCATE TABLE data')
    #Commit the changes to the database
    conn.commit()
    

connect_database()


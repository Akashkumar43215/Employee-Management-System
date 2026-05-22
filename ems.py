from customtkinter import *
from PIL import Image
from tkinter import ttk,messagebox
import database
import re
import pandas as pd
from tkinter import filedialog
import matplotlib.pyplot as plt


#functions
def show_salary_piechart():
    employees = database.fetch_employees()

    # Salary ranges
    low_salary_range = 25000
    medium_salary_range = 500000
    high_salary_range = 1500000

    # Initializing counters for each category
    low_salary_count = 0
    medium_salary_count = 0
    high_salary_count = 0

    for emp in employees:
        try:
            salary = float(emp[5])  # Assuming the salary is at index 5
            if salary <= low_salary_range:
                low_salary_count += 1
            elif salary <= medium_salary_range:
                medium_salary_count += 1
            else:
                high_salary_count += 1
        except ValueError:
            continue  # In case of invalid salary format

    # Prepare data for pie chart
    salary_ranges = ['Low Salary (₹25k - ₹5L)', 'Medium Salary (₹5L - ₹15L)', 'High Salary (₹15L+)']
    counts = [low_salary_count, medium_salary_count, high_salary_count]

    if sum(counts) == 0:
        messagebox.showinfo("Info", "No data available to display.")
        return

    # Plot the pie chart
    plt.figure(figsize=(8, 8))
    plt.pie(counts, labels=salary_ranges, autopct='%1.1f%%', startangle=90, colors=['#FFD700', '#8A2BE2', '#00BFFF'])
    plt.title("Salary Distribution")
    plt.axis('equal')  # Equal aspect ratio ensures that pie chart is drawn as a circle.
    plt.show()



def import_from_excel():
    # Open a file dialog to select an Excel file
    file_path = filedialog.askopenfilename(
        title="Select Excel File",
        filetypes=[("Excel Files", "*.xlsx *.xls")]
    )

    # If no file is selected, return
    if not file_path:
        return

    try:
        # Read the Excel file into a DataFrame
        df = pd.read_excel(file_path)

        # Define the required columns
        required_columns = ['Id', 'Name', 'Phone', 'Role', 'Gender', 'Salary']
        # Check if all required columns are present in the DataFrame
        if not all(col in df.columns for col in required_columns):
            # If not, show an error message and return
            messagebox.showerror("Error", "Excel file must contain Id, Name, Phone, Role, Gender, and Salary columns.")
            return

        inserted = 0
        for _, row in df.iterrows():
            emp_id = str(row['Id']).strip()
            name = str(row['Name']).strip()
            phone = str(row['Phone']).strip().replace('+91', '')
            role = str(row['Role']).strip()
            gender = str(row['Gender']).strip()
            salary = str(row['Salary']).strip()

            # Validation
            if (not emp_id.startswith('EMP') or
                not re.fullmatch(r'[A-Za-z ]+', name) or
                not re.fullmatch(r'[6-9][0-9]{9}', phone) or
                not is_valid_salary(salary)):
                continue

            if not database.id_exists(emp_id):
                database.insert(emp_id, name, phone, role, gender, salary)
                inserted += 1

        treeview_data()
        messagebox.showinfo("Import Successful", f"{inserted} employee(s) imported from Excel.")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to import data.\n{str(e)}")


# Define a function to check if a given value is a valid salary
def is_valid_salary(value, min_salary=25000,max_salary=2500000):
    # Try to convert the value to a float
    try:
        salary = float(value)
        # Check if the salary is within the given range
        if salary <= min_salary or salary > max_salary:
            # If not, return False
            return False
        return True
    except ValueError:
        return False


# This function is called when the phoneEntry widget gains focus
def on_phone_focus_in(event):
    # If the phoneEntry widget does not start with '+91', insert '+91' at the beginning of the entry
    if not phoneEntry.get().startswith('+91'):
        phoneEntry.insert(0, '+91')
    # Set the insertion cursor to the 3rd character of the entry.
    phoneEntry.icursor(3)

def on_phone_key(event):
    pos = phoneEntry.index(INSERT)
    # Prevent typing/deleting in the +91 prefix
    if pos < 3:
        return "break"
    # Block non-digit characters
    if not event.char.isdigit() and event.keysym not in ['BackSpace', 'Delete', 'Left', 'Right']:
        return "break"
    

# Define a function called delete_all
def delete_all():
    # Ask the user if they really want to delete all records
    result=messagebox.askyesno('Confirm','Do you really want to delete all records?')
    # If the user confirms, delete all records from the database
    if result:
        database.deleteall_records()
    # If the user does not confirm, do nothing
    else:
        pass

#Define a function called show_all
def show_all():
    #Call the function treeview_data
    treeview_data()
    #Delete all the text in the searchEntry widget
    searchEntry.delete(0,END)
    #Set the text in the searchBox widget to 'Search By'
    searchBox.set('Search By')
    

#Define a function to search for an employee
def search_employee():
    #Check if the search entry is empty
    if searchEntry.get()=='':
        #Show an error message if the search entry is empty
        messagebox.showerror('Error','Please enter an id to search')
    #Check if the search box is empty
    elif searchBox.get()=='Search By':
        #Show an error message if the search box is empty
        messagebox.showerror('Error','Please select a search option')
    #If both the search entry and search box are not empty
    else:
        #Search for the employee in the database
        searched_data=database.search(searchBox.get(),searchEntry.get())
        #Delete all the rows in the treeview
        tree.delete(*tree.get_children())
        #Insert the searched data into the treeview
        for employees in searched_data:
            tree.insert('',END,values=employees)

# Define a function to delete an employee
def delete_employee():
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showerror('Error', 'Select data to delete')
    else:
        confirm = messagebox.askyesno('Confirm Delete', 'Are you sure you want to delete this record?')
        if confirm:
            database.delete(idEntry.get())
            treeview_data()
            clear()
            messagebox.showinfo('Success', 'Data is deleted successfully')


# # Define a function to update employee data

def update_employee():
    # Get the selected item from the treeview
    selected_item = tree.selection()

    # If no item is selected, show an error message
    if not selected_item:
        messagebox.showerror('Error', 'Select data to update')
        return

    # Get selected item details
    item = tree.item(selected_item)
    old_emp_id = item['values'][0]  # Assuming the first column holds the emp_id

    # Validation for ID field
    emp_id = idEntry.get().strip()
    if not emp_id.startswith('EMP') or not emp_id[3:].isdigit():
        messagebox.showerror('Error', "Invalid ID format. Use 'EMP' followed by a number (e.g., 'EMP1').")
        return

    # Validation for Name field
    name = nameEntry.get().strip()
    if not re.fullmatch(r'[A-Za-z ]+', name):
        messagebox.showerror('Error', 'Name must contain only alphabetic characters (A-Z or a-z).')
        return

    # Validation for Phone field
    phone = phoneEntry.get().strip().replace('+91', '')  # Remove +91
    if not re.fullmatch(r"\+91[6-9]\d{9}", phone):                
        messagebox.showerror('Error', 'Phone number must be a valid 10-digit Indian number (e.g., +919876543210).')
        return

    # Validation for Salary field
    salary = salaryEntry.get().strip()
    if not is_valid_salary(salary):
        messagebox.showerror('Error', 'Salary must be between ₹25,000 and ₹25,00,000.')
        return

    # Get Role and Gender from dropdowns
    role = roleBox.get()
    gender = genderBox.get()

    # Ensure gender is selected
    if not gender or gender not in ["Male", "Female"]:
        messagebox.showerror('Error', 'Please select a valid gender.')
        return

    try:
        # Update employee data in the database
        # Pass the old emp_id to ensure we update the correct record
        database.update(old_emp_id, emp_id, name, phone, role, gender, salary)

        # Refresh the treeview to reflect updated data
        treeview_data()  # This function needs to refresh the data in your treeview

        # Clear the input fields
        clear()

        # Show a success message
        messagebox.showinfo('Success', 'Data is updated successfully')

    except Exception as e:
        # Show an error message if the update fails
        messagebox.showerror('Error', f"An error occurred while updating the data.\n{str(e)}")


def update_employee():
    # Get the selected item from the treeview
    selected_item = tree.selection()

    # If no item is selected, show an error message
    if not selected_item:
        messagebox.showerror('Error', 'Select data to update')
        return

    # Validation for ID field
    emp_id = idEntry.get().strip()
    if not emp_id.startswith('EMP'):
        messagebox.showerror('Error', "Invalid ID format. Use 'EMP' followed by a number (e.g., 'EMP1').")
        return

    # Validation for Name field
    name = nameEntry.get().strip()
    if not re.fullmatch(r'[A-Za-z ]+', name):
        messagebox.showerror('Error', 'Name must contain only alphabetic characters (A-Z or a-z).')
        return

    # Validation for Phone field
    phone = phoneEntry.get().strip().replace('+91', '')
    if not re.fullmatch(r'[6-9][0-9]{9}', phone):
        messagebox.showerror('Error', 'Phone number must be a valid 10-digit Indian number (e.g., +919876543210).')
        return

    # Validation for Salary field
    salary = salaryEntry.get().strip()
    if not is_valid_salary(salary):
        messagebox.showerror('Error', 'Salary must be between ₹25,000 and ₹25,00,000.')
        return

    # Get Role and Gender from dropdowns
    role = roleBox.get()
    gender = genderBox.get()

    try:
        # Update employee data in the database
        database.update(emp_id, name, phone, role, gender, salary)

        # Refresh the treeview to reflect updated data
        treeview_data()

        # Clear the input fields
        clear()

        # Show a success message
        messagebox.showinfo('Success', 'Data is updated successfully')

    except Exception as e:
        # Show an error message if the update fails
        messagebox.showerror('Error', f"An error occurred while updating the data.\n{str(e)}")


#Define a function called selection that takes an event as an argument
def selection(event):
    #Get the selected item from the tree
    selected_item=tree.selection()
    #If an item is selected
    if selected_item: 
        #Get the values of the selected item
        row=tree.item(selected_item)['values']
        #Clear the entry fields
        clear()
        #Insert the values of the selected item into the entry fields
        idEntry.insert(0,row[0])
        nameEntry.insert(0,row[1])
        # phoneEntry.insert(0,row[2])
        # phoneEntry.insert(0, f'+91{row[2]}' if not row[2].startswith('+91') else row[2])
        
        phone = str(row[2])
        phoneEntry.insert(0, phone if phone.startswith('+91') else f'+91{phone}')

        roleBox.set(row[3])
        genderBox.set(row[4])
        salaryEntry.insert(0,row[5])

def clear(value=False):
    # If the value is True, remove the selected item from the tree
    if value:
        tree.selection_remove(tree.focus())
    # Clear the idEntry field
    idEntry.delete(0,END)
    # Clear the nameEntry field
    nameEntry.delete(0,END)
    # Clear the phoneEntry field
    phoneEntry.delete(0,END)
    # Set the roleBox to 'Web Developer'
    roleBox.set('Web Developer')
    # Set the genderBox to 'Male'
    genderBox.set('Male')
    # Clear the salaryEntry field
    salaryEntry.delete(0,END)

#Define a function called treeview_data
def treeview_data():
    #Fetch the employees from the database
    employees=database.fetch_employees()
    #Delete all the children in the tree
    tree.delete(*tree.get_children())
    #Loop through the employees
    for emp in employees:
        formatted_emp = list(emp)
        formatted_emp[2] = '+91' + formatted_emp[2]  # Phone number
        try:
            formatted_emp[5] = f"{float(formatted_emp[5]):,.2f}"  # Format salary
        except:
            pass
        tree.insert('', END, values=formatted_emp)


def add_employee():
    # Get and clean inputs
    emp_id = idEntry.get().strip()
    name = nameEntry.get().strip()
    phone = phoneEntry.get().strip().replace('+91', '')
    role = roleBox.get()
    gender = genderBox.get()
    salary = salaryEntry.get().strip()

    # Check for empty fields
    if emp_id == '' or name == '' or phone == '' or salary == '':
        messagebox.showerror('Error','All fields are required')
        return

    # Check if ID already exists
    if database.id_exists(emp_id):
        messagebox.showerror('Error','Id already exists')
        return
    
    if not is_valid_salary(salaryEntry.get()):
        messagebox.showerror('Error', 'Salary must be between ₹20,000 and ₹25 lakhs')
        return


    elif not re.fullmatch(r'[A-Za-z ]+', nameEntry.get()):
        messagebox.showerror('Error', 'Name must contain only alphabetic characters (A-Z or a-z).')
        return

    # Validate phone number
    if not re.fullmatch(r'[6-9][0-9]{9}', phone):
        messagebox.showerror('Error', 'Phone number must be a valid 10-digit Indian number (e.g., +919876543210)')
        return

    # Validate ID format
    if not emp_id.startswith('EMP'):
        messagebox.showerror('Error',"Invalid Id format. Use 'EMP' followed by a number (e.g., 'EMP1').")
        return

    # If everything is valid, insert employee into DB
    database.insert(emp_id, name, phone, role, gender, salary)
    treeview_data()
    clear()
    messagebox.showinfo('Success','Data is added successfully')



#GUI Part
window=CTk()
window.geometry('1180x580+150+100')    #930x580
window.resizable(False,False)
window.title('Employee Management System')
window.configure(fg_color='#161C30')
logo=CTkImage(Image.open('logo.jpg'),size=(1180,158))     #930x158
logoLabel=CTkLabel(window,image=logo,text='')
logoLabel.grid(row=0,column=0,columnspan=2)

leftFrame=CTkFrame(window,fg_color='#161C30')
leftFrame.grid(row=1,column=0)

idLabel=CTkLabel(leftFrame,text='Id',font=('arial',18,'bold'),text_color='white')
idLabel.grid(row=0,column=0,padx=20,pady=15,sticky='w')

idEntry=CTkEntry(leftFrame,font=('arial',15,'bold'),width=180)
idEntry.grid(row=0,column=1)

nameLabel=CTkLabel(leftFrame,text='Name',font=('arial',18,'bold'),text_color='white')
nameLabel.grid(row=1,column=0,padx=20,pady=15,sticky='w')

nameEntry=CTkEntry(leftFrame,font=('arial',15,'bold'),width=180)
nameEntry.grid(row=1,column=1)

phoneLabel=CTkLabel(leftFrame,text='Phone',font=('arial',18,'bold'),text_color='white')
phoneLabel.grid(row=2,column=0,padx=20,pady=15,sticky='w')

phoneEntry=CTkEntry(leftFrame,font=('arial',15,'bold'),width=180)
phoneEntry.grid(row=2,column=1)
phoneEntry.bind("<FocusIn>", on_phone_focus_in)
phoneEntry.bind("<KeyPress>", on_phone_key)

roleLabel=CTkLabel(leftFrame,text='Role',font=('arial',18,'bold'),text_color='white')
roleLabel.grid(row=3,column=0,padx=20,pady=15,sticky='w')
role_options=['Web Developer','Backend Developer','Data Scientist','Machine Learning Engineer','DevOps Engineer','Full Stack Developer','Frontend Developer','Android Developer','IOS Developer','UI/UX Designer','Product Manager']
roleBox=CTkComboBox(leftFrame,values=role_options,width=180,font=('arial',15,'bold'),state='readonly')
roleBox.grid(row=3,column=1)
roleBox.set(role_options[0])

genderLabel=CTkLabel(leftFrame,text='Gender',font=('arial',18,'bold'),text_color='white')
genderLabel.grid(row=4,column=0,padx=20,pady=15,sticky='w')

gender_options=['Male','Female']
genderBox=CTkComboBox(leftFrame,values=gender_options,width=180,font=('arial',15,'bold'),state='readonly')
genderBox.grid(row=4,column=1)
genderBox.set(gender_options[0])

salaryLabel=CTkLabel(leftFrame,text='Salary',font=('arial',18,'bold'),text_color='white')
salaryLabel.grid(row=5,column=0,padx=20,pady=15,sticky='w')

salaryEntry=CTkEntry(leftFrame,font=('arial',15,'bold'),width=180)
salaryEntry.grid(row=5,column=1)

rightFrame=CTkFrame(window)
rightFrame.grid(row=1,column=1)

search_options=['Id','Name','Phone','Role','Gender','Salary']
searchBox=CTkComboBox(rightFrame,values=search_options,width=180,font=('arial',15),state='readonly')
searchBox.grid(row=0,column=0)
searchBox.set('Search By')

searchEntry=CTkEntry(rightFrame)
searchEntry.grid(row=0,column=1)

searchButton=CTkButton(rightFrame,text='Search',width=180,command=search_employee)
searchButton.grid(row=0,column=2)

showallButton=CTkButton(rightFrame,text='Show All',width=180,command=show_all)
showallButton.grid(row=0,column=3,pady=5)

tree=ttk.Treeview(rightFrame,height=13)
tree.grid(row=1,column=0,columnspan=4)


tree['columns']=['Id','Name','phone','Role','Gender','Salary']

tree.heading('Id',text='Id')
tree.heading('Name',text='Name')
tree.heading('phone',text='Phone')

tree.heading('Role',text='Role')
tree.heading('Gender',text='Gender')
tree.heading('Salary',text='Salary')

tree.config(show='headings')

tree.column('Id',width=170)
tree.column('Name',width=170)
tree.column('phone',width=170)
tree.column('Role',width=170)
tree.column('Gender',width=170)
tree.column('Salary',width=170)

style=ttk.Style()

style.configure('Treeview.Heading',font=('arial',18,'bold'))
style.configure('Treeview',font=('arial',15,'bold'),rowheight=30,background='#161C30',foreground='white')

scroolbar=ttk.Scrollbar(rightFrame,orient=VERTICAL,command=tree.yview)
scroolbar.grid(row=1,column=4,sticky='ns')

tree.configure(yscrollcommand=scroolbar.set)

buttonFrame=CTkFrame(window,fg_color='#161C30')
buttonFrame.grid(row=2,column=0,columnspan=2,pady=5)

newButton=CTkButton(buttonFrame,text='New Employee',font=('arial',15,'bold'),width=160,corner_radius=15,command=lambda: clear(True))
newButton.grid(row=0,column=0,pady=5)

addButton=CTkButton(buttonFrame,text='Add Employee',font=('arial',15,'bold'),width=160,corner_radius=15,command=add_employee)
addButton.grid(row=0,column=1,pady=5,padx=5)

updateButton=CTkButton(buttonFrame,text='Update Employee',font=('arial',15,'bold'),width=160,corner_radius=15,command=update_employee)
updateButton.grid(row=0,column=2,pady=5,padx=5)

deleteButton=CTkButton(buttonFrame,text='Delete Employee',font=('arial',15,'bold'),width=160,corner_radius=15,command=delete_employee)
deleteButton.grid(row=0,column=3,pady=5,padx=5)

deleteallButton=CTkButton(buttonFrame,text='Delete All ',font=('arial',15,'bold'),width=160,corner_radius=15,command=delete_all)
deleteallButton.grid(row=0,column=4,pady=5,padx=5)

importExcelButton = CTkButton(buttonFrame, text='Import from Excel', font=('arial', 15, 'bold'), width=160, corner_radius=15, command=import_from_excel)
importExcelButton.grid(row=0, column=5, pady=5, padx=5)

pieChartButton = CTkButton(buttonFrame, text='Show Pie Chart', font=('arial', 15, 'bold'), width=160, corner_radius=15, command=show_salary_piechart)
pieChartButton.grid(row=0, column=6, pady=5, padx=5)

treeview_data()
window.bind('<ButtonRelease>',selection)

window.mainloop()












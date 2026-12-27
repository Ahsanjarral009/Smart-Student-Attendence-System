import tkinter as tk
import sqlite3

# Connect to (or create) the database
connection = sqlite3.connect('attendence.db')
cursor = connection.cursor()

# Create 'students' table if it doesn't already exist
cursor.execute("DROP Table students")

cursor.execute(
    "CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, Time_stamp DATETIME, Status TEXT);"
)

# Insert sample student data
students_data = [
    ("John Doe", "Present"),
    ("Jane Smith", "Absent"),
    ("Alice Johnson", "Present"),
    ("Mark Spencer", "Present"),
    ("Lisa Brown", "Absent")
]

cursor.executemany("INSERT INTO students (name, status, Time_stamp) VALUES (?, ?, CURRENT_TIMESTAMP)", students_data)

# Commit changes and close the connection
connection.commit()
connection.close()

print("Table created and data inserted successfully!")


def check():
    root2 = tk.Tk()
    root2.geometry("800x600")
    root2.title("Smart Face Scanning System")
    root2.configure(bg="#2C3E50")

    label2 = tk.Label(
        root2,
        text="Available Students",
        foreground="Yellow",
        background="#2C3E50",
        font=("Arial", 22, 'bold')
    )
    label2.pack(pady=10)

    canvas = tk.Canvas(root2, bg="White", width=600, height=400, bd=2)
    canvas.pack(pady=25)

    # Define the column positions
    student_col_x = 75
    status_col_x = 250
    time_stamp_x = 400
    header_y = 30

    students = []
    status = []
    time_stamp = []

    # Database connection
    connection = sqlite3.connect('attendence.db', timeout=10)
    cursor = connection.cursor()

    # Fetch student names, statuses, and timestamps
    data = cursor.execute("SELECT name, status, Time_stamp FROM students")
    for row in data:
        students.append(row[0])  # Append student names to the list
        status.append(row[1])    # Append status values to the list
        time_stamp.append(row[2])  # Append timestamps to the list

    # Create headers for the columns
    canvas.create_text(student_col_x, header_y, text="Students", font=("Arial", 14, "bold"), anchor="w")
    canvas.create_text(status_col_x, header_y, text="Status", font=("Arial", 14, "bold"), anchor="w")
    canvas.create_text(time_stamp_x, header_y, text="Time_Stamp", font=("Arial", 14, "bold"), anchor="w")

    # Write data under the headers
    y_position = header_y + 30  # Initial Y position for the first row
    for i in range(len(students)):
        canvas.create_text(student_col_x, y_position, text=students[i], font=("Arial", 12), anchor="w")
        canvas.create_text(status_col_x, y_position, text=status[i], font=("Arial", 12), anchor="w")
        canvas.create_text(time_stamp_x, y_position, text=time_stamp[i], font=("Arial", 12), anchor="w")
        y_position += 30  # Increment Y position for the next row

    # Close button
    def close_window():
        root2.destroy()

    button = tk.Button(
        root2,
        text="Close",
        command=close_window,
        width=15,
        height=2,
        background='Yellow',
        foreground='Black',
        border=5,
        font=("Arial", 10, "bold")
    )
    button.pack(pady=20)

    connection.commit()
    connection.close()

    root2.mainloop()


check()

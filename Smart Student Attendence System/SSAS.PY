from deepface import DeepFace
import cv2 as cv
import numpy as np
import sqlite3
import tkinter as tk
from PIL import Image, ImageTk

# Path to image database
dir = r'C:\Users\I-T\Desktop\Smart Student Attendence System\Image_data'

# Paths to pretrained DNN model
model_path = r"C:\Users\I-T\Desktop\Smart Student Attendence System\res10_300x300_ssd_iter_140000_fp16.caffemodel"
config_path = r"C:\Users\I-T\Desktop\Smart Student Attendence System\dnn.xml"
net = cv.dnn.readNetFromCaffe(config_path, model_path)

# Initialize webcam
capture = cv.VideoCapture(0)

# GUI setup
root = tk.Tk()
root.geometry("800x600")
root.title("Smart Face Scanning System")
root.configure(bg="#2C3E50")

label1 = tk.Label(
    text="Smart Students Scanner", 
    foreground="Yellow", 
    background="#2C3E50", 
    font=("Arial", 22, 'bold')
)
label1.pack(pady=10)

# Create a canvas to display the webcam feed
canvas = tk.Canvas(root, bg="Yellow", width=600, height=400, bd=2)
canvas.pack(pady=25)

# Create buttons and a frame to center them
button_frame = tk.Frame(root, bg="#2C3E50")
button1 = tk.Button(
    button_frame, text="Exit", command=exit, width=15, height=2, 
    background='Yellow', foreground='Black', border=5, font=("Arial", 10, "bold")
)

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
    connection = sqlite3.connect('attendance.db', timeout=10)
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


button2 = tk.Button(
    button_frame, text="Check", width=15, height=2,command= check, 
    background='Yellow', foreground='Black', border=5, font=("Arial", 10, "bold")
)
button1.pack(side="left", padx=50)
button2.pack(side="left", padx=50)
button_frame.pack(pady=20)

# Check if the webcam is opened successfully
if not capture.isOpened():
    print("Error: Webcam not found")
    exit()

# Function to update frames on the canvas
def update_frame():
    isTrue, frame = capture.read()  # Capture frame from webcam
    if not isTrue:
        print("Error: Could not read the frame")
        return

    # Resize frame for consistent processing
    frame_resized = cv.resize(frame, (640, 480))
    h, w = frame_resized.shape[:2]

    # Preprocess the frame for DNN
    blob = cv.dnn.blobFromImage(frame_resized, scalefactor=0.2, size=(300, 300), mean=(104.0, 177.0, 123.0))
    net.setInput(blob)
    detections = net.forward()

    for i in range(detections.shape[2]):
        confidence = detections[0, 0, i, 2]
        if confidence > 0.7:  # Lower threshold for testing
            # Get bounding box coordinates
            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            x, y, x1, y1 = map(int, box)
            x, y, x1, y1 = max(0, x), max(0, y), min(w, x1), min(h, y1)

            # Draw rectangle around the face
            cv.rectangle(frame_resized, (x, y), (x1, y1), (0, 255, 0), 1)

            if frame_resized.size > 0:
                try:
                    # Save the frame as a temporary image
                   # temp_path = "temp_frame.jpg"
                   
                   # cv.imwrite(temp_path, frame_resized)

                    # Perform face recognition using DeepFace
                    res = DeepFace.find(
                        img_path=frame_resized,
                        db_path=dir,
                        enforce_detection=False,
                        model_name="Facenet"
                    )

                    # Get the identity and display it               
                    name = res[0]['identity'][0].split('\\')[-2]

                    # Database connection
                    connection = sqlite3.connect('attendance.db', timeout=10)
                    cursor = connection.cursor()
                    status = 'Present'
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS students (
                            id INTEGER PRIMARY KEY AUTOINCREMENT, 
                            name TEXT NOT NULL UNIQUE, 
                            Time_stamp DATETIME, 
                            Status TEXT
                        );
                    """)
                    cursor.execute("SELECT name FROM students WHERE name = ?", (name,))
                    if cursor.fetchone() is None:
                        cursor.execute("""
                            INSERT INTO students (name, Time_stamp, Status) 
                            VALUES (?, CURRENT_TIMESTAMP, ?);
                        """, (name, status))
                        print(f"Recorded: {name}")
                    else:
                        print(f"Already Recorded: {name}")

                    connection.commit()
                    connection.close()

                    # Display the name on the frame
                    cv.putText(frame_resized, name, (x, y - 10), cv.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                except Exception as e:
                    print("DeepFace Error:", e)

    # Convert frame to RGB for Tkinter display
    frame_rgb = cv.cvtColor(frame_resized, cv.COLOR_BGR2RGB)
    img = Image.fromarray(frame_rgb)
    img_tk = ImageTk.PhotoImage(img)

    # Update the canvas with the new image
    canvas.create_image(0, 0, anchor="nw", image=img_tk)
    canvas.img = img_tk  # Keep a reference to avoid garbage collection

    # Call update_frame again after 10 ms
    root.after(10, update_frame)


# Call update_frame initially to start frame updates
update_frame()

# Start the GUI event loop
root.mainloop()

# Release resources when done
capture.release()
cv.destroyAllWindows()

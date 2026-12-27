# Smart Student Attendence System

A Python desktop application that recognizes students through a webcam and records their presence in a local SQLite database. A Tkinter interface displays the camera feed, recognized names, and saved attendance records.

## Technology

| Technology | Role in this project |
| --- | --- |
| Python | Application logic and integration |
| Tkinter | Desktop windows, camera canvas, and buttons |
| OpenCV (`cv2`) | Webcam capture, frame processing, face detection, and annotations |
| OpenCV DNN + Caffe model | Pretrained SSD face detector using the bundled model and configuration |
| DeepFace with FaceNet (`Facenet`) | Matches camera images against the student image directory |
| NumPy | Converts detector coordinates into pixel bounding boxes |
| Pillow (`PIL`) | Converts OpenCV frames into images that Tkinter can display |
| SQLite (`sqlite3`) | Stores student names, presence status, and timestamps locally |

This is a local desktop application. It does not contain a web frontend, backend API, or cloud service. Dependency versions and a tested Python version are not specified in the repository.

## Architecture

```mermaid
flowchart TD
    A[Webcam: device 0] --> B[OpenCV: capture and resize frame]
    B --> C[OpenCV DNN: detect faces]
    C --> D[DeepFace.find: FaceNet recognition]
    E[Image_data: student photo folders] --> D
    D --> F[Extract name from matching image path]
    F --> G[SQLite: insert previously unseen student]
    F --> H[Annotate frame with recognized name]
    H --> I[Pillow: convert frame for Tkinter]
    I --> J[Tkinter live camera canvas]
    G --> K[attendance.db]
    K --> L[Check button: attendance window]
```

The main script, `SSAS.PY`, combines the interface, image processing, recognition, and database access in one process. Tkinter schedules frame updates with `root.after(10, update_frame)`. Recognition runs synchronously inside that callback, so actual frame rate depends on processing time and the interface may pause during recognition.

### How it works

1. Load the bundled Caffe face detector, open webcam device `0`, and create the desktop window.
2. Read a frame and resize it to **640 × 480** pixels.
3. Create a **300 × 300** DNN input blob with scale `0.2` and mean `(104.0, 177.0, 123.0)`.
4. Process detections with confidence greater than **0.7**, clamp their bounding boxes, and draw green rectangles.
5. For each accepted detection, call `DeepFace.find` with `model_name="Facenet"`, `enforce_detection=False`, and the student image directory. The current implementation passes the **whole annotated frame**, rather than a cropped face, to recognition.
6. Use the first match from the first result table and take its parent folder name as the student's identity. Name extraction currently assumes Windows path separators.
7. Create the `students` table if necessary. Insert the recognized name, `Present`, and `CURRENT_TIMESTAMP` only if that name has not already been recorded.
8. Draw the recognized name, convert the frame from BGR to RGB, and display it through Pillow and Tkinter.
9. Select **Check** to view saved names, statuses, and timestamps. Select **Close** in that window to dismiss it, or **Exit** in the main window to exit the application.

Recognition errors are printed to the console. An empty match result is handled by the same general exception handler; there is no dedicated unknown-student display.

## Repository layout

```text
.
├── README.md
└── Smart Student Attendence System/
    ├── SSAS.PY                         # Main webcam attendance application
    ├── frame_2.py                      # Standalone sample-data/table-view demo
    ├── attendance.db                  # Main application's SQLite database
    ├── dnn.xml                        # Caffe network configuration (text format)
    ├── res10_300x300_ssd_iter_140000_fp16.caffemodel
    ├── temp_frame.jpg                 # Existing image; saving it is commented out
    └── Image_data/
        ├── <Student Name>/            # Reference photos for one student
        │   └── *.jpg
        └── ds_model_facenet_detector_opencv_aligned_normalization_base_expand_0.pkl
                                       # DeepFace representation cache
```

Despite its `.xml` extension, `dnn.xml` contains a Caffe text network definition and is loaded with `cv.dnn.readNetFromCaffe`.

## Setup and running

### Prerequisites

- Python with Tkinter support, a desktop display, and a working webcam.
- A virtual environment is recommended. DeepFace also requires its machine learning dependencies; compatible versions depend on the Python and DeepFace releases installed.
- Internet access may be needed on the first recognition run for pretrained FaceNet weights that are not bundled with this repository.

The following PowerShell commands provide a starting setup. The repository has no dependency lockfile, so these are not a verified, version-pinned environment.

```powershell
git clone https://github.com/Ahsanjarral009/Smart-Student-Attendence-System.git
cd Smart-Student-Attendence-System
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install deepface opencv-python numpy Pillow
cd "Smart Student Attendence System"
```

`sqlite3` is part of Python's standard library. Tkinter normally comes with the Windows Python installer; it is not installed through the command above.

### Configure local paths

`SSAS.PY` currently refers to the original developer's `C:\Users\I-T\Desktop\...` directory. Before running it, replace the assignments for `dir`, `model_path`, and `config_path` with paths on your machine. For example, use paths relative to the script:

```python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
dir = str(BASE_DIR / "Image_data")
model_path = str(BASE_DIR / "res10_300x300_ssd_iter_140000_fp16.caffemodel")
config_path = str(BASE_DIR / "dnn.xml")
```

Keep these assignments before `cv.dnn.readNetFromCaffe(...)`. This is a suggested setup edit; the current source still contains the original absolute paths.

### Add student reference photos

Create one folder per student inside `Image_data` and place their reference photos inside it:

```text
Image_data/
├── Student One/
│   ├── photo1.jpg
│   └── photo2.jpg
└── Student Two/
    └── photo1.jpg
```

The folder name becomes the recorded student name. There is no enrollment screen; reference images are managed on disk. The repository includes an existing DeepFace cache, whose reuse or refresh depends on the installed DeepFace version.

### Start the application

From the inner `Smart Student Attendence System` directory:

```powershell
python SSAS.PY
```

The database path is relative to the **current working directory**, so launching from this folder uses the bundled `attendance.db`. Changing the working directory can create or open a different database. If the camera is unavailable, check camera permissions and whether another application is using it; change `cv.VideoCapture(0)` if your camera uses a different device index.

## Attendance storage

The main application creates this schema when it successfully recognizes a student:

```sql
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    Time_stamp DATETIME,
    Status TEXT
);
```

- `name`: student folder name from the matching reference image.
- `Time_stamp`: SQLite `CURRENT_TIMESTAMP` at first insertion, in UTC.
- `Status`: `Present` for records inserted by the main application.
- `id`: automatically generated record identifier.

**Attendance is currently one record per unique student across the lifetime of the database.** Subsequent recognitions do not update the timestamp or create a new daily entry. The application does not calculate absences, manage class sessions, or provide daily reports or exports.

The **Check** view reads all rows from `students`. In a fresh database, selecting it before a successful recognition may fail because that table has not yet been created.

## Standalone demo: `frame_2.py`

`frame_2.py` seeds five fictional students and opens a sample attendance window. It uses a different database filename, **`attendence.db`**, while the main app uses **`attendance.db`**.

**Do not use this script to initialize the main application's database.** It executes `DROP TABLE students` without `IF EXISTS`, deleting that table in its own database when present and failing when the table does not exist. It is a separate destructive demo, not a migration or production setup utility.

## Current limitations

- Local paths require configuration before first use.
- Recognition uses the full frame for every accepted detection and selects only the first returned match, so multi-person recognition needs further work.
- Camera processing and recognition share the UI thread and can make the interface slow.
- There is no liveness detection, authentication, role management, or dedicated protection for stored photos and attendance data.
- Student names are identifiers; there are no separate student IDs, courses, or session records.
- There are no automated tests, dependency pins, or deployment configuration in the repository.

Use reference photos with the students' permission and control access to the local images, face representation cache, and attendance database.

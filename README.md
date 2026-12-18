# Number Plate Detection Web Application

A Python-based web application that detects vehicle number plates and recognizes their alphanumeric characters from uploaded images.

## Project Overview

This project uses computer vision and Optical Character Recognition (OCR) to identify vehicle number plates. Users can upload vehicle images through a web interface, process them, view the detected plate and recognized text, and access previous detection records.

## Features

- Upload vehicle images (JPG, JPEG and PNG).
- Detect possible number plate regions using OpenCV.
- Recognize plate characters using EasyOCR.
- Display original and processed images.
- Store detection history using SQLite.
- View previous detection records with date and time.
- Validate uploaded image formats and file size.

## Technologies Used

- **Programming Language:** Python
- **Frontend:** HTML, CSS
- **Backend:** Flask
- **Image Processing:** OpenCV, NumPy
- **OCR:** EasyOCR
- **Database:** SQLite

## Project Structure

```text
NumberPlateDetection-WebApp/
│
├── app.py
├── detection.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   └── history.html
│
└── static/
    ├── style.css
    └── uploads/
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/DiyaBabar/NumberPlateDetection-WebApp.git
```

### 2. Open the project folder

```bash
cd NumberPlateDetection-WebApp
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

```text
http://127.0.0.1:5000
```

## How It Works

1. The user uploads a vehicle image.
2. Flask receives and validates the image.
3. OpenCV processes the image and identifies possible number plate regions.
4. EasyOCR attempts to recognize the characters.
5. The application displays the processed image and recognition result.
6. SQLite stores the detection result and timestamp.
7. Users can view previous records on the Detection History page.

## Database

The application uses SQLite to maintain detection history, including:

- Record ID
- Uploaded image filename
- Recognized number
- Detection status
- Date and time

The database table is created automatically when the application starts.

## Future Enhancements

- Improve recognition accuracy for different lighting conditions.
- Support additional image formats.
- Add vehicle number plate validation.
- Deploy the application online.

## Author

**Diya Babar**

GitHub: https://github.com/DiyaBabar


## Application Screenshots

### 1. Homepage
![Homepage](homepage.png)

### 2. Number Plate Detection Result
![Detection Result](detection-result.png)
![Detection Result](detection-result2.png)

### 3. Detection History
![Detection History](detection-history.png)

# Step 1: Activate environment
.\venv\Scripts\Activate.ps1

# Step 2: Run project
python app.py

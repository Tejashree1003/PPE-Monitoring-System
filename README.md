# PPE Monitoring System

A real-time Personal Protective Equipment (PPE) monitoring application that uses **YOLO for person detection** and **Google Gemini AI for PPE analysis**.

The system uses a live camera feed to detect a person and checks whether they are wearing the required safety equipment.

## Project Overview

The PPE Monitoring System is designed to assist in monitoring workplace safety. It detects a person through a camera and analyzes the person's image to identify the presence or absence of required PPE.

The system checks the following safety equipment:

- Safety Helmet
- Safety Gloves
- Safety Shoes
- Safety Vest

The results are displayed on a web interface along with the overall safety status.

## Features

- Live camera monitoring
- Human detection using YOLO
- PPE analysis using Google Gemini AI
- Detection status for each PPE item
- Overall safety status: SAFE or UNSAFE
- Start Camera and Stop Camera controls
- Web-based interface

## Technologies and Libraries Used

| Technology / Library | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend framework used to create application routes |
| Uvicorn | Runs the FastAPI application |
| Ultralytics YOLO | Detects people in camera frames |
| OpenCV | Camera access, frame processing, cropping, and video streaming |
| Google Gen AI SDK (`google-genai`) | Connects the application to Gemini AI |
| Pillow | Image handling and conversion |
| python-dotenv | Loads the Gemini API key from the environment file |
| python-multipart | Supports multipart form data |

## AI Models Used

### 1. YOLO11n

The project uses the **YOLO11n** model from Ultralytics.

- Model file: `yolo11n.pt`
- Purpose: Detects people in the live camera feed.
- The detected person is cropped from the camera frame and sent for PPE analysis.

### 2. Google Gemini 3.5 Flash-Lite

The project uses **Gemini 3.5 Flash-Lite** for PPE image analysis.

- API model name: `gemini-3.5-flash-lite`
- Model configured in: `gemini.py`
- Purpose: Analyzes the cropped image of the detected person and checks for safety helmet, gloves, safety shoes, and safety vest.

### Gemini API Free or Paid?

This project uses the **Google Gemini API through Google AI Studio**.

The `gemini-3.5-flash-lite` model may be available through the Gemini API Free Tier, depending on Google's current model availability and account eligibility. Free usage is subject to API usage limits.

The model may also be used through the Paid Tier, where API usage is charged according to Google's pricing.

Whether API usage is free or paid depends on the API project's billing configuration and applicable usage limits. The model is not automatically paid just because it is used through an API.

A Google Gemini app subscription and Gemini API billing are separate.

Check the current pricing and usage limits:

- Gemini API Pricing: https://ai.google.dev/gemini-api/docs/pricing
- Gemini API Rate Limits: https://ai.google.dev/gemini-api/docs/rate-limits
- Create a Gemini API Key: https://aistudio.google.com/app/apikey

## Project Folder Structure

```text
PPE-Monitoring-System/
│
├── static/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── .env.example
├── .gitignore
├── app.py
├── gemini.py
├── requirements.txt
├── yolo11n.pt
└── README.md
```

## What Each File Does

| File / Folder | Description |
|---|---|
| `app.py` | Main FastAPI application. Opens the camera, streams video, detects people using YOLO, crops the detected person, and sends the image for PPE analysis. |
| `gemini.py` | Loads the Gemini API key, initializes the Google Gen AI client, sends the image and PPE prompt to Gemini, and returns the analysis result. |
| `yolo11n.pt` | YOLO model weights used for person detection. |
| `requirements.txt` | Contains the Python packages required to run the project. |
| `static/index.html` | Defines the structure of the PPE monitoring webpage. |
| `static/style.css` | Provides the styling and layout of the webpage. |
| `static/script.js` | Handles camera controls, video display, status updates, and PPE results. |
| `.env.example` | Shows the environment variable format required for the Gemini API key. |
| `.gitignore` | Prevents local environment files and generated files from being uploaded to GitHub. |

## How the System Works

1. The user opens the application and clicks **Start Camera**.
2. The backend opens the camera and displays the live video feed.
3. YOLO detects a person in the camera frame.
4. The detected person is cropped from the image.
5. The cropped image is sent to Google Gemini AI.
6. Gemini analyzes the image for the required PPE items.
7. The webpage displays the PPE results and overall safety status.

## PPE Result Logic

The system checks four PPE items:

- Safety Helmet
- Safety Gloves
- Safety Shoes
- Safety Vest

Each item can have one of the following statuses:

- **Detected** – The PPE item is identified in the image.
- **Missing** – The PPE item is not identified.
- **Unknown** – The image does not provide enough information to determine the status.

The overall status is **SAFE** only when all four PPE items are marked as Detected.

If any required PPE item is Missing or Unknown, the overall status is **UNSAFE**.

## Requirements

To run this project, you need:

- Python installed
- A working laptop webcam or compatible camera
- Internet connection for Gemini API requests
- A Google Gemini API key

## Installation and Setup

### 1. Create a Virtual Environment

For Windows PowerShell, open the project folder in VS Code and run:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 2. Install Required Packages

```powershell
pip install -r requirements.txt
```

### 3. Set Up the Gemini API Key

Get your API key from Google AI Studio:

https://aistudio.google.com/app/apikey

Create a file named `.env` in the project folder and add:

```env
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your own Gemini API key.

**Important:** Never upload your real `.env` file or API key to a public repository.

## Run the Application

After activating the virtual environment, run:

```powershell
uvicorn app:app --reload
```

Open the application in your browser:

http://127.0.0.1:8000

Click **Start Camera** to begin monitoring.

Click **Stop Camera** to stop the camera.

## Notes

- Gemini analysis requires an internet connection.
- Analysis time depends on the Gemini API response speed and network connection.
- The analysis interval controls how often the application attempts to analyze an image; it does not guarantee that Gemini will finish within that interval.
- Camera access depends on camera permissions, camera connection, and whether another application is using the camera.
- This project is developed for educational and safety-monitoring purposes. PPE results should be verified by a responsible safety professional.

## API and Documentation

- Google AI Studio API Key: https://aistudio.google.com/app/apikey
- Gemini API Pricing: https://ai.google.dev/gemini-api/docs/pricing
- Gemini API Rate Limits: https://ai.google.dev/gemini-api/docs/rate-limits
- Google Gen AI Python SDK: https://googleapis.github.io/python-genai/

## Project Information

**PPE Monitoring System**

Real-Time Human Detection and PPE Safety Monitoring using YOLO and Google Gemini AI.

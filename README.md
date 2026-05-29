# 🌾 CropGuard AI — Precision Agriculture Assistant

> Democratizing AI-powered agriculture by making disease detection as simple as uploading a photo, and disease prevention as clear as reading a weather forecast.

![CropGuard AI Banner](https://via.placeholder.com/1200x400.png?text=CropGuard+AI+Dashboard)

CropGuard AI is an end-to-end precision agriculture and decision-support pipeline. It uniquely combines visual AI analysis of aerial/drone field imagery with real-time environmental intelligence to help farmers proactively detect crop disease, understand its spatial spread, anticipate future risk, and take preventive action.

---

## 📖 Table of Contents
1. [The Problem](#-the-problem)
2. [Key Features](#-key-features)
3. [System Architecture](#-system-architecture)
4. [Technology Stack](#-technology-stack)
5. [End-to-End Workflow](#-end-to-end-workflow)
6. [UI & Design System v2.0](#-ui--design-system-v20)
7. [Installation & Setup](#-installation--setup)
8. [API Reference](#-api-reference)
9. [Future Roadmap](#-future-roadmap)

---

## 🚨 The Problem

Farmers and agricultural stakeholders often lack a fast, intelligent, and easy-to-understand system that combines visual crop analysis with environmental risk prediction:
- **Late Detection:** Manual ground-level inspection covers < 5% of fields.
- **Complexity:** Raw drone images go unused without expert agronomist interpretation.
- **Weather Blindness:** Weather's role in disease spread is known but not mathematically quantified for farmers.

**CropGuard AI** solves this by generating explainable AI outputs paired with real-time forecasting.

---

## 🚀 Key Features

*   **Aerial & Drone Image Analysis:** Upload field imagery (up to 5 images per batch) to automatically detect diseases using state-of-the-art vision models. Includes built-in support for tiling and resizing large datasets.
*   **Spatial Disease Localization:** The system generates Heatmaps and Bounding Boxes highlighting exactly where symptoms are present in the field, color-coded by severity.
*   **Severity Estimation Engine:** Automatically categorizes crop fields into `Healthy` (0-5%), `Low` (5-15%), `Medium` (15-40%), and `High` (>40%) severity zones based on the infected pixel ratio.
*   **Real-Time Weather Integration:** Pulls live climate data (temperature, humidity, precipitation) along with a 3-7 day forecast for the field's GPS location via external Weather APIs.
*   **Predictive Risk Engine:** Cross-references current detection severity with upcoming weather patterns to predict future disease spread risk (e.g., fungal infections spreading rapidly due to upcoming rain).
*   **Expert Recommendations:** Outputs jargon-free, actionable advisory steps customized for the specific disease detected and forecasted risk level.

---

## 📁 System Architecture

The project adheres to a **"Modular Monolith"** concept to ensure the application maintains a very simple local deployment state suitable for demonstrations and high hackathon velocity.

```text
CLIENT (User Browser) 
   │
   ├── Upload Screen ───────▶ POST /upload
   └── Dashboard Render ◀─── GET /results
   
BACKEND (FastAPI)
   │
   ├── Image Preprocessor (Resize, Normalize, Tile)
   ├── AI Vision Engine (PyTorch / Inference Model)
   ├── Weather Fetcher (REST API to OpenWeatherMap)
   └── Risk/Advisory Engine (Rule-based Decision Logic)
```

1.  **Frontend Module (`/frontend`)**: Handles file uploading, image pre-fetching, multi-step progress bar simulations, metric-rendering, and caching the dashboard payloads. Includes responsive `<DetectionSummary />`, `<WeatherPanel />`, and `<RiskForecast />` elements.
2.  **API Gateway Layer (`/backend`)**: Handles POST requests containing base64/binary image payloads, validates inputs against structural constraints, and coordinates processing.
3.  **Vision Engine**: Pre-processes images, executes model inferences, and generates output visual artifacts.
4.  **Weather Engine**: Coordinates REST-based polling of 3rd-party weather environments and integrates current telemetry.
5.  **Advisory Engine**: Evaluates telemetry and vision outputs locally against hard-coded agronomist rule-bases to compile the final JSON string summaries.

---

## 🛠️ Technology Stack

| Domain | Technologies |
| :--- | :--- |
| **Frontend Interface** | React.js, Vite |
| **Styling & CSS** | Custom CSS Modules, Flexbox/Grid layouts, Glassmorphism tokens |
| **Data Visualization** | Recharts (Radar / Probability Charts) |
| **Backend Server** | Python, FastAPI, Uvicorn |
| **AI/ML Pipeline Core**| PyTorch, ONNX Runtime, OpenCV, Pillow |
| **Weather Service**| Axios/Fetch integrations to external Weather APIs |

---

## 🔄 End-to-End Workflow

1.  **Image Input:** User uploads an image via drag-and-drop or file browser. Constraints: JPG/PNG, Max 20MB.
2.  **Preprocessing:** Image is validated, resized to standard model dimensions (e.g., 224x224 or 512x512), and normalized.
3.  **AI Detection:** The model performs a multi-class classification resulting in a predicted label, a confidence score (0.0 to 1.0), and a spatial activation map.
4.  **Post-Processing:** The spatial map is converted into a transparent gradient heatmap overlaid on the original image.
5.  **Data Fetching:** Location constraints are parsed into a Weather API call retrieving Temp, Humidity, Precip, and Wind constraints.
6.  **Risk Calculation:** The backend groups the detection output + weather conditions to determine "Disease Spread Probability".
7.  **Dashboard Yield:** The completed JSON is delivered to the React frontend, dynamically building the interface.

---

## 🧪 UI & Design System v2.0

The frontend features a thoroughly tested, professional-grade visual layer meant to emulate high-end SaaS applications rather than simple prototypes.

*   **Vector Iconography:** Complete departure from system emojis to clean, scalable SVG visual markers.
*   **Typography Symmetries:** Variables weights using **Inter** for standard readable typography and **JetBrains Mono** for precise numeric data reporting.
*   **Grid fractional rendering:** Using exact mathematical alignments (`justify-content: center` & `grid-template-columns: repeat(4, 1fr)`) to enforce symmetrical rendering bounds across standard and wide displays.
*   **Depth & Elevation:** Multi-layered ambient shadows and CSS custom tokens simulating a tactile, card-based interface. 
*   **Print Stylesheets Built-In:** Press `CTRL/CMD+P` or click "Export PDF" from the UI to automatically strip away navigation menus and input boxes to produce perfectly formatted agronomy reports ready for printing.

---

## 🏃🏽‍♂️ Installation & Setup

The application is split into two halves: the Backend API and the Frontend Vite server.

### 1. Start the Backend API (FastAPI)
```bash
cd backend

# Create a virtual environment
python -m venv venv

# Activate the environment
# On Windows: 
venv\Scripts\activate 
# On Mac/Linux: 
source venv/bin/activate

# Install requirements
pip install -r requirements.txt

# Start the server (runs on localhost:8000 by default)
uvicorn main:app --reload
```

### 2. Start the Frontend Application (Vite)
Open a new terminal window:
```bash
cd frontend

# Install Node dependencies
npm install

# Start the development server
npm run dev
```

### 3. Usage
- Navigate your browser to `http://localhost:5173`.
- Try out the **Demo Mode** by clicking on "Healthy Field", "Mild Disease", or "Severe Infection" sample cards right on the front page to view the generated UI rendering pipelines instantly.
- Alternatively, upload your own `.jpg`, `.jpeg`, or `.png` images into the central upload zone!

---

## 🔌 API Reference (Core Endpoints)

### `POST /api/analyze` 
Main orchestration endpoint.
- **Content-Type**: `multipart/form-data`
- **Body**: 
  - `files`: The image(s) to scan.
  - `location`: (Optional) City or GPS string.
- **Returns**: A complex JSON object containing `detection_results`, `weather_metrics`, `spread_risk`, and `agronomy_recommendations`.

### `GET /api/weather?location={city}`
Direct weather fetching utility.

---

## 🔮 Future Roadmap

- **Autonomous Drone Routing:** Native integration to ingest RTMP feeds from drones actively flying routes.
- **Enterprise Farm ERP Integration:** Allowing tracking of severe outbreaks over time against farm management software.
- **Historical Season Analytics:** Mapping multiple years of detection metadata to view seasonal infection trends.
- **Edge AI Optimization:** Pushing tiny-ML models natively onto drone hardware for remote offline scanning without cloud dependencies.

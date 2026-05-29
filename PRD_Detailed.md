# Product Requirements Document (PRD)

## AI Crop Disease Detection & Forecasting System

**Using Drone Imagery + Weather Intelligence**

---

| Field | Detail |
|---|---|
| **Document ID** | PRD-AGRI-2026-001 |
| **Version** | 2.0 (Detailed) |
| **Status** | Draft — Pre-Implementation |
| **Created** | 2026-04-15 |
| **Last Updated** | 2026-04-15 |
| **Author** | Development Team |
| **Audience** | Dev Team · AI/ML Team · UI/UX Team · Hackathon Judges · Implementation Agents |

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Document Purpose & Scope](#2-document-purpose--scope)
3. [Problem Statement](#3-problem-statement)
4. [Product Vision & Mission](#4-product-vision--mission)
5. [Goals & Objectives](#5-goals--objectives)
6. [Non-Goals & Explicit Exclusions](#6-non-goals--explicit-exclusions)
7. [Target Users & Personas](#7-target-users--personas)
8. [Core User Problems & Pain Points](#8-core-user-problems--pain-points)
9. [Product Scope](#9-product-scope)
10. [High-Level System Architecture](#10-high-level-system-architecture)
11. [Detailed Workflow & Data Flow](#11-detailed-workflow--data-flow)
12. [Functional Requirements](#12-functional-requirements)
13. [AI/ML Requirements](#13-aiml-requirements)
14. [Weather Forecasting & Risk Engine](#14-weather-forecasting--risk-engine)
15. [Recommendation Engine](#15-recommendation-engine)
16. [System Features Matrix](#16-system-features-matrix)
17. [User Stories & Acceptance Criteria](#17-user-stories--acceptance-criteria)
18. [UI/UX Design Specification](#18-uiux-design-specification)
19. [Data Requirements & Data Model](#19-data-requirements--data-model)
20. [Data Processing Pipelines](#20-data-processing-pipelines)
21. [API Contract Specification](#21-api-contract-specification)
22. [Technology Stack](#22-technology-stack)
23. [Non-Functional Requirements](#23-non-functional-requirements)
24. [Error Handling & Edge Cases](#24-error-handling--edge-cases)
25. [Security & Privacy](#25-security--privacy)
26. [Risk Assessment & Mitigation](#26-risk-assessment--mitigation)
27. [Success Metrics & KPIs](#27-success-metrics--kpis)
28. [MVP Build Plan & Phased Roadmap](#28-mvp-build-plan--phased-roadmap)
29. [Testing Strategy](#29-testing-strategy)
30. [Deployment & Infrastructure](#30-deployment--infrastructure)
31. [Future Scope & Growth Path](#31-future-scope--growth-path)
32. [Hackathon Strategy & Demo Script](#32-hackathon-strategy--demo-script)
33. [Deliverables Checklist](#33-deliverables-checklist)
34. [Open Questions & Decision Log](#34-open-questions--decision-log)
35. [Glossary](#35-glossary)
36. [Appendices](#36-appendices)

---

## 1. Executive Summary

This document defines the complete product requirements for an **AI-powered Crop Disease Detection & Forecasting System** that leverages drone/aerial imagery and real-time weather intelligence to help farmers detect crop disease early, understand its spatial spread, anticipate future risk, and take preventive action.

### What the product does

The system accepts aerial field images (captured by drones or handheld cameras), runs AI-based disease detection on the imagery, identifies and localizes infected crop zones, estimates severity, fetches real-time and forecast weather data, computes a disease-spread risk score, and presents all findings in a farmer-friendly dashboard with clear, actionable recommendations.

### Why it matters

- **$220 billion** is lost globally each year due to crop diseases (FAO estimates).
- Manual field inspection covers < 5% of crop area per visit.
- By the time symptoms are visible to the naked eye, 30–60% of yield damage may already be locked in.
- Weather-aware early detection can reduce crop loss by up to **40%** when paired with timely intervention.

### What makes it different

This is **not** a simple image classifier. It is an end-to-end agricultural decision-support pipeline that uniquely combines:

1. **Visual AI** — disease detection and spatial localization from aerial imagery
2. **Environmental Intelligence** — real-time weather integration and forecasting
3. **Decision Support** — severity estimation, risk scoring, and plain-language recommendations
4. **Explainability** — visual overlays (heatmaps, bounding boxes) that show *why* the AI flagged an area

---

## 2. Document Purpose & Scope

### 2.1 Purpose

This PRD serves as the **single source of truth** for the design, development, and demonstration of the Crop Disease Detection System. It is intended to be directly consumable by:

| Audience | How they use this document |
|---|---|
| **Development Team** | Build backend, frontend, and integration layers |
| **AI/ML Team** | Train, validate, and deploy the disease detection model |
| **UI/UX Team** | Design screens, visual language, and interaction flows |
| **Hackathon Judges** | Evaluate problem-solution alignment, innovation, and impact |
| **Implementation Agents** | IDE-based AI coding assistants that auto-generate code from specs |

### 2.2 Document Scope

This document covers:

- ✅ Product vision, goals, and non-goals
- ✅ User research (personas, problems, stories)
- ✅ Functional requirements with detailed acceptance criteria
- ✅ AI/ML model specifications and training strategy
- ✅ Weather forecasting logic and risk engine rules
- ✅ Complete API contract definitions (request/response schemas)
- ✅ UI/UX wireframe descriptions and visual design language
- ✅ Data model and database schema
- ✅ Technology stack recommendations
- ✅ Non-functional requirements (performance, security, reliability)
- ✅ Error handling and edge case catalog
- ✅ Testing strategy
- ✅ Deployment and infrastructure plan
- ✅ Phased MVP roadmap
- ✅ Hackathon demo script and presentation strategy

### 2.3 Versioning

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0 | 2026-04-15 | Team | Initial draft PRD |
| 2.0 | 2026-04-15 | Team | Expanded to detailed PRD with full technical specs |

---

## 3. Problem Statement

### 3.1 The Core Problem

Farmers and agricultural stakeholders lack a **fast, intelligent, and easy-to-understand system** that combines visual crop analysis with environmental risk prediction to detect disease early and prevent large-scale crop loss.

### 3.2 Problem Decomposition

| # | Sub-Problem | Impact | Current "Solution" |
|---|---|---|---|
| P1 | Disease symptoms are hard to notice early from ground level | Late detection → irreversible damage | Manual walking inspection (covers < 5% of field) |
| P2 | Manual inspection of large fields is slow, expensive, and labor-intensive | High cost per acre; human fatigue and error | Hire additional labor or ignore large sections |
| P3 | Drone imagery is informative but difficult to interpret manually | Raw images go unused; no actionable insight | Expert agronomist reviews (expensive, delayed) |
| P4 | Weather conditions critically influence disease spread but are ignored | Reactive treatment instead of preventive | Farmer's intuition or generic weather apps |
| P5 | Farmers need simple guidance, not raw AI predictions or data dumps | Low technology adoption; distrust of AI | Word of mouth; local experience |

### 3.3 Root Cause Analysis

```
Crop Loss Due to Disease
├── Late Detection
│   ├── Ground-level inspection misses early symptoms
│   ├── Large fields cannot be fully covered manually
│   └── No automated monitoring exists for most farms
├── No Predictive Capability
│   ├── Weather-disease correlation is known but not used
│   ├── No accessible tool combines imagery + weather
│   └── Historical data is not leveraged
└── Poor Decision Support
    ├── Raw data ≠ actionable advice
    ├── Existing tools are designed for researchers, not farmers
    └── No localized, real-time guidance exists
```

### 3.4 Opportunity Size

- **Global addressable market**: 570+ million farms worldwide (IFAD)
- **Drone agriculture market**: projected $18.22 billion by 2030 (MarketsandMarkets)
- **Precision agriculture**: growing at 12.7% CAGR
- **Key adoption driver**: cost of crop loss far exceeds cost of AI monitoring

---

## 4. Product Vision & Mission

### 4.1 Vision Statement

> Create a **field-level crop disease monitoring system** that enables any farmer — regardless of technical skill — to detect disease early, understand its spatial spread, anticipate future risk based on weather, and take preventive action before large-scale crop loss occurs.

### 4.2 Mission Statement

> Democratize AI-powered agriculture by making disease detection as simple as uploading a photo, and disease prevention as clear as reading a weather forecast.

### 4.3 Long-Term Vision (Beyond Hackathon)

A **precision agriculture assistant** that:
- Continuously monitors fields via drone feeds and IoT sensors
- Builds historical disease maps for every field
- Predicts disease outbreaks 7–14 days in advance
- Automatically triggers alerts and treatment recommendations
- Integrates with farm management systems and supply chains

### 4.4 Design Principles

| Principle | Description |
|---|---|
| **Farmer-First** | Every feature is designed for non-technical users first |
| **Explainable AI** | The system always shows *why* it flagged something |
| **Graceful Degradation** | If one component fails, the rest still work |
| **Demo-Ready** | Every feature must be visually impressive and easy to present |
| **Modularity** | Components are independent and replaceable |
| **Data-Driven** | Decisions are backed by AI inference + weather data, not guesswork |

---

## 5. Goals & Objectives

### 5.1 Primary Goals

| # | Goal | Success Metric | Priority |
|---|---|---|---|
| G1 | Detect crop disease from drone/aerial imagery | Model accuracy ≥ 85% on sample dataset | P0 (Must Have) |
| G2 | Highlight affected areas spatially in the field image | User can visually identify infected zones on output image | P0 |
| G3 | Estimate disease severity (Low / Medium / High) | Severity displayed for every detection result | P0 |
| G4 | Use weather data to forecast disease spread risk | Risk score (Low/Medium/High) generated with rationale | P0 |
| G5 | Present results in a clear, farmer-friendly dashboard | Complete results visible in ≤ 2 screens/scrolls | P0 |

### 5.2 Secondary Goals

| # | Goal | Success Metric | Priority |
|---|---|---|---|
| G6 | Make the system explainable and easy to trust | Heatmap/overlay is generated for every prediction | P1 (Should Have) |
| G7 | Support multiple crop types in the future | Architecture allows model swapping without refactoring | P1 |
| G8 | Enable quick deployment as hackathon prototype | Full demo flow works in < 10 min setup | P1 |
| G9 | Provide actionable recommendations in plain language | Every result includes ≥ 1 recommendation | P1 |
| G10 | Generate downloadable field report | PDF/text report available for each scan | P2 (Nice to Have) |

### 5.3 Objectives & Key Results (OKRs)

**Objective**: Deliver a working, demo-ready crop disease detection and forecasting prototype.

| Key Result | Target |
|---|---|
| KR1: Disease detection model trained and serving | ≥ 85% accuracy on test split |
| KR2: End-to-end pipeline operational | Upload → Result in ≤ 10 seconds |
| KR3: Weather integration live | Data from ≥ 1 weather API with 3-day forecast |
| KR4: Dashboard complete | All 8 core panels rendered and functional |
| KR5: Demo script rehearsed | Full demo completed in ≤ 5 minutes |

---

## 6. Non-Goals & Explicit Exclusions

The following are **explicitly out of scope** for the hackathon MVP. They represent future capabilities, not current commitments.

| # | Non-Goal | Rationale |
|---|---|---|
| NG1 | Real drone hardware integration | Requires physical hardware, flight permits, and safety protocols |
| NG2 | Live autonomous drone flight control | Complex robotics problem; not relevant to AI/ML demo |
| NG3 | Full pesticide prescription engine | Requires agricultural expertise and regulatory compliance |
| NG4 | Farm ERP integration | Enterprise integration is a post-MVP concern |
| NG5 | Long-term historical analytics across seasons | Requires months/years of data collection |
| NG6 | Multi-language voice assistant | NLP/voice is a separate product stream |
| NG7 | Real-time edge AI on drone camera | Requires edge hardware optimization |
| NG8 | Real-time drone streaming | WebRTC/RTSP complexity; not needed for demo |
| NG9 | Disease treatment automation | Dangerous without certified agronomist oversight |
| NG10 | Satellite imagery fusion | Different resolution, preprocessing, and model requirements |
| NG11 | Fine-grained yield prediction | Requires crop growth models beyond disease detection |
| NG12 | Blockchain traceability | Not relevant to core value proposition |

---

## 7. Target Users & Personas

### 7.1 User Segmentation

| Segment | Role | Technical Level | Primary Need |
|---|---|---|---|
| **Primary** | Farmer / Field Manager | Low–Medium | Quick visual answer: *where is the disease? how bad? what to do?* |
| **Secondary** | Agricultural Consultant / Agronomist | Medium–High | Disease pattern analysis, severity assessment, spread prediction |
| **Tertiary** | Hackathon Judge / Evaluator | Varies | Clear problem-solution narrative, innovation, demo quality |
| **Operational** | System Admin / Demo Operator | High | Upload samples, verify outputs, debug during presentation |

### 7.2 Detailed Personas

#### Persona A: Rajesh — Small Farmer

| Attribute | Detail |
|---|---|
| **Age** | 42 |
| **Education** | High school |
| **Farm Size** | 5 acres (rice + wheat) |
| **Tech Comfort** | Owns a smartphone; uses WhatsApp |
| **Pain Points** | Lost 30% of last season's crop to blast disease discovered too late; Cannot afford an agronomist; Doesn't understand technical AI output |
| **Goals** | Know where disease is; Know how bad it is; Know what to do — in simple words |
| **Quote** | *"I just want to know if my crop is sick and what I should do about it."* |
| **Usage Pattern** | Weekly scan after drone flyover; Checks dashboard on phone |
| **Key Requirement** | Simple, visual, jargon-free output with clear actionable advice |

#### Persona B: Priya — Farm Supervisor

| Attribute | Detail |
|---|---|
| **Age** | 35 |
| **Education** | BSc Agriculture |
| **Farm Size** | 200+ acres across 4 locations |
| **Tech Comfort** | Uses farm management apps; comfortable with dashboards |
| **Pain Points** | Cannot physically inspect all fields daily; Needs zone-level prioritization; Weather impact on disease is known but not quantified |
| **Goals** | Zone-wise risk overview; Severity-based priority list; Weather-correlated forecasts |
| **Quote** | *"I need to know which fields need attention first, today and this week."* |
| **Usage Pattern** | Daily check of all field scans; Reviews risk forecasts every morning |
| **Key Requirement** | Multi-field support, severity ranking, weather risk timeline |

#### Persona C: Dr. Sharma — Agricultural Scientist / Agronomist

| Attribute | Detail |
|---|---|
| **Age** | 50 |
| **Education** | PhD Plant Pathology |
| **Role** | Government agriculture extension officer |
| **Tech Comfort** | Uses research tools; familiar with GIS and remote sensing |
| **Pain Points** | Too many fields to advise; Needs data-driven triage; Current tools are desktop-only and expensive |
| **Goals** | Validate AI predictions against known disease patterns; Use system as a decision aid, not final authority; Access confidence scores and model details |
| **Quote** | *"Show me the evidence — where exactly, how confident, and what does weather say."* |
| **Usage Pattern** | Reviews flagged high-severity cases; Cross-references with field visits |
| **Key Requirement** | Detailed output with confidence scores, heatmaps, and weather correlation rationale |

#### Persona D: Hackathon Judge

| Attribute | Detail |
|---|---|
| **Role** | Technical evaluator / Industry mentor |
| **Evaluation Criteria** | Problem clarity, Solution innovation, Technical depth, Demo quality, Real-world potential |
| **Attention Span** | 5-minute demo window |
| **Quote** | *"Can you show me the full flow in under 5 minutes?"* |
| **Key Requirement** | Impressive visual output, clear narrative, working end-to-end demo |

---

## 8. Core User Problems & Pain Points

### 8.1 Problem-Solution Mapping

| # | User Problem | Severity | Our Solution |
|---|---|---|---|
| UP1 | Disease symptoms are invisible from ground level in early stages | **Critical** | AI-powered aerial image analysis detects sub-visual patterns |
| UP2 | Manual inspection covers < 5% of field per visit | **High** | Drone imagery covers 100% of field in minutes |
| UP3 | Raw drone images are meaningless without expert interpretation | **High** | AI auto-interprets images and generates visual overlays |
| UP4 | Weather's role in disease spread is known but not applied | **Medium** | Real-time weather integration with rule-based risk scoring |
| UP5 | Existing solutions are designed for researchers, not farmers | **High** | Farmer-friendly dashboard with plain-language recommendations |
| UP6 | No single tool combines detection + localization + weather + advice | **Medium** | End-to-end pipeline in one unified interface |
| UP7 | Farmers don't trust black-box AI outputs | **Medium** | Explainable AI with visual evidence (heatmaps, overlays) |

### 8.2 Job-to-Be-Done Framework

| When I… | I want to… | So that I can… |
|---|---|---|
| Fly my drone over my field | Upload the images and get instant analysis | Know if there's disease without walking the whole field |
| See a flagged area on the map | Understand how severe it is | Decide whether to act now or monitor |
| Plan my week's farm work | See weather-based disease risk forecast | Prioritize which fields need attention first |
| Get a disease alert | Receive a clear recommendation | Take the right action immediately |
| Present to my cooperative | Download a field health report | Get support or funding for treatment |

---

## 9. Product Scope

### 9.1 In Scope (Hackathon MVP)

| Category | Feature | Priority |
|---|---|---|
| **Image Input** | Upload single/multiple drone or field images (JPG, PNG, JPEG) | P0 |
| **Preprocessing** | Auto-resize, normalize, optional denoise, tile large images | P0 |
| **Disease Detection** | Binary classification (healthy/diseased) with confidence scores | P0 |
| **Disease Localization** | Heatmap overlays or bounding boxes on infected zones | P0 |
| **Severity Estimation** | Low/Medium/High based on infected area ratio | P0 |
| **Disease Type (Enhanced)** | Multi-class classification (blight, rust, leaf spot, mildew, pest damage) | P1 |
| **Weather Integration** | Fetch current + 3–7 day forecast via weather API | P0 |
| **Risk Forecasting** | Rule-based disease spread risk (Low/Medium/High) with rationale | P0 |
| **Recommendations** | Plain-language actionable advice per scan result | P1 |
| **Dashboard** | Unified results view with all panels | P0 |
| **Report Generation** | Downloadable/copyable field summary | P2 |

### 9.2 Out of Scope (Hackathon MVP)

| Feature | Reason for Exclusion |
|---|---|
| Real-time drone streaming | Requires RTSP/WebRTC infrastructure |
| Disease treatment automation | Regulatory and safety concerns |
| Satellite imagery fusion | Different preprocessing pipeline |
| Fine-grained yield prediction | Requires crop growth models |
| Blockchain traceability | Not relevant to core problem |
| Multi-language support | Internationalization is post-MVP |
| User accounts & authentication | Not needed for demo |
| Historical data analytics | Requires data collection period |

---

## 10. High-Level System Architecture

### 10.1 Architecture Diagram (Conceptual)

```
┌──────────────────────────────────────────────────────────────────────┐
│                        CLIENT (Browser/Mobile)                       │
│  ┌──────────┐  ┌───────────┐  ┌──────────┐  ┌────────────────────┐  │
│  │  Upload   │  │ Analysis  │  │ Forecast │  │     Report         │  │
│  │  Screen   │  │  Screen   │  │  Screen  │  │     Screen         │  │
│  └─────┬────┘  └─────┬─────┘  └────┬─────┘  └────────┬───────────┘  │
│        │              │             │                  │              │
└────────┼──────────────┼─────────────┼──────────────────┼──────────────┘
         │              │             │                  │
         ▼              ▼             ▼                  ▼
┌──────────────────────────────────────────────────────────────────────┐
│                       API GATEWAY / BACKEND                          │
│                                                                      │
│  ┌───────────────┐  ┌──────────────┐  ┌────────────────────────┐     │
│  │  Image Upload  │  │  Combined    │  │  Report Generation     │     │
│  │  Endpoint      │  │  Analysis    │  │  Endpoint              │     │
│  │  POST /upload  │  │  GET /result │  │  GET /report           │     │
│  └───────┬───────┘  └──────┬───────┘  └──────────┬─────────────┘     │
│          │                 │                      │                   │
│  ┌───────▼───────────────────────────────────────────────────────┐    │
│  │                    ORCHESTRATION LAYER                         │    │
│  │  Coordinates: preprocessing → inference → weather → risk      │    │
│  │               → recommendations → response assembly           │    │
│  └─────┬──────────┬──────────┬───────────────┬───────────────────┘    │
│        │          │          │               │                        │
│  ┌─────▼────┐ ┌──▼──────┐ ┌▼──────────┐ ┌──▼───────────────┐        │
│  │  Image   │ │   AI    │ │  Weather  │ │  Recommendation  │        │
│  │ Preproc  │ │ Engine  │ │  Service  │ │  Engine          │        │
│  │ Module   │ │ Module  │ │  Module   │ │  Module          │        │
│  └──────────┘ └─────────┘ └───────────┘ └──────────────────┘        │
│                    │               │                                  │
└────────────────────┼───────────────┼──────────────────────────────────┘
                     │               │
              ┌──────▼──────┐  ┌─────▼─────────┐
              │  ML Model   │  │  Weather API   │
              │  (PyTorch/  │  │  (OpenWeather/ │
              │   TF Lite)  │  │   WeatherAPI)  │
              └─────────────┘  └───────────────┘
```

### 10.2 Component Descriptions

| Component | Responsibility | Technology Options |
|---|---|---|
| **Client (Frontend)** | User interface — upload, dashboard, visualizations | React / Next.js / Vanilla HTML+JS |
| **API Gateway** | Route requests, validate input, manage responses | FastAPI / Flask / Express.js |
| **Orchestration Layer** | Coordinate pipeline: preprocess → detect → forecast → recommend | Python service layer |
| **Image Preprocessing** | Resize, normalize, tile, enhance input images | OpenCV, Pillow, torchvision |
| **AI Engine** | Run disease detection model inference | PyTorch / TensorFlow / ONNX Runtime |
| **Weather Service** | Fetch and parse weather data from external API | HTTP client + OpenWeatherMap / WeatherAPI |
| **Recommendation Engine** | Generate plain-language advice based on detection + weather | Rule-based Python module |
| **Report Generator** | Assemble scan results into downloadable format | Jinja2 templates / PDF library |

### 10.3 Architecture Principles

1. **Modular Monolith** — single deployable unit with clear internal boundaries (not microservices for hackathon)
2. **API-First** — frontend communicates with backend only via REST API
3. **Stateless Processing** — each request is self-contained; no server-side session state needed
4. **Graceful Degradation** — if weather API fails, detection still works; if model fails, error is shown cleanly
5. **File-Based Storage** — no database for MVP; images and results stored in filesystem

---

## 11. Detailed Workflow & Data Flow

### 11.1 End-to-End Flow

```
Step 1: User opens the application
        └── Landing page loads with upload area and location input

Step 2: User uploads one or more drone images
        ├── Frontend validates file type (JPG/PNG/JPEG) and size (≤ 20 MB)
        ├── Shows upload progress bar
        └── Sends images to backend via multipart POST

Step 3: Backend receives and preprocesses images
        ├── Validates file integrity (not corrupted, correct format)
        ├── Resizes to model input dimensions (e.g., 224×224 or 512×512)
        ├── Normalizes pixel values to [0, 1] or model-specific range
        ├── Optionally tiles large images (> 2000px) into overlapping patches
        └── Optionally applies contrast enhancement / denoising

Step 4: AI model performs disease detection
        ├── Each image/patch is fed through the trained model
        ├── Model outputs:
        │   ├── Predicted label (healthy / diseased / disease-type)
        │   ├── Confidence score (0.0 – 1.0)
        │   └── Spatial activation map (CAM / GradCAM for heatmap)
        ├── Results are aggregated across patches if tiled
        └── Overall infection percentage is calculated

Step 5: Post-processing generates visual outputs
        ├── Heatmap overlay is generated from activation maps
        ├── Bounding boxes drawn around high-confidence regions
        ├── Color-coded: green (healthy), yellow (suspicious), red (infected)
        └── Annotated image is saved as output artifact

Step 6: Weather service fetches environmental data
        ├── Location is determined from user input (city/coordinates)
        ├── Current weather data is fetched:
        │   ├── Temperature (°C)
        │   ├── Humidity (%)
        │   ├── Precipitation (mm)
        │   ├── Wind speed (km/h)
        │   └── Cloud cover (%)
        └── 3–7 day forecast is retrieved

Step 7: Risk engine calculates disease spread probability
        ├── Evaluates current detection severity
        ├── Evaluates weather conditions against disease-spread rules
        ├── Computes risk scores: current / next-day / 3-day
        ├── Generates rationale text (e.g., "High humidity + rain forecast
        │   increases fungal disease spread risk over next 48 hours")
        └── Outputs risk level: Low / Medium / High with explanation

Step 8: Recommendation engine generates advice
        ├── Maps (severity × risk) to recommendation templates
        ├── Produces 1–3 actionable recommendations:
        │   ├── Immediate action (if needed)
        │   ├── Monitoring suggestion
        │   └── Professional consultation advice
        └── Language is farmer-friendly and jargon-free

Step 9: Response is assembled and sent to frontend
        ├── JSON response contains:
        │   ├── Original image reference
        │   ├── Annotated image (base64 or URL)
        │   ├── Detection results (label, confidence, severity, infection %)
        │   ├── Weather data
        │   ├── Risk forecast
        │   └── Recommendations
        └── Frontend renders the complete dashboard

Step 10: User reviews results on the dashboard
         ├── Annotated image with disease overlay
         ├── Severity indicator (color-coded)
         ├── Weather panel with current + forecast
         ├── Risk level with explanation
         ├── Recommendation box
         └── Option to download/copy report
```

### 11.2 Sequence Diagram

```
User        Frontend        Backend         AI Model       Weather API
 │              │               │               │               │
 │──Upload──────▶               │               │               │
 │              │──POST /api/──▶│               │               │
 │              │   analyze     │               │               │
 │              │               │──Preprocess───│               │
 │              │               │──Inference────▶               │
 │              │               │◀──Results─────│               │
 │              │               │               │               │
 │              │               │──Fetch────────────────────────▶
 │              │               │◀──Weather Data────────────────│
 │              │               │               │               │
 │              │               │──Risk Calc────│               │
 │              │               │──Recommend────│               │
 │              │               │               │               │
 │              │◀──JSON────────│               │               │
 │◀──Dashboard──│               │               │               │
 │              │               │               │               │
```

### 11.3 Data Flow Summary

| Stage | Input | Output | Duration Target |
|---|---|---|---|
| Upload | Image file(s) + location | Validated file on server | < 2 sec |
| Preprocessing | Raw image | Model-ready tensor | < 1 sec |
| Inference | Tensor | Prediction + activation map | < 3 sec |
| Post-processing | Prediction + activation | Annotated image + metrics | < 1 sec |
| Weather fetch | Location string | Weather JSON | < 2 sec |
| Risk calculation | Detection + weather | Risk scores + rationale | < 0.5 sec |
| Recommendation | Severity + risk | Advice text | < 0.5 sec |
| **Total pipeline** | **Image + location** | **Complete dashboard data** | **< 10 sec** |

---

## 12. Functional Requirements

### FR-01: Image Upload

| Attribute | Specification |
|---|---|
| **ID** | FR-01 |
| **Title** | Image Upload System |
| **Priority** | P0 |
| **Description** | The system shall allow users to upload one or more aerial/drone field images for disease analysis. |

**Detailed Requirements:**

| # | Requirement | Detail |
|---|---|---|
| FR-01.1 | Supported formats | JPG, JPEG, PNG |
| FR-01.2 | Maximum file size | 20 MB per image |
| FR-01.3 | Maximum batch size | 5 images per upload (MVP) |
| FR-01.4 | Upload mechanism | Drag-and-drop zone + file browser button |
| FR-01.5 | Progress indication | Progress bar per file with percentage |
| FR-01.6 | Validation - format | Reject unsupported formats with message: *"Please upload a JPG, JPEG, or PNG image."* |
| FR-01.7 | Validation - size | Reject oversized files with message: *"File is too large. Maximum size is 20 MB."* |
| FR-01.8 | Validation - corruption | Detect corrupted files; display: *"This file appears to be damaged. Please try another image."* |
| FR-01.9 | Thumbnail preview | Show thumbnail of each uploaded image before processing |
| FR-01.10 | Remove/replace | Allow user to remove a queued image before submitting |

**Acceptance Criteria:**

- [ ] User can upload a single valid image and see a success confirmation
- [ ] User can upload up to 5 images in one batch
- [ ] Invalid file formats are rejected with a clear, user-friendly error message
- [ ] Files exceeding 20 MB are rejected with appropriate feedback
- [ ] Upload progress is visible per file
- [ ] Thumbnails are displayed for each uploaded image

---

### FR-02: Image Preprocessing

| Attribute | Specification |
|---|---|
| **ID** | FR-02 |
| **Title** | Image Preprocessing Pipeline |
| **Priority** | P0 |
| **Description** | The system shall automatically preprocess uploaded images into a format compatible with the AI model before running inference. |

**Detailed Requirements:**

| # | Requirement | Detail |
|---|---|---|
| FR-02.1 | Resize | Scale images to model input dimensions (configurable; default 224×224 for classification, 512×512 for segmentation) |
| FR-02.2 | Normalize | Convert pixel values to [0, 1] range; apply model-specific mean/std normalization (e.g., ImageNet: mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]) |
| FR-02.3 | Color space | Convert to RGB if input is RGBA, grayscale, or CMYK |
| FR-02.4 | Denoising (Optional) | Apply Gaussian blur or bilateral filter for noisy images (configurable toggle) |
| FR-02.5 | Contrast enhancement (Optional) | CLAHE (Contrast Limited Adaptive Histogram Equalization) for low-contrast images |
| FR-02.6 | Tiling for large images | If input image width or height > 2000px, split into overlapping patches (stride = 75% of patch size) |
| FR-02.7 | Orientation correction | Auto-correct image rotation using EXIF data |
| FR-02.8 | Aspect ratio preservation | Resize with padding (letterboxing) to avoid distortion |

**Acceptance Criteria:**

- [ ] Images of various sizes are correctly resized to model input dimensions
- [ ] Pixel values are normalized to the expected range
- [ ] Large drone images (> 2000px) are tiled into patches with 25% overlap
- [ ] Preprocessing does not distort or remove key crop features
- [ ] Processing completes in < 1 second per image

---

### FR-03: Disease Detection (AI Classification)

| Attribute | Specification |
|---|---|
| **ID** | FR-03 |
| **Title** | AI-Powered Crop Disease Detection |
| **Priority** | P0 |
| **Description** | The system shall analyze preprocessed images using a trained AI model to classify crop regions as healthy or diseased. |

**Detailed Requirements:**

| # | Requirement | Detail |
|---|---|---|
| FR-03.1 | MVP Classification | Binary classification: Healthy / Diseased |
| FR-03.2 | Enhanced Classification | Multi-class: Healthy / Blight / Rust / Leaf Spot / Mildew / Pest Damage |
| FR-03.3 | Confidence score | Output probability score (0.00 – 1.00) for each class |
| FR-03.4 | Threshold | Default confidence threshold for "diseased" classification: ≥ 0.60 |
| FR-03.5 | Low-confidence handling | If highest confidence < 0.60, output "Uncertain — manual inspection recommended" |
| FR-03.6 | Patch-level inference | For tiled images, run inference on each patch independently |
| FR-03.7 | Aggregation | Combine patch-level results into field-level summary (weighted by confidence) |
| FR-03.8 | Inference speed | Single image processed in ≤ 3 seconds on CPU; ≤ 1 second on GPU |

**Acceptance Criteria:**

- [ ] Every uploaded image receives a disease classification label
- [ ] Confidence score is displayed for every prediction
- [ ] Low-confidence predictions trigger an uncertainty warning
- [ ] Multi-class mode correctly identifies disease types when enabled
- [ ] Inference completes within the specified time window

---

### FR-04: Disease Localization (Spatial Visualization)

| Attribute | Specification |
|---|---|
| **ID** | FR-04 |
| **Title** | Spatial Disease Localization and Visualization |
| **Priority** | P0 |
| **Description** | The system shall identify and visually indicate where disease appears within the input image. |

**Detailed Requirements:**

| # | Requirement | Detail |
|---|---|---|
| FR-04.1 | Heatmap overlay | Generate class activation map (CAM/GradCAM) overlaid on original image |
| FR-04.2 | Color mapping | Heatmap gradient: blue (no disease) → yellow (moderate) → red (severe) |
| FR-04.3 | Opacity control | Overlay at 40–60% opacity so original image remains visible |
| FR-04.4 | Bounding boxes (Optional) | Draw bounding boxes around contiguous infected regions |
| FR-04.5 | Zone labeling | Each detected zone labeled with severity (e.g., "Zone A: High") |
| FR-04.6 | Patch grid overlay | For tiled images, show grid with per-patch color coding (green/yellow/red) |
| FR-04.7 | Side-by-side view | Display original image next to annotated image for comparison |
| FR-04.8 | Zoom capability | User can click/tap to zoom into specific regions of the annotated image |

**Acceptance Criteria:**

- [ ] User can visually identify affected regions by color-coded overlay
- [ ] Heatmap clearly distinguishes healthy areas from infected areas
- [ ] Original image details are visible through the overlay
- [ ] Side-by-side comparison is available
- [ ] Overlay is generated for every detection result

---

### FR-05: Severity Estimation

| Attribute | Specification |
|---|---|
| **ID** | FR-05 |
| **Title** | Disease Severity Estimation |
| **Priority** | P0 |
| **Description** | The system shall estimate the overall disease severity for each scanned image based on detection results. |

**Severity Scale:**

| Level | Label | Infected Area % | Color Code | Urgency |
|---|---|---|---|---|
| 0 | **Healthy** | 0–5% | 🟢 Green | No action needed |
| 1 | **Low** | 5–15% | 🟡 Yellow | Monitor closely |
| 2 | **Medium** | 15–40% | 🟠 Orange | Inspect field; consider treatment |
| 3 | **High** | > 40% | 🔴 Red | Immediate action required |

**Calculation Logic:**

```
infected_pixels = count of pixels/patches classified as "diseased" with confidence ≥ threshold
total_pixels = count of all analyzed pixels/patches
infection_ratio = infected_pixels / total_pixels

severity = 
  if infection_ratio ≤ 0.05 → Healthy
  if infection_ratio ≤ 0.15 → Low
  if infection_ratio ≤ 0.40 → Medium
  if infection_ratio > 0.40 → High
```

**Additional Factors (Weighted Enhancement):**

| Factor | Weight | Logic |
|---|---|---|
| Average confidence of infected regions | 20% | Higher confidence → higher severity weight |
| Number of distinct infected clusters | 10% | Multiple clusters → more widespread |
| Location of infection (edge vs. center) | 5% | Center infection is more concerning |

**Acceptance Criteria:**

- [ ] Every detection result includes a severity level (Healthy/Low/Medium/High)
- [ ] Severity level is visually indicated with color coding
- [ ] Infection percentage is displayed as a number
- [ ] Severity is consistent with visual inspection of the overlay

---

### FR-06: Weather Data Integration

| Attribute | Specification |
|---|---|
| **ID** | FR-06 |
| **Title** | Real-Time Weather Data Integration |
| **Priority** | P0 |
| **Description** | The system shall fetch current weather conditions and short-term forecast data for the user-specified location. |

**Detailed Requirements:**

| # | Requirement | Detail |
|---|---|---|
| FR-06.1 | Location input | User provides city name OR GPS coordinates (lat/lon) |
| FR-06.2 | Default location | If no location provided, use a configurable default (e.g., "New Delhi") |
| FR-06.3 | Current weather | Fetch: temperature (°C), humidity (%), precipitation (mm), wind speed (km/h), cloud cover (%) |
| FR-06.4 | Forecast duration | Retrieve forecast for next 3–7 days (minimum 3 days) |
| FR-06.5 | Forecast fields | Daily: high/low temp, humidity, rain probability, wind speed |
| FR-06.6 | API provider | Primary: OpenWeatherMap (free tier) or WeatherAPI.com |
| FR-06.7 | Fallback | If API fails, display cached/mock data with "Weather data unavailable — showing estimated values" warning |
| FR-06.8 | Refresh | Weather data can be manually refreshed by the user |
| FR-06.9 | Dew point (optional) | Calculate or fetch dew point for leaf wetness estimation |
| FR-06.10 | Data display | Show weather in a compact card/panel with icons |

**Weather Data Schema:**

```json
{
  "location": "Chandigarh, India",
  "current": {
    "temperature": 28.5,
    "humidity": 72,
    "precipitation": 0.0,
    "wind_speed": 12.3,
    "cloud_cover": 45,
    "description": "Partly Cloudy",
    "icon": "partly_cloudy"
  },
  "forecast": [
    {
      "date": "2026-04-16",
      "temp_high": 32,
      "temp_low": 22,
      "humidity": 78,
      "rain_probability": 65,
      "wind_speed": 15,
      "description": "Rain likely"
    }
  ]
}
```

**Acceptance Criteria:**

- [ ] Weather data loads successfully for a valid location
- [ ] All required weather parameters are displayed
- [ ] 3-day forecast is visible
- [ ] System functions even when weather API is unavailable (graceful degradation)
- [ ] Weather panel is visually clear with appropriate icons

---

### FR-07: Disease Spread Risk Forecasting

| Attribute | Specification |
|---|---|
| **ID** | FR-07 |
| **Title** | Weather-Based Disease Spread Risk Forecasting |
| **Priority** | P0 |
| **Description** | The system shall compute a disease spread risk score by correlating current detection severity with weather conditions and forecast. |

**Risk Output Schema:**

```json
{
  "risk_current": "Medium",
  "risk_next_day": "High",
  "risk_3day_trend": "Increasing",
  "risk_score": 0.72,
  "rationale": "Current humidity (72%) combined with 65% rain probability tomorrow creates favorable conditions for fungal disease spread. Detected medium severity infection may worsen.",
  "contributing_factors": [
    {"factor": "Humidity", "value": "72%", "impact": "High"},
    {"factor": "Rain forecast", "value": "65% probability", "impact": "High"},
    {"factor": "Temperature", "value": "28°C", "impact": "Medium"},
    {"factor": "Current severity", "value": "Medium", "impact": "High"}
  ]
}
```

**Rule-Based Risk Logic (MVP):**

See [Section 14](#14-weather-forecasting--risk-engine) for complete rule engine specification.

**Acceptance Criteria:**

- [ ] Risk level (Low/Medium/High) is generated for every scan
- [ ] Risk includes current, next-day, and 3-day trend
- [ ] Plain-language rationale explains why the risk is high or low
- [ ] Contributing factors are listed with their individual impact levels

---

### FR-08: Recommendation Engine

| Attribute | Specification |
|---|---|
| **ID** | FR-08 |
| **Title** | Actionable Recommendation Generation |
| **Priority** | P1 |
| **Description** | The system shall generate clear, farmer-friendly recommendations based on detection results and risk assessment. |

Full specification in [Section 15](#15-recommendation-engine).

**Acceptance Criteria:**

- [ ] Every scan result includes at least one recommendation
- [ ] Recommendations are in plain language (no jargon)
- [ ] Urgency level matches severity + risk combination
- [ ] Recommendations are actionable (specific actions, not vague advice)

---

### FR-09: Results Dashboard

| Attribute | Specification |
|---|---|
| **ID** | FR-09 |
| **Title** | Unified Results Dashboard |
| **Priority** | P0 |
| **Description** | The system shall present all analysis results in a clear, organized dashboard. |

**Dashboard Panels:**

| # | Panel | Content | Position |
|---|---|---|---|
| 1 | **Image Panel** | Original image + Annotated overlay (side-by-side or toggle) | Top-left |
| 2 | **Detection Summary** | Disease label, confidence %, severity level (color-coded badge) | Top-right |
| 3 | **Infection Metrics** | Infection percentage, number of affected zones, area estimate | Below detection |
| 4 | **Weather Panel** | Current conditions + 3-day forecast mini-chart | Middle-left |
| 5 | **Risk Forecast** | Risk gauge (Low/Med/High) + trend indicator + rationale | Middle-right |
| 6 | **Alert Box** | Prominent alert if severity is High AND risk is High | Top (conditionally) |
| 7 | **Recommendations** | 1–3 actionable recommendations with urgency icons | Bottom |
| 8 | **Report Actions** | Download report / Copy summary / New scan button | Footer |

**Acceptance Criteria:**

- [ ] All 8 panels render correctly with real data
- [ ] Results are visible without excessive scrolling (≤ 2 viewport scrolls)
- [ ] Alert box appears only for critical cases (High severity + High risk)
- [ ] Dashboard is responsive and functional on mobile screens
- [ ] User can initiate a new scan from the dashboard

---

### FR-10: Report Generation

| Attribute | Specification |
|---|---|
| **ID** | FR-10 |
| **Title** | Field Scan Report Generation |
| **Priority** | P2 |
| **Description** | The system shall generate a downloadable/copyable summary report for each scan. |

**Report Contents:**

```
═══════════════════════════════════════════════════════════
         FIELD HEALTH SCAN REPORT
═══════════════════════════════════════════════════════════

Scan ID:            SCAN-2026-0415-001
Date & Time:        2026-04-15 14:32:00 IST
Location:           Chandigarh, India
Image:              field_capture_001.jpg

───────────────────────────────────────────────────────────
DETECTION RESULTS
───────────────────────────────────────────────────────────
Crop Status:        DISEASED
Disease Type:       Leaf Blight (suspected)
Confidence:         87.3%
Severity:           MEDIUM
Infected Area:      23.4%
Affected Zones:     3 distinct clusters detected

───────────────────────────────────────────────────────────
WEATHER CONDITIONS
───────────────────────────────────────────────────────────
Temperature:        28.5°C
Humidity:           72%
Precipitation:      0.0 mm (65% rain probability tomorrow)
Wind Speed:         12.3 km/h

───────────────────────────────────────────────────────────
DISEASE SPREAD RISK
───────────────────────────────────────────────────────────
Current Risk:       MEDIUM
Next-Day Risk:      HIGH
3-Day Trend:        INCREASING
Rationale:          High humidity and upcoming rainfall create
                    favorable conditions for fungal disease
                    spread over the next 48 hours.

───────────────────────────────────────────────────────────
RECOMMENDATIONS
───────────────────────────────────────────────────────────
1. [URGENT] Inspect the three flagged zones immediately.
2. Schedule a follow-up drone scan in 24-48 hours.
3. Contact an agronomist for treatment advice.
4. Monitor humidity levels — risk increases above 80%.

═══════════════════════════════════════════════════════════
```

**Export Formats:**

| Format | Priority | Method |
|---|---|---|
| On-screen text | P0 | Rendered in report panel |
| Copy to clipboard | P1 | Copy button for quick sharing |
| PDF download | P2 | Server-generated PDF with images |

**Acceptance Criteria:**

- [ ] Report is generated for every scan
- [ ] Report includes all sections (detection, weather, risk, recommendations)
- [ ] User can copy report text to clipboard
- [ ] Report is human-readable and presentation-ready

---

## 13. AI/ML Requirements

### 13.1 Model Objective

Build or fine-tune an image classification model that can detect crop disease from aerial/drone imagery with spatial localization support (GradCAM/attention maps).

### 13.2 Model Architecture Options

| Approach | Architecture | Complexity | Pro | Con | Recommended For |
|---|---|---|---|---|---|
| **Classification** | ResNet-50 / EfficientNet-B0 | Low | Fast, well-documented, easy to demo | No spatial output natively | MVP (with GradCAM for localization) |
| **Classification + GradCAM** | ResNet-50 + GradCAM | Medium | Good balance of speed and explainability | Heatmap quality varies | **Recommended for Hackathon** |
| **Object Detection** | YOLOv8 / Faster R-CNN | Medium-High | Native bounding boxes | Requires bbox annotations | Enhanced version |
| **Segmentation** | U-Net / DeepLabV3 | High | Pixel-level localization | Requires segmented masks; slower | Future upgrade |

### 13.3 Recommended Hackathon Strategy

```
Priority 1: Binary classification (Healthy vs. Diseased)
           └── Use pre-trained ResNet-50 or EfficientNet-B0
           └── Fine-tune on plant disease dataset
           └── Add GradCAM for heatmap visualization

Priority 2: Multi-class classification (5-6 disease types)
           └── Same architecture, more output classes
           └── Requires dataset with labeled disease types

Priority 3: Patch-level analysis for large images
           └── Tile drone images → classify each patch
           └── Aggregate into field-level heatmap
```

### 13.4 Training Data

| Dataset | Source | Size | Content | License |
|---|---|---|---|---|
| **PlantVillage** | Kaggle / GitHub | ~87,000 images | 38 crop-disease categories, lab conditions | Open |
| **PlantDoc** | GitHub | ~2,500 images | Real-world plant disease images | Open |
| **Rice Disease** | Kaggle | ~5,000 images | Rice-specific diseases (blast, blight, tungro) | Open |
| **FGVC / iNaturalist** | Competition datasets | Varies | Plant species + disease identification | Research |
| **Custom drone samples** | Team-generated | 50–100 images | Aerial field views for demo | Internal |

**Data Split:**

| Split | Percentage | Purpose |
|---|---|---|
| Training | 70% | Model learning |
| Validation | 15% | Hyperparameter tuning |
| Test | 15% | Final evaluation |

**Data Augmentation:**

| Augmentation | Purpose |
|---|---|
| Random horizontal/vertical flip | Orientation invariance |
| Random rotation (±30°) | Angle invariance for drone captures |
| Random crop + resize | Scale invariance |
| Color jitter (brightness, contrast, saturation) | Lighting condition invariance |
| Gaussian noise | Noise robustness |
| Random erasing | Occlusion robustness |

### 13.5 Model Output Specification

```json
{
  "image_id": "img_001",
  "model_version": "v1.0.0",
  "predictions": [
    {
      "label": "Diseased",
      "disease_type": "Leaf Blight",
      "confidence": 0.873,
      "severity": "Medium",
      "infection_ratio": 0.234,
      "heatmap_base64": "data:image/png;base64,iVBOR...",
      "bounding_boxes": [
        {"x": 120, "y": 80, "w": 200, "h": 150, "confidence": 0.91},
        {"x": 340, "y": 220, "w": 180, "h": 120, "confidence": 0.78}
      ]
    }
  ],
  "processing_time_ms": 2340,
  "model_metadata": {
    "architecture": "ResNet-50",
    "input_size": [224, 224],
    "num_classes": 6,
    "training_accuracy": 0.92,
    "threshold": 0.60
  }
}
```

### 13.6 Explainability Requirements

| Method | Description | Implementation |
|---|---|---|
| **GradCAM** | Gradient-weighted Class Activation Maps | Highlight regions that most influenced the prediction |
| **Saliency Maps** | Input gradient visualization | Show which pixels affected output most |
| **Confidence Display** | Show probability for each class | Bar chart or percentage display |
| **Patch Grid** | Color-coded grid for tiled analysis | Green/Yellow/Red per patch |

### 13.7 Performance Expectations

| Metric | Target (Hackathon) | Target (Production) |
|---|---|---|
| **Accuracy** | ≥ 85% | ≥ 92% |
| **Precision** | ≥ 80% | ≥ 90% |
| **Recall** | ≥ 80% | ≥ 90% |
| **F1 Score** | ≥ 0.80 | ≥ 0.90 |
| **Inference Time (CPU)** | ≤ 3 sec | ≤ 1 sec |
| **Inference Time (GPU)** | ≤ 1 sec | ≤ 0.3 sec |
| **Model Size** | ≤ 100 MB | ≤ 50 MB (optimized) |

### 13.8 Model Serving

| Option | Description | Recommended For |
|---|---|---|
| **Direct Python** | Load model in Flask/FastAPI process | Hackathon (simplest) |
| **TorchServe** | PyTorch model serving framework | Production |
| **ONNX Runtime** | Cross-platform optimized inference | Edge deployment |
| **TensorFlow Lite** | Mobile/edge optimized | Mobile app |

---

## 14. Weather Forecasting & Risk Engine

### 14.1 Purpose

The weather module estimates **disease spread potential** by correlating current detection results with environmental conditions known to influence crop disease propagation.

### 14.2 Disease-Weather Correlation Matrix

| Weather Factor | Low Risk Condition | Medium Risk Condition | High Risk Condition |
|---|---|---|---|
| **Humidity** | < 50% | 50–75% | > 75% |
| **Temperature** | < 15°C or > 35°C | 15–20°C or 30–35°C | 20–30°C (optimal for most fungi) |
| **Precipitation** | 0 mm, 0% rain probability | < 5 mm or 30–60% probability | > 5 mm or > 60% probability |
| **Wind Speed** | < 5 km/h | 5–20 km/h | > 20 km/h (spore dispersal) |
| **Leaf Wetness Duration** | < 4 hours | 4–8 hours | > 8 hours |
| **Cloud Cover** | < 30% | 30–70% | > 70% (reduced UV, extended moisture) |

### 14.3 Risk Calculation Algorithm (MVP Rule Engine)

```python
def calculate_risk_score(weather, detection_severity):
    """
    Calculate disease spread risk score (0.0 - 1.0)
    
    Args:
        weather: dict with current weather data
        detection_severity: str - "Healthy" / "Low" / "Medium" / "High"
    
    Returns:
        dict with risk_score, risk_level, rationale, contributing_factors
    """
    
    score = 0.0
    factors = []
    
    # --- Factor 1: Humidity (weight: 0.25) ---
    humidity = weather["humidity"]
    if humidity > 80:
        score += 0.25
        factors.append({"factor": "Humidity", "value": f"{humidity}%", 
                        "impact": "High", "detail": "Very high humidity favors fungal growth"})
    elif humidity > 60:
        score += 0.15
        factors.append({"factor": "Humidity", "value": f"{humidity}%",
                        "impact": "Medium", "detail": "Elevated humidity increases disease risk"})
    elif humidity > 50:
        score += 0.05
        factors.append({"factor": "Humidity", "value": f"{humidity}%",
                        "impact": "Low", "detail": "Moderate humidity — monitor if rising"})
    
    # --- Factor 2: Temperature (weight: 0.20) ---
    temp = weather["temperature"]
    if 20 <= temp <= 30:
        score += 0.20
        factors.append({"factor": "Temperature", "value": f"{temp}°C",
                        "impact": "High", "detail": "Optimal temperature range for fungal pathogens"})
    elif 15 <= temp < 20 or 30 < temp <= 35:
        score += 0.10
        factors.append({"factor": "Temperature", "value": f"{temp}°C",
                        "impact": "Medium", "detail": "Moderate temperature — some pathogens active"})
    else:
        score += 0.0
        factors.append({"factor": "Temperature", "value": f"{temp}°C",
                        "impact": "Low", "detail": "Temperature outside typical pathogen range"})
    
    # --- Factor 3: Precipitation / Rain Forecast (weight: 0.25) ---
    rain_prob = weather.get("rain_probability", 0)
    precipitation = weather.get("precipitation", 0)
    if precipitation > 5 or rain_prob > 70:
        score += 0.25
        factors.append({"factor": "Rainfall", "value": f"{precipitation}mm / {rain_prob}% probability",
                        "impact": "High", "detail": "Rain promotes spore splash and leaf wetness"})
    elif precipitation > 0 or rain_prob > 30:
        score += 0.12
        factors.append({"factor": "Rainfall", "value": f"{precipitation}mm / {rain_prob}% probability",
                        "impact": "Medium", "detail": "Some rainfall expected — increases moisture risk"})
    
    # --- Factor 4: Wind Speed (weight: 0.10) ---
    wind = weather["wind_speed"]
    if wind > 25:
        score += 0.10
        factors.append({"factor": "Wind", "value": f"{wind} km/h",
                        "impact": "High", "detail": "Strong winds can spread disease spores to new areas"})
    elif wind > 10:
        score += 0.05
        factors.append({"factor": "Wind", "value": f"{wind} km/h",
                        "impact": "Medium", "detail": "Moderate winds may assist spore dispersal"})
    
    # --- Factor 5: Current Detection Severity (weight: 0.20) ---
    severity_scores = {"Healthy": 0.0, "Low": 0.08, "Medium": 0.15, "High": 0.20}
    sev_score = severity_scores.get(detection_severity, 0.0)
    score += sev_score
    if sev_score > 0:
        factors.append({"factor": "Current Infection", "value": detection_severity,
                        "impact": "High" if sev_score >= 0.15 else "Medium",
                        "detail": f"Existing {detection_severity.lower()} severity infection is a disease source"})
    
    # --- Determine Risk Level ---
    score = min(score, 1.0)
    if score >= 0.65:
        risk_level = "High"
    elif score >= 0.35:
        risk_level = "Medium"
    else:
        risk_level = "Low"
    
    return {
        "risk_score": round(score, 2),
        "risk_level": risk_level,
        "contributing_factors": factors,
        "rationale": generate_rationale(risk_level, factors)
    }
```

### 14.4 Multi-Day Risk Trend

| Trend | Condition |
|---|---|
| **Increasing** 📈 | Next-day risk > current risk, OR 2+ days of High risk in forecast |
| **Stable** ➡️ | Risk stays at same level across forecast period |
| **Decreasing** 📉 | Next-day risk < current risk, AND drier/cooler weather forecast |

### 14.5 Rationale Template Examples

| Risk Level | Example Rationale |
|---|---|
| **High** | *"High humidity (82%) combined with 75% rain probability tomorrow and warm temperatures (26°C) create ideal conditions for fungal disease spread. Current medium-severity infection detected — immediate attention recommended."* |
| **Medium** | *"Moderate humidity (65%) with some rainfall expected. Temperature (24°C) is within the fungal growth range. Monitor closely over the next 48 hours."* |
| **Low** | *"Dry conditions with low humidity (38%) and no rainfall expected. Current temperatures (34°C) are above the optimal range for most fungal pathogens. Risk of disease spread is low."* |

---

## 15. Recommendation Engine

### 15.1 Recommendation Matrix

The recommendation engine maps the combination of **detection severity** and **forecast risk** to specific actionable advice.

| Detection Severity → | Healthy | Low | Medium | High |
|---|---|---|---|---|
| **Risk: Low** | ✅ No action needed. Continue regular monitoring. | 👀 Monitor affected areas. Re-scan in 7 days. | 🔍 Inspect flagged zones within 3 days. | ⚠️ Inspect immediately. Apply preventive measures. |
| **Risk: Medium** | 🌤️ Conditions favor disease. Increase scan frequency. | 🔍 Inspect within 48 hours. Watch weather closely. | ⚠️ Inspect immediately. Consider preventive treatment. | 🚨 **URGENT**: Treat affected areas. Contact agronomist. |
| **Risk: High** | 🌧️ High-risk weather ahead. Pre-scan before rain. | ⚠️ Inspect within 24 hours. Prepare treatment. | 🚨 **URGENT**: Begin treatment. Schedule daily scans. | 🆘 **CRITICAL**: Emergency treatment needed. Call expert now. |

### 15.2 Recommendation Templates

```json
{
  "recommendations": [
    {
      "priority": 1,
      "urgency": "CRITICAL",
      "icon": "🆘",
      "action": "Begin emergency treatment of the 3 detected infection zones immediately.",
      "detail": "High severity infection combined with favorable weather conditions for disease spread. Delay increases crop loss risk significantly."
    },
    {
      "priority": 2,
      "urgency": "HIGH",
      "icon": "🔍",
      "action": "Schedule a follow-up drone scan within 24 hours.",
      "detail": "Rain is expected tomorrow which may accelerate disease spread. A follow-up scan will help track progression."
    },
    {
      "priority": 3,
      "urgency": "MEDIUM",
      "icon": "👨‍🌾",
      "action": "Contact a local agronomist for disease-specific treatment advice.",
      "detail": "The detected pattern suggests Leaf Blight. A professional assessment will confirm the diagnosis and guide treatment."
    },
    {
      "priority": 4,
      "urgency": "LOW",
      "icon": "📊",
      "action": "Monitor humidity levels — risk increases above 80%.",
      "detail": "Current humidity is 72%. If it rises above 80%, the spread risk will increase from Medium to High."
    }
  ]
}
```

### 15.3 Recommendation Language Rules

| Rule | Example |
|---|---|
| Use simple words | "Check the sick areas" not "Inspect infected loci" |
| Be specific | "Scan again in 48 hours" not "Monitor the situation" |
| Include context | "Rain tomorrow increases risk" not "Risk is elevated" |
| Avoid jargon | "Spread of the disease" not "Pathogen proliferation" |
| Use time references | "within 24 hours", "this week", "before the next rain" |
| One action per recommendation | Don't combine multiple steps into one bullet |

---

## 16. System Features Matrix

| # | Feature Name | Description | Priority | MVP? | Dependencies |
|---|---|---|---|---|---|
| F1 | **Field Upload & Scan** | Upload images, trigger analysis | P0 | ✅ | None |
| F2 | **Disease Hotspot Map** | Annotated overlay showing infected regions | P0 | ✅ | F1, AI Model |
| F3 | **Severity Summary** | Infection percentage + severity badge | P0 | ✅ | F2 |
| F4 | **Weather Risk Panel** | Current weather + forecast risk score | P0 | ✅ | Weather API |
| F5 | **Alert Box** | Critical alert for High severity + High risk | P1 | ✅ | F3, F4 |
| F6 | **Recommendation Panel** | Actionable next-step advice | P1 | ✅ | F3, F4 |
| F7 | **Field Report** | Downloadable scan summary | P2 | ⬜ | F3, F4, F6 |
| F8 | **Image Comparison** | Side-by-side original vs. annotated | P1 | ✅ | F2 |
| F9 | **Forecast Timeline** | 3-day risk trend mini-chart | P2 | ⬜ | F4 |
| F10 | **History Panel** | Previous scan results list | P3 | ⬜ | File storage |

---

## 17. User Stories & Acceptance Criteria

### US-01: Upload Drone Image

> **As a** farmer,
> **I want to** upload drone images of my field,
> **So that** I can check crop health quickly without walking the entire field.

**Acceptance Criteria:**
- Given I am on the upload screen, When I drag an image onto the upload zone, Then the image is uploaded and a thumbnail preview is shown
- Given I upload a non-image file, When the system validates it, Then I see an error message: "Please upload a JPG, JPEG, or PNG image"
- Given I upload a valid image, When upload completes, Then I see an "Analyze" button to start processing

---

### US-02: View Disease Detection Results

> **As a** farmer,
> **I want to** see which parts of my field are infected,
> **So that** I know where to inspect first.

**Acceptance Criteria:**
- Given analysis is complete, When I view the results, Then I see my original image alongside an annotated heatmap overlay
- Given the model detects disease, When the result is displayed, Then infected zones are highlighted in red/orange and healthy zones in green
- Given no disease is detected, When I view results, Then I see a "Healthy" status with a green badge

---

### US-03: Understand Severity

> **As a** farm manager,
> **I want to** see how severe the disease is,
> **So that** I can prioritize which fields need attention first.

**Acceptance Criteria:**
- Given disease is detected, When I view the summary card, Then I see severity level (Low/Medium/High) with color coding
- Given severity is High, When the dashboard loads, Then a prominent alert box appears at the top
- Given the result, When I check metrics, Then infection percentage is displayed as a number with one decimal place

---

### US-04: Weather-Based Forecasting

> **As a** farmer,
> **I want to** see weather-based disease risk predictions,
> **So that** I can prepare for likely disease spread before it happens.

**Acceptance Criteria:**
- Given I provide my location, When analysis completes, Then current weather conditions are displayed
- Given weather data is available, When the risk engine runs, Then I see a risk level (Low/Medium/High) with a rationale
- Given the weather API fails, When I view the dashboard, Then I see a warning: "Weather data unavailable" but detection results still display

---

### US-05: Receive Recommendations

> **As a** farmer,
> **I want to** receive clear, actionable advice,
> **So that** I know exactly what to do next without needing an expert.

**Acceptance Criteria:**
- Given analysis is complete, When I scroll to recommendations, Then I see at least one recommendation in plain language
- Given severity is High and risk is High, When recommendations load, Then the first recommendation is marked "CRITICAL" or "URGENT"
- Given the recommendations, When I read them, Then each one describes a single, specific action

---

### US-06: Demo the System

> **As a** hackathon judge,
> **I want to** see a clear, end-to-end demo,
> **So that** I can evaluate the problem-solution fit and innovation.

**Acceptance Criteria:**
- Given a sample image is uploaded, When the full pipeline runs, Then results appear in ≤ 10 seconds
- Given the demo, When I look at the dashboard, Then I can understand the problem, solution, and output without explanation
- Given the demo, When the presenter walks through it, Then the full flow takes ≤ 5 minutes

---

## 18. UI/UX Design Specification

### 18.1 Design Principles

| Principle | Implementation |
|---|---|
| **Simple** | Maximum 2 scrolls per screen; clear visual hierarchy |
| **Clean** | Generous whitespace; no visual clutter; max 3 font weights |
| **Agriculture-themed** | Green color palette with earth tones; nature-inspired icons |
| **Data-rich but not cluttered** | Use cards, badges, and icons to compress information |
| **Mobile-friendly** | Responsive grid; touch-friendly tap targets (≥ 44px) |
| **Trust-building** | Show confidence levels; explain AI reasoning; use familiar visual patterns |

### 18.2 Color System

| Color | Hex | Usage |
|---|---|---|
| **Primary Green** | `#2D6A4F` | Headers, healthy indicators, primary actions |
| **Secondary Green** | `#52B788` | Success states, healthy badges, accents |
| **Warning Yellow** | `#F9C74F` | Low severity, caution indicators |
| **Alert Orange** | `#F8961E` | Medium severity, elevated risk |
| **Danger Red** | `#E63946` | High severity, critical alerts |
| **Background** | `#F8F9FA` | Page background (light mode) |
| **Card Background** | `#FFFFFF` | Card surfaces |
| **Text Primary** | `#1B4332` | Headings and body text |
| **Text Secondary** | `#6C757D` | Captions, labels, secondary info |
| **Earth Brown** | `#8B6914` | Agricultural accent elements |

### 18.3 Typography

| Element | Font | Size | Weight | Color |
|---|---|---|---|---|
| Page Title | Inter | 28px | 700 (Bold) | `#1B4332` |
| Section Header | Inter | 20px | 600 (Semibold) | `#1B4332` |
| Card Title | Inter | 16px | 600 | `#2D6A4F` |
| Body Text | Inter | 14px | 400 (Regular) | `#343A40` |
| Label / Caption | Inter | 12px | 500 (Medium) | `#6C757D` |
| Badge Text | Inter | 12px | 700 | `#FFFFFF` |
| Metric Value | Roboto Mono | 24px | 700 | Context-dependent |

### 18.4 Screen Specifications

#### Screen 1: Landing / Upload Screen

```
┌──────────────────────────────────────────────────────────┐
│  🌾 CropGuard AI                              [About]    │
│                                                          │
│  ┌────────────────────────────────────────────────────┐   │
│  │                                                    │   │
│  │     AI-Powered Crop Disease Detection              │   │
│  │     & Weather-Based Forecasting                    │   │
│  │                                                    │   │
│  │     Upload drone imagery to detect disease,        │   │
│  │     estimate severity, and forecast risk.          │   │
│  │                                                    │   │
│  └────────────────────────────────────────────────────┘   │
│                                                          │
│  ┌────────────────────────────────────────────────────┐   │
│  │                                                    │   │
│  │     ┌──────────────────────────────────────┐       │   │
│  │     │  📁  Drag & drop images here         │       │   │
│  │     │      or click to browse              │       │   │
│  │     │                                      │       │   │
│  │     │  JPG, PNG — Max 20 MB per image      │       │   │
│  │     └──────────────────────────────────────┘       │   │
│  │                                                    │   │
│  │  Thumbnails: [img1] [img2] [img3] [×remove]        │   │
│  │                                                    │   │
│  └────────────────────────────────────────────────────┘   │
│                                                          │
│  ┌────────────────────────────────────────────────────┐   │
│  │  📍 Location for weather:                          │   │
│  │  [ City name or coordinates          ]  [📍 Auto]  │   │
│  └────────────────────────────────────────────────────┘   │
│                                                          │
│         [ 🔍  Analyze Crop Health ]                      │
│                                                          │
│  ─────────────────────────────────────────────────────   │
│  ℹ️ Demo mode: try our sample images →                    │
│  [Sample 1: Healthy Rice] [Sample 2: Blight] [Sample 3]  │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

#### Screen 2: Analysis / Results Dashboard

```
┌──────────────────────────────────────────────────────────┐
│  🌾 CropGuard AI                    [New Scan] [History] │
│                                                          │
│  ┌────────────────────────────────────────────────────┐   │
│  │ ⚠️ ALERT: High severity infection detected with     │   │
│  │    increasing disease risk. Immediate action needed. │   │
│  └────────────────────────────────────────────────────┘   │
│                                                          │
│  ┌─────────────────────┐  ┌─────────────────────────┐    │
│  │  ORIGINAL IMAGE     │  │  DETECTION OVERLAY      │    │
│  │                     │  │                         │    │
│  │  [field_image.jpg]  │  │  [heatmap_overlay.png]  │    │
│  │                     │  │                         │    │
│  │  640 × 480          │  │  🟢 Healthy  🔴 Infected│    │
│  └─────────────────────┘  └─────────────────────────┘    │
│                                                          │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌───────┐  │
│  │ Status     │ │ Confidence │ │ Severity   │ │ Area  │  │
│  │ 🔴 DISEASED│ │  87.3%     │ │ 🟠 MEDIUM  │ │ 23.4% │  │
│  │            │ │            │ │            │ │       │  │
│  │ Leaf Blight│ │ ██████████░│ │ ████████░░ │ │       │  │
│  └────────────┘ └────────────┘ └────────────┘ └───────┘  │
│                                                          │
│  ┌─────────────────────┐  ┌─────────────────────────┐    │
│  │  🌤️ WEATHER          │  │  📊 RISK FORECAST        │    │
│  │                     │  │                         │    │
│  │  📍 Chandigarh      │  │  Current:  🟠 Medium    │    │
│  │  🌡️ 28.5°C          │  │  Tomorrow: 🔴 High     │    │
│  │  💧 72% humidity     │  │  3-Day:    📈 Increasing│    │
│  │  🌧️ 65% rain prob   │  │                         │    │
│  │  💨 12.3 km/h       │  │  ┌─────────────────┐    │    │
│  │                     │  │  │ Risk Gauge [72%] │    │    │
│  │  3-Day Forecast:    │  │  └─────────────────┘    │    │
│  │  Day1: 🌧️ 32° 78%   │  │                         │    │
│  │  Day2: 🌧️ 30° 80%   │  │  Rationale:             │    │
│  │  Day3: ⛅ 29° 65%   │  │  "High humidity and     │    │
│  │                     │  │  rain forecast increase  │    │
│  │                     │  │  fungal spread risk..."  │    │
│  └─────────────────────┘  └─────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────────┐   │
│  │  💡 RECOMMENDATIONS                                │   │
│  │                                                    │   │
│  │  🆘 1. Begin treatment of the 3 detected zones     │   │
│  │        immediately.                                │   │
│  │  🔍 2. Schedule a follow-up scan in 24 hours.      │   │
│  │  👨‍🌾 3. Contact an agronomist for treatment advice. │   │
│  │  📊 4. Monitor humidity — risk increases above 80%. │   │
│  └────────────────────────────────────────────────────┘   │
│                                                          │
│  [ 📋 Copy Report ] [ 📄 Download PDF ] [ 🔄 New Scan ]  │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### 18.5 Responsive Breakpoints

| Breakpoint | Width | Layout |
|---|---|---|
| **Desktop** | ≥ 1024px | 2-column grid for images and panels |
| **Tablet** | 768–1023px | 2-column with reduced padding |
| **Mobile** | < 768px | Single column; stacked cards; collapsible sections |

### 18.6 Animation & Micro-interactions

| Element | Animation | Duration |
|---|---|---|
| Upload zone on hover | Dashed border pulse + background highlight | 300ms |
| Analysis progress | Skeleton loading + animated progress bar | Variable |
| Severity badge | Fade in + slight scale (1.0 → 1.05 → 1.0) | 400ms |
| Alert box | Slide down from top with attention flash | 500ms |
| Heatmap overlay | Fade in over original image | 600ms |
| Risk gauge | Needle animate from 0 to score | 800ms ease-out |
| Recommendations | Staggered fade-in (100ms delay per item) | 300ms each |

---

## 19. Data Requirements & Data Model

### 19.1 Core Entities

#### Entity: ScanSession

| Field | Type | Description | Required |
|---|---|---|---|
| `scan_id` | UUID | Unique identifier for each scan | ✅ |
| `created_at` | DateTime | Timestamp of scan submission | ✅ |
| `location` | String | User-provided location | ✅ |
| `latitude` | Float | Parsed latitude (if available) | ⬜ |
| `longitude` | Float | Parsed longitude (if available) | ⬜ |
| `status` | Enum | `pending` / `processing` / `complete` / `failed` | ✅ |
| `processing_time_ms` | Integer | Total pipeline duration | ✅ |

#### Entity: ImageInput

| Field | Type | Description | Required |
|---|---|---|---|
| `image_id` | UUID | Unique image identifier | ✅ |
| `scan_id` | UUID (FK) | Parent scan session | ✅ |
| `original_filename` | String | User's original filename | ✅ |
| `file_path` | String | Server storage path | ✅ |
| `file_size_bytes` | Integer | File size | ✅ |
| `width` | Integer | Image width in pixels | ✅ |
| `height` | Integer | Image height in pixels | ✅ |
| `format` | Enum | `jpg` / `jpeg` / `png` | ✅ |

#### Entity: DetectionResult

| Field | Type | Description | Required |
|---|---|---|---|
| `result_id` | UUID | Unique result identifier | ✅ |
| `image_id` | UUID (FK) | Source image | ✅ |
| `label` | String | Predicted class label | ✅ |
| `disease_type` | String | Specific disease if multi-class, else null | ⬜ |
| `confidence` | Float (0–1) | Model confidence score | ✅ |
| `severity` | Enum | `Healthy` / `Low` / `Medium` / `High` | ✅ |
| `infection_ratio` | Float (0–1) | Infected area as proportion | ✅ |
| `infected_zones_count` | Integer | Number of distinct infected clusters | ✅ |
| `heatmap_path` | String | Path to generated heatmap image | ✅ |
| `annotated_image_path` | String | Path to annotated output image | ✅ |

#### Entity: WeatherData

| Field | Type | Description | Required |
|---|---|---|---|
| `weather_id` | UUID | Unique weather data identifier | ✅ |
| `scan_id` | UUID (FK) | Associated scan session | ✅ |
| `location` | String | Resolved location name | ✅ |
| `temperature` | Float | Current temperature (°C) | ✅ |
| `humidity` | Integer | Current humidity (%) | ✅ |
| `precipitation` | Float | Current precipitation (mm) | ✅ |
| `wind_speed` | Float | Wind speed (km/h) | ✅ |
| `cloud_cover` | Integer | Cloud cover (%) | ⬜ |
| `description` | String | Weather description text | ✅ |
| `forecast_json` | JSON | Array of daily forecast objects | ✅ |

#### Entity: RiskAssessment

| Field | Type | Description | Required |
|---|---|---|---|
| `risk_id` | UUID | Unique risk assessment ID | ✅ |
| `scan_id` | UUID (FK) | Associated scan | ✅ |
| `risk_score` | Float (0–1) | Calculated risk score | ✅ |
| `risk_level_current` | Enum | `Low` / `Medium` / `High` | ✅ |
| `risk_level_next_day` | Enum | `Low` / `Medium` / `High` | ✅ |
| `risk_trend_3day` | Enum | `Increasing` / `Stable` / `Decreasing` | ✅ |
| `rationale` | Text | Plain-language risk explanation | ✅ |
| `contributing_factors` | JSON | Array of factor objects | ✅ |
| `recommendations` | JSON | Array of recommendation objects | ✅ |

### 19.2 Entity Relationship Diagram

```
┌──────────────┐     1:N    ┌──────────────┐     1:1    ┌──────────────────┐
│ ScanSession  │ ──────────▶│ ImageInput   │ ──────────▶│ DetectionResult  │
│              │            │              │            │                  │
│ scan_id (PK) │            │ image_id (PK)│            │ result_id (PK)   │
│ created_at   │            │ scan_id (FK) │            │ image_id (FK)    │
│ location     │            │ filename     │            │ label            │
│ status       │            │ file_path    │            │ confidence       │
└──────┬───────┘            └──────────────┘            │ severity         │
       │                                                │ infection_ratio  │
       │  1:1                                           │ heatmap_path     │
       ├──────────▶ ┌──────────────┐                    └──────────────────┘
       │            │ WeatherData  │
       │            │              │
       │            │ weather_id   │
       │            │ scan_id (FK) │
       │            │ temperature  │
       │            │ humidity     │
       │            └──────────────┘
       │  1:1
       └──────────▶ ┌──────────────────┐
                    │ RiskAssessment   │
                    │                  │
                    │ risk_id (PK)     │
                    │ scan_id (FK)     │
                    │ risk_score       │
                    │ recommendations  │
                    └──────────────────┘
```

### 19.3 Storage Strategy (MVP)

For the hackathon MVP, use **file-based storage** (no database):

| Data | Storage | Format |
|---|---|---|
| Uploaded images | `./data/uploads/` | Original files |
| Annotated images | `./data/outputs/` | PNG with overlay |
| Heatmaps | `./data/outputs/` | PNG heatmap |
| Scan results | `./data/results/` | JSON files |
| Reports | `./data/reports/` | Text / PDF |

---

## 20. Data Processing Pipelines

### 20.1 Image Processing Pipeline

```
Input Image
    │
    ▼
[1. Validate] ─── Invalid? ──▶ Error Response
    │
    ▼
[2. Read EXIF] ─── Rotate if needed
    │
    ▼
[3. Convert Color Space] ─── Ensure RGB
    │
    ▼
[4. Check Dimensions]
    │
    ├── > 2000px ──▶ [4a. Tile into patches]
    │                     │
    │                     ▼
    │               [4b. Process each patch]
    │                     │
    ▼                     ▼
[5. Resize to model input] (e.g., 224×224)
    │
    ▼
[6. Normalize pixels] (mean/std or [0,1])
    │
    ▼
[7. Optional: Denoise / CLAHE]
    │
    ▼
[8. Convert to Tensor]
    │
    ▼
Model Input Ready
```

### 20.2 Weather Processing Pipeline

```
User Location Input
    │
    ▼
[1. Parse Location]
    ├── City name ──▶ Geocode to lat/lon
    └── lat/lon ──▶ Use directly
    │
    ▼
[2. Call Weather API]
    │
    ├── Success ──▶ [3. Parse Response]
    │                    │
    │                    ▼
    │               [4. Extract Fields]
    │                    │
    │                    ▼
    │               [5. Calculate Risk]
    │                    │
    │                    ▼
    │               [6. Generate Rationale]
    │
    └── Failure ──▶ [3b. Use fallback/mock data]
                         │
                         ▼
                    [4b. Display warning]
```

---

## 21. API Contract Specification

### 21.1 POST `/api/analyze`

**Description:** Upload image(s) and trigger full analysis pipeline.

**Request:**

```
Content-Type: multipart/form-data

Fields:
  images: File[] (required) — 1-5 image files
  location: String (optional) — City name or "lat,lon"
  crop_type: String (optional) — "rice", "wheat", "corn", etc.
```

**Response (200 OK):**

```json
{
  "scan_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "complete",
  "processing_time_ms": 4230,
  "location": "Chandigarh, India",
  "results": [
    {
      "image_id": "img_001",
      "original_filename": "field_north.jpg",
      "detection": {
        "label": "Diseased",
        "disease_type": "Leaf Blight",
        "confidence": 0.873,
        "severity": "Medium",
        "infection_ratio": 0.234,
        "infected_zones": 3
      },
      "visualizations": {
        "original_url": "/api/images/img_001/original",
        "heatmap_url": "/api/images/img_001/heatmap",
        "annotated_url": "/api/images/img_001/annotated"
      }
    }
  ],
  "weather": {
    "location": "Chandigarh, India",
    "current": {
      "temperature": 28.5,
      "humidity": 72,
      "precipitation": 0.0,
      "wind_speed": 12.3,
      "cloud_cover": 45,
      "description": "Partly Cloudy"
    },
    "forecast": [
      {
        "date": "2026-04-16",
        "temp_high": 32,
        "temp_low": 22,
        "humidity": 78,
        "rain_probability": 65,
        "wind_speed": 15,
        "description": "Rain likely"
      },
      {
        "date": "2026-04-17",
        "temp_high": 30,
        "temp_low": 21,
        "humidity": 80,
        "rain_probability": 70,
        "wind_speed": 10,
        "description": "Thunderstorms"
      },
      {
        "date": "2026-04-18",
        "temp_high": 29,
        "temp_low": 20,
        "humidity": 65,
        "rain_probability": 30,
        "wind_speed": 8,
        "description": "Partly Cloudy"
      }
    ]
  },
  "risk": {
    "risk_score": 0.72,
    "risk_level_current": "Medium",
    "risk_level_next_day": "High",
    "risk_trend_3day": "Increasing",
    "rationale": "High humidity (72%) combined with 65% rain probability tomorrow creates favorable conditions for fungal disease spread. Detected medium severity infection may worsen.",
    "contributing_factors": [
      {"factor": "Humidity", "value": "72%", "impact": "High"},
      {"factor": "Rain forecast", "value": "65% probability", "impact": "High"},
      {"factor": "Temperature", "value": "28.5°C", "impact": "Medium"},
      {"factor": "Current infection", "value": "Medium", "impact": "High"}
    ]
  },
  "recommendations": [
    {
      "priority": 1,
      "urgency": "HIGH",
      "action": "Inspect the 3 detected infection zones within 24 hours.",
      "detail": "Medium severity infection with rising risk requires prompt field inspection."
    },
    {
      "priority": 2,
      "urgency": "MEDIUM",
      "action": "Schedule a follow-up drone scan before expected rain tomorrow.",
      "detail": "Rain may accelerate spread; pre-rain data will help track changes."
    },
    {
      "priority": 3,
      "urgency": "MEDIUM",
      "action": "Contact an agronomist for Leaf Blight treatment options.",
      "detail": "Professional diagnosis can confirm disease type and guide treatment."
    }
  ],
  "report": {
    "summary_text": "Scan completed on 2026-04-15 at 14:32 IST...",
    "download_url": "/api/reports/550e8400/pdf"
  }
}
```

**Error Responses:**

| Code | Condition | Body |
|---|---|---|
| 400 | No images uploaded | `{"error": "No image files provided", "code": "MISSING_IMAGES"}` |
| 400 | Invalid file format | `{"error": "Unsupported format: .bmp. Please use JPG or PNG.", "code": "INVALID_FORMAT"}` |
| 400 | File too large | `{"error": "File exceeds 20 MB limit", "code": "FILE_TOO_LARGE"}` |
| 422 | Corrupted image | `{"error": "Image file is corrupted or unreadable", "code": "CORRUPT_FILE"}` |
| 500 | Model inference error | `{"error": "Analysis failed. Please try again.", "code": "INFERENCE_ERROR"}` |
| 503 | Service overloaded | `{"error": "Service busy. Please retry in a few seconds.", "code": "SERVICE_BUSY"}` |

### 21.2 GET `/api/images/{image_id}/{type}`

**Description:** Retrieve processed images (original, heatmap, annotated).

| Parameter | Values |
|---|---|
| `type` | `original`, `heatmap`, `annotated` |

**Response:** Image file (PNG/JPEG) with appropriate Content-Type header.

### 21.3 GET `/api/reports/{scan_id}/pdf`

**Description:** Download PDF report for a scan session.

**Response:** PDF file with Content-Disposition: attachment.

### 21.4 GET `/api/health`

**Description:** System health check endpoint.

**Response (200 OK):**

```json
{
  "status": "healthy",
  "model_loaded": true,
  "weather_api": "connected",
  "uptime_seconds": 3600,
  "version": "1.0.0"
}
```

---

## 22. Technology Stack

### 22.1 Recommended Stack (Hackathon)

| Layer | Technology | Rationale |
|---|---|---|
| **Frontend** | React 18+ with Vite | Fast dev server; component-based; rich ecosystem |
| **Styling** | Vanilla CSS (with CSS variables) | Full control; no build complexity; great for custom design |
| **Charts** | Chart.js or Recharts | Simple, responsive charts for forecast timeline |
| **Backend** | FastAPI (Python) | Async, fast; auto-generated API docs; Python ecosystem for ML |
| **ML Framework** | PyTorch | Most popular for research; GradCAM support |
| **Image Processing** | OpenCV + Pillow | Industry standard; excellent Python bindings |
| **Weather API** | OpenWeatherMap (free tier) or WeatherAPI.com | Free, reliable, well-documented |
| **Model Visualization** | pytorch-grad-cam | Ready-made GradCAM implementation |
| **HTTP Client** | httpx (async) | Async HTTP for weather API calls |
| **Package Manager** | npm (frontend) + pip/poetry (backend) | Standard tooling |
| **Deployment** | Local dev server (demo) | Simplest for hackathon |

### 22.2 Alternative Stacks

| Alternative | When to Use |
|---|---|
| **Flask** instead of FastAPI | Team more familiar with Flask |
| **TensorFlow/Keras** instead of PyTorch | Model already trained in TF |
| **Vanilla HTML/JS** instead of React | Fastest minimum setup; no build step |
| **Streamlit** instead of React + FastAPI | Quickest full-stack prototype (Python only) |
| **Next.js** instead of Vite + React | Need SSR or file-based routing |

### 22.3 Development Tools

| Tool | Purpose |
|---|---|
| **VS Code** | Primary IDE |
| **Git** | Version control |
| **Postman / Thunder Client** | API testing |
| **Jupyter Notebook** | Model development and experimentation |
| **Docker** (optional) | Containerized deployment |

---

## 23. Non-Functional Requirements

### 23.1 Performance

| Metric | Target (Hackathon) | Target (Production) |
|---|---|---|
| Page load time | < 3 seconds | < 1.5 seconds |
| Image upload time (10 MB) | < 5 seconds | < 3 seconds |
| Full pipeline (upload → dashboard) | < 10 seconds | < 5 seconds |
| AI inference per image (CPU) | < 3 seconds | < 1 second |
| Weather API response | < 2 seconds | < 1 second |
| Concurrent users supported | 1–5 (demo) | 100+ |

### 23.2 Reliability

| Requirement | Specification |
|---|---|
| Weather API fallback | If weather API fails, display cached/mock data with warning; detection results still show |
| Low-confidence warning | If model confidence < 0.60, show "Uncertain" label with manual inspection recommendation |
| Graceful error handling | No raw error traces shown to user; all errors have user-friendly messages |
| Component independence | Each pipeline stage can fail independently without crashing the entire system |

### 23.3 Usability

| Requirement | Specification |
|---|---|
| Learning curve | Zero training needed; self-explanatory interface |
| Language level | 8th-grade reading level; no technical jargon |
| Color accessibility | Color coding supplemented with text labels and icons (colorblind-friendly) |
| Touch targets | ≥ 44px minimum tap target on mobile |
| Loading states | Skeleton screens or progress indicators for all async operations |

### 23.4 Scalability

| Dimension | Current (MVP) | Future |
|---|---|---|
| Users | 1–5 concurrent | 100+ concurrent |
| Images per scan | 1–5 | 50+ |
| Crop types | 1–2 | 15+ |
| Disease classes | 2–6 | 30+ |
| History | Session-only | Persistent database |

### 23.5 Maintainability

| Requirement | Specification |
|---|---|
| Modular code | Each pipeline component in its own module/file |
| Configuration | Environment variables for API keys, model paths, thresholds |
| Model swapability | Model loaded from configurable path; architecture-agnostic inference wrapper |
| Documentation | README with setup, usage, and architecture overview |

---

## 24. Error Handling & Edge Cases

### 24.1 Image-Related Errors

| Error Case | Detection Method | User Message | System Action |
|---|---|---|---|
| Empty file | File size = 0 bytes | "The uploaded file is empty. Please select a valid image." | Reject; return 400 |
| Corrupted file | Pillow/OpenCV can't decode | "This image file appears to be damaged. Please try a different file." | Reject; return 422 |
| Unsupported format | Extension check + magic byte validation | "Unsupported format. Please upload JPG, JPEG, or PNG images." | Reject; return 400 |
| Very low quality | Resolution < 100×100 or high noise ratio | "Image quality is too low for reliable analysis. Please upload a higher-resolution image." | Warn; attempt analysis with disclaimer |
| Extremely large file | Size > 20 MB | "File size exceeds the 20 MB limit. Please compress or crop the image." | Reject; return 400 |
| Very large dimensions | > 10000×10000 pixels | "Image dimensions are too large. Maximum supported: 10000×10000 pixels." | Reject; return 400 |
| No crop visible | Model confidence < threshold for all classes | "No recognizable crop area detected in this image. Please upload a field image." | Return result with warning |

### 24.2 Weather-Related Errors

| Error Case | Detection | User Message | System Action |
|---|---|---|---|
| Invalid location | Geocoding returns no results | "Location not found. Please check the spelling or use coordinates." | Show detection results; skip weather |
| API timeout | Response > 5 seconds | "Weather data is temporarily unavailable. Showing detection results only." | Use mock/cached data with disclaimer |
| Missing forecast fields | API returns incomplete data | "Some weather forecast data is unavailable." | Show available fields; hide missing |
| Rate limit exceeded | API returns 429 | "Weather service temporarily unavailable. Try again in a moment." | Retry with exponential backoff (max 3 retries) |
| Network failure | Connection refused/timeout | "Unable to connect to weather service. Showing analysis without weather data." | Full graceful degradation |

### 24.3 Model-Related Errors

| Error Case | Detection | User Message | System Action |
|---|---|---|---|
| Low confidence | Best prediction < 0.60 | "Analysis uncertain (confidence: XX%). Manual field inspection recommended." | Show result with warning badge |
| Model not loaded | Model file missing or corrupt | "Analysis service is not available. Please contact support." | Return 503; log error |
| All classes equal | Near-uniform probability distribution | "Unable to determine crop health status. Image may not contain analyzable crop data." | Show warning with manual inspection advice |
| Inference crash | Exception during forward pass | "An error occurred during analysis. Please try again with a different image." | Return 500; log stack trace |

---

## 25. Security & Privacy

### 25.1 Security Requirements (MVP)

| Requirement | Implementation |
|---|---|
| Input validation | Validate all inputs server-side (file type, size, location format) |
| File upload safety | Check magic bytes (not just extension); reject executable content |
| No SQL injection | File-based storage in MVP; no database queries |
| API key protection | Weather API keys stored in environment variables, not in code |
| CORS configuration | Restrict to frontend origin in production |
| Rate limiting | Basic rate limiting (10 requests/minute per IP) for demo |

### 25.2 Privacy Considerations

| Consideration | Approach |
|---|---|
| Uploaded images | Stored temporarily; deleted after session (or configurable retention) |
| Location data | Used only for weather API call; not stored persistently in MVP |
| No user accounts | MVP does not collect personal information |
| No tracking | No analytics or telemetry in hackathon version |

---

## 26. Risk Assessment & Mitigation

| # | Risk | Probability | Impact | Severity | Mitigation Strategy |
|---|---|---|---|---|---|
| R1 | Limited dataset quality leads to poor model performance | Medium | High | **High** | Use mix of PlantVillage + PlantDoc + custom samples; augment heavily; set honest confidence thresholds |
| R2 | Drone images are harder to analyze than lab images | High | Medium | **High** | Split large images into patches; train with varied scales; use aerial-view augmentations |
| R3 | Weather forecasting logic is too simplistic | Medium | Low | **Medium** | Present as "risk estimation" not "prediction"; show contributing factors; be transparent |
| R4 | Hackathon time constraints | High | High | **Critical** | Prioritize demo flow over feature completeness; use phased build plan; have fallback demos ready |
| R5 | Weather API unavailability during demo | Low | Medium | **Medium** | Cache sample weather data; implement offline fallback with realistic mock data |
| R6 | Model takes too long for live demo | Low | High | **Medium** | Pre-process sample images; use smaller model (EfficientNet-B0); pre-cache results as backup |
| R7 | Frontend-backend integration issues | Medium | Medium | **Medium** | Define API contracts early; use mock API during frontend development |
| R8 | Team member unavailability | Low | High | **Medium** | Document everything; modular architecture allows independent work; backup knowledge transfer |

### 26.1 Contingency Plans

| Scenario | Contingency |
|---|---|
| Model not ready in time | Use a pre-trained model as-is (even with lower accuracy); focus on pipeline and presentation |
| Weather API fails during demo | Switch to cached/mock data seamlessly; mention it's a backup mode |
| Frontend not polished | Use Streamlit for rapid UI; it's less pretty but fully functional |
| Full demo crashes | Have pre-recorded video as backup; have static screenshots ready |

---

## 27. Success Metrics & KPIs

### 27.1 Hackathon Success Criteria

| Metric | Target | Measurement |
|---|---|---|
| **Demo completeness** | Full pipeline demonstrated end-to-end | All 6 dashboard panels visible |
| **Demo time** | ≤ 5 minutes | Timed run |
| **Visual quality** | Professional, polished output | Judge feedback |
| **Problem-solution clarity** | Judges understand value in < 30 seconds | Opening narrative effectiveness |
| **AI accuracy** | ≥ 85% on demo images | Correct predictions on demo set |
| **Weather integration** | Weather data displayed with risk forecast | Functional weather panel |
| **Pipeline speed** | Upload → Result in ≤ 10 seconds | Timed during demo |

### 27.2 Technical KPIs

| KPI | Target | Formula |
|---|---|---|
| Model accuracy | ≥ 85% | (True Positives + True Negatives) / Total |
| Prediction confidence | ≥ 0.75 average | Mean confidence across test images |
| Infected area accuracy | Within ±10% of ground truth | |Predicted % − Actual %| |
| Response time (P95) | ≤ 10 seconds | 95th percentile of full pipeline duration |
| Error rate | < 5% | Failed requests / Total requests |

### 27.3 User Experience KPIs (Post-Hackathon)

| KPI | Target | Measurement Method |
|---|---|---|
| Task completion rate | ≥ 90% | User can complete upload → view results without help |
| Time to insight | ≤ 15 seconds | Time from upload to understanding result |
| Recommendation clarity | ≥ 4/5 rating | User survey: "Were recommendations clear and actionable?" |
| Trust rating | ≥ 3.5/5 | User survey: "How much do you trust the AI's analysis?" |

---

## 28. MVP Build Plan & Phased Roadmap

### Phase 1: Foundation (Day 1 — Hours 1–8)

| Task | Description | Owner | Duration | Deliverable |
|---|---|---|---|---|
| 1.1 | Project setup (frontend + backend repos) | Dev Lead | 1 hour | Boilerplate running |
| 1.2 | Image upload UI (drag-drop + preview) | Frontend | 2 hours | Working upload screen |
| 1.3 | Image upload API endpoint | Backend | 1 hour | POST /api/analyze stub |
| 1.4 | Image preprocessing pipeline | ML/Backend | 2 hours | Resize + normalize utility |
| 1.5 | Disease detection model selection + fine-tuning | ML | 3 hours | Trained model checkpoint |
| 1.6 | Model inference integration | ML/Backend | 2 hours | Working prediction endpoint |
| 1.7 | Basic annotated output (heatmap overlay) | ML | 2 hours | GradCAM heatmap generation |

**Phase 1 Deliverable:** User uploads image → gets disease/healthy prediction with heatmap overlay.

### Phase 2: Intelligence (Day 1–2 — Hours 8–16)

| Task | Description | Owner | Duration | Deliverable |
|---|---|---|---|---|
| 2.1 | Severity estimation logic | Backend | 1 hour | Severity calculator |
| 2.2 | Weather API integration | Backend | 2 hours | Weather data fetching |
| 2.3 | Risk calculation engine | Backend | 2 hours | Rule-based risk scoring |
| 2.4 | Risk rationale generator | Backend | 1 hour | Plain-language explanations |
| 2.5 | Recommendation engine | Backend | 2 hours | Severity × Risk → advice |
| 2.6 | Combined API response assembly | Backend | 1 hour | Full JSON response |
| 2.7 | Dashboard layout and panels | Frontend | 3 hours | All 8 panels coded |
| 2.8 | Weather fallback / mock data | Backend | 1 hour | Offline resilience |

**Phase 2 Deliverable:** Full pipeline working — upload → detection + severity + weather + risk + recommendations.

### Phase 3: Polish (Day 2 — Hours 16–24)

| Task | Description | Owner | Duration | Deliverable |
|---|---|---|---|---|
| 3.1 | Dashboard visual polish | Frontend | 3 hours | Production-quality UI |
| 3.2 | Responsive design (mobile) | Frontend | 2 hours | Mobile-friendly layout |
| 3.3 | Animations and micro-interactions | Frontend | 1 hour | Polished transitions |
| 3.4 | Report generation | Backend + Frontend | 2 hours | Copy/download report |
| 3.5 | Sample images + demo data prep | All | 1 hour | Curated demo datasets |
| 3.6 | End-to-end testing | All | 2 hours | Bug fixes |
| 3.7 | Demo script rehearsal | All | 1 hour | Confident presentation |
| 3.8 | Presentation slide deck | All | 2 hours | Clean pitch deck |

**Phase 3 Deliverable:** Polished, demo-ready application with presentation materials.

### Gantt Chart (Simplified)

```
Hours:  0    2    4    6    8   10   12   14   16   18   20   22   24

Phase 1 ████████████████████████
        [Setup][Upload UI][Preproc][Model Train ][Inference][Heatmap]

Phase 2                         ████████████████████████
        [Severity][Weather API][Risk Engine][Recs][Dashboard][Fallback]

Phase 3                                                 ████████████████
        [UI Polish ][Responsive][Anim][Report][Test][Demo][Slides]
```

---

## 29. Testing Strategy

### 29.1 Testing Levels

| Level | Scope | Tools | Coverage Target |
|---|---|---|---|
| **Unit Tests** | Individual functions (preprocessing, risk calc, etc.) | pytest | 70% of core logic |
| **Integration Tests** | API endpoints with mock data | pytest + httpx/TestClient | All endpoints |
| **Model Tests** | Prediction accuracy on test split | Custom evaluation script | ≥ 85% accuracy |
| **UI Tests** | Critical user flows | Manual (hackathon) / Playwright (future) | All screens render |
| **End-to-End** | Full pipeline: upload → dashboard | Manual smoke test | All demo scenarios |

### 29.2 Test Cases

| # | Test Case | Type | Expected Result |
|---|---|---|---|
| T01 | Upload valid JPG image | Integration | 200 response with detection results |
| T02 | Upload invalid file (.pdf) | Integration | 400 response with format error |
| T03 | Upload oversized file (25 MB) | Integration | 400 response with size error |
| T04 | Healthy crop image | Model | "Healthy" label with confidence ≥ 0.60 |
| T05 | Diseased crop image | Model | "Diseased" label with confidence ≥ 0.60 |
| T06 | Weather fetch for valid city | Integration | Weather data returned |
| T07 | Weather fetch for invalid city | Integration | Graceful fallback with warning |
| T08 | High humidity + rain → risk calculation | Unit | Risk level = "High" |
| T09 | Dry + hot weather → risk calculation | Unit | Risk level = "Low" |
| T10 | High severity + High risk → recommendations | Unit | First recommendation is "URGENT" or "CRITICAL" |
| T11 | Full pipeline with sample image | E2E | All dashboard panels populated |
| T12 | Full pipeline with weather API offline | E2E | Detection shows; weather shows fallback warning |

### 29.3 Demo Validation Checklist

- [ ] Sample healthy image → Green "Healthy" result
- [ ] Sample diseased image → Red "Diseased" result with heatmap
- [ ] Heatmap overlay is visible and meaningful
- [ ] Severity badge shows correct level
- [ ] Weather panel loads with current conditions
- [ ] 3-day forecast is visible
- [ ] Risk level and rationale are displayed
- [ ] Alert box appears for high-severity + high-risk case
- [ ] Recommendations are present and readable
- [ ] Report can be copied to clipboard
- [ ] Full flow completes in ≤ 10 seconds
- [ ] Application works on mobile screen

---

## 30. Deployment & Infrastructure

### 30.1 Hackathon Deployment

| Component | Method | Details |
|---|---|---|
| **Frontend** | Vite dev server | `npm run dev` on localhost:5173 |
| **Backend** | Uvicorn (FastAPI) | `uvicorn main:app --port 8000` on localhost:8000 |
| **ML Model** | Local file | `./models/crop_disease_v1.pth` loaded on startup |
| **Weather API** | Remote | HTTPS call to OpenWeatherMap |
| **Demo Machine** | Laptop | Team member's laptop with Python 3.10+ and Node 18+ |

### 30.2 Environment Variables

```env
# Backend Configuration
MODEL_PATH=./models/crop_disease_v1.pth
MODEL_INPUT_SIZE=224
CONFIDENCE_THRESHOLD=0.60

# Weather API
WEATHER_API_KEY=your_api_key_here
WEATHER_API_BASE_URL=https://api.openweathermap.org/data/2.5
WEATHER_FALLBACK_ENABLED=true

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=true
CORS_ORIGINS=http://localhost:5173

# Upload
MAX_FILE_SIZE_MB=20
MAX_BATCH_SIZE=5
UPLOAD_DIR=./data/uploads
OUTPUT_DIR=./data/outputs
```

### 30.3 Production Deployment (Future)

| Service | Platform | Rationale |
|---|---|---|
| Frontend | Vercel / Netlify | Free tier; CDN; auto-deploy from Git |
| Backend API | Railway / Render / AWS Lambda | Easy Python hosting; auto-scaling |
| ML Model | AWS SageMaker / Replicate | GPU inference; model versioning |
| Storage | AWS S3 / Cloudflare R2 | Scalable object storage for images |
| Database | PostgreSQL (Supabase/Neon) | Persistent scan history |
| Monitoring | Sentry + Datadog | Error tracking + performance |

---

## 31. Future Scope & Growth Path

### Short-Term (Post-Hackathon, 1–3 months)

| Feature | Description | Impact |
|---|---|---|
| User accounts | Registration, login, scan history | Enables returning users |
| Multi-crop support | Model trained on rice, wheat, corn, soybean | Broader user base |
| Disease database | Information pages per disease type | Educational value |
| Mobile app | React Native wrapper | Field-ready access |
| Notification alerts | Push notifications for high-risk forecasts | Proactive prevention |

### Medium-Term (3–6 months)

| Feature | Description | Impact |
|---|---|---|
| GPS-based field mapping | Map scan results to GPS coordinates | Spatial intelligence |
| Historical analytics | Track disease patterns over time per field | Trend analysis |
| ML-based forecasting | Replace rule engine with trained time-series model | Higher accuracy |
| IoT sensor integration | Soil moisture, leaf wetness, micro-climate data | Richer input data |
| Multi-language | Hindi, Tamil, Telugu, Marathi support | Rural accessibility |

### Long-Term (6–12 months)

| Feature | Description | Impact |
|---|---|---|
| Real-time drone feed | Live video analysis from drone cameras | Continuous monitoring |
| Satellite + drone fusion | Combine satellite imagery (low-res, wide area) with drone (high-res, local) | Multi-scale intelligence |
| Autonomous alerting | Automatic daily scans with anomaly detection | Zero human intervention |
| Farm management integration | Connect with existing farm ERP systems | Enterprise adoption |
| Marketplace | Connect farmers with agronomists and input suppliers | Revenue model |
| Edge AI | On-device inference for offline use | Rural connectivity |

---

## 32. Hackathon Strategy & Demo Script

### 32.1 Presentation Narrative (5 minutes)

```
[Slide 1] THE PROBLEM (30 seconds)
"Every year, $220 billion worth of crops are lost to disease worldwide.
By the time a farmer spots disease on the ground, it's already too late.
What if AI could catch it from the air — before it spreads?"

[Slide 2] THE SOLUTION (30 seconds)
"CropGuard AI combines drone imagery with weather intelligence to detect
crop disease early, estimate severity, predict spread risk, and tell
farmers exactly what to do — in plain language they trust."

[Slide 3] LIVE DEMO (3 minutes)
→ Upload a drone image of a diseased field
→ Show the AI analysis running
→ Reveal the heatmap overlay (audience moment)
→ Point out severity badge and infection percentage
→ Show weather panel and risk forecast
→ Read the recommendations aloud
→ Show a second image (healthy) for contrast
→ Copy the report

[Slide 4] TECHNOLOGY (30 seconds)
"We use ResNet-50 with GradCAM for explainable disease detection,
OpenWeatherMap for real-time weather, and a rule-based risk engine
that correlates environmental conditions with disease spread patterns."

[Slide 5] IMPACT & FUTURE (30 seconds)
"With early detection and weather-aware forecasting, farmers can
reduce crop loss by up to 40%. Our roadmap: GPS mapping, real-time
drone feeds, mobile app, and ML-based forecasting."
```

### 32.2 Demo Pre-flight Checklist

- [ ] Backend server running (`uvicorn` or `python main.py`)
- [ ] Frontend dev server running (`npm run dev`)
- [ ] Model checkpoint loaded (check startup logs)
- [ ] Weather API key configured and tested
- [ ] 3 sample images prepared (healthy, mild disease, severe disease)
- [ ] Internet connection tested (for weather API)
- [ ] Fallback cached weather data ready (in case of network issues)
- [ ] Browser zoom at 100%, dark mode off, full screen ready
- [ ] Pre-recorded video backup available
- [ ] Presentation slides loaded

### 32.3 Demo Sample Images Required

| # | Image | Expected Result | Purpose |
|---|---|---|---|
| 1 | Healthy rice/wheat field (aerial view) | "Healthy" — green heatmap | Show the system works for healthy crops |
| 2 | Moderately diseased field patch | "Diseased" — Medium severity | Core demo: show detection + localization |
| 3 | Severely infected field | "Diseased" — High severity | Trigger alert box + critical recommendations |
| 4 | Close-up leaf with blight | "Diseased" — specific type | Show multi-class capability (if supported) |
| 5 | Non-crop image (building, road) | Warning / low confidence | Show the system handles edge cases gracefully |

---

## 33. Deliverables Checklist

### Code Deliverables

- [ ] Backend API server (FastAPI/Flask)
- [ ] Image preprocessing module
- [ ] AI model inference wrapper
- [ ] GradCAM heatmap generator
- [ ] Weather service module
- [ ] Risk calculation engine
- [ ] Recommendation engine
- [ ] Report generator
- [ ] Frontend application (React/HTML)
- [ ] Dashboard with all panels

### Model Deliverables

- [ ] Trained model checkpoint (`.pth` / `.h5` / `.onnx`)
- [ ] Training script / notebook
- [ ] Evaluation results (accuracy, confusion matrix, sample predictions)

### Documentation Deliverables

- [ ] This PRD document
- [ ] README with setup and usage instructions
- [ ] API documentation (auto-generated via FastAPI docs if applicable)
- [ ] Architecture diagram

### Presentation Deliverables

- [ ] Slide deck (5–7 slides)
- [ ] Demo script (rehearsed)
- [ ] Pre-recorded demo video (backup)
- [ ] Sample images for demo

---

## 34. Open Questions & Decision Log

### Active Open Questions

| # | Question | Options | Impact | Decision | Status |
|---|---|---|---|---|---|
| OQ1 | Which crop types to support in demo? | Rice only / Rice + Wheat / Multiple | Model training scope | — | ⬜ Open |
| OQ2 | Disease output: binary or multi-class? | Binary (simpler) / Multi-class (impressive) | Model complexity | — | ⬜ Open |
| OQ3 | Localization method: heatmap or bounding boxes? | GradCAM heatmap / YOLO bounding boxes | Visual impact | Heatmap (recommended) | ⬜ Open |
| OQ4 | Which weather API? | OpenWeatherMap / WeatherAPI / Visual Crossing | Cost, features | OpenWeatherMap (recommended) | ⬜ Open |
| OQ5 | Web-based or desktop prototype? | Web app (React) / Streamlit / Electron | Development time | Web app (recommended) | ⬜ Open |
| OQ6 | Model architecture? | ResNet-50 / EfficientNet-B0 / MobileNetV3 | Accuracy vs. speed | ResNet-50 (recommended) | ⬜ Open |
| OQ7 | Sample drone images source? | PlantVillage / custom drone shots / synthetic | Data quality | PlantVillage + custom (recommended) | ⬜ Open |

### Decision Log

| Date | Decision | Rationale | Decided By |
|---|---|---|---|
| — | — | — | — |

---

## 35. Glossary

| Term | Definition |
|---|---|
| **CAM** | Class Activation Map — visualization showing which image regions contribute most to a prediction |
| **CLAHE** | Contrast Limited Adaptive Histogram Equalization — image enhancement technique |
| **GradCAM** | Gradient-weighted Class Activation Mapping — technique for visual explanations of CNN predictions |
| **Heatmap** | Color-coded overlay showing disease probability intensity across an image |
| **Inference** | Running a trained model on new data to produce predictions |
| **IoT** | Internet of Things — connected sensors and devices |
| **Leaf Wetness** | Duration that leaf surfaces remain wet, a key factor in fungal infection |
| **NDVI** | Normalized Difference Vegetation Index — measure of vegetation health from multispectral imagery |
| **Patch** | A small region of a larger image, analyzed independently |
| **Precision Agriculture** | Farming management strategy using technology for site-specific crop management |
| **Severity** | Estimated level of disease impact (Healthy / Low / Medium / High) |
| **Tiling** | Splitting a large image into smaller overlapping patches for analysis |
| **Transfer Learning** | Using a model pre-trained on one task (ImageNet) and fine-tuning it for another (crop disease) |

---

## 36. Appendices

### Appendix A: Weather API Configuration (OpenWeatherMap)

**Free Tier Limits:**
- 60 calls/minute
- Current weather + 5-day/3-hour forecast
- No historical data

**API Endpoints:**

```
Current Weather:
GET https://api.openweathermap.org/data/2.5/weather?q={city}&appid={key}&units=metric

5-Day Forecast:
GET https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={key}&units=metric
```

### Appendix B: Model Training Configuration (Suggested)

```yaml
model:
  architecture: resnet50
  pretrained: imagenet
  num_classes: 6  # healthy + 5 disease types
  final_layer: fc
  dropout: 0.3

training:
  epochs: 30
  batch_size: 32
  learning_rate: 0.001
  scheduler: cosine_annealing
  optimizer: adam
  weight_decay: 0.0001
  
  augmentation:
    horizontal_flip: true
    vertical_flip: true
    rotation: 30
    color_jitter: [0.2, 0.2, 0.2, 0.1]
    random_erasing: 0.1
    normalize:
      mean: [0.485, 0.456, 0.406]
      std: [0.229, 0.224, 0.225]

evaluation:
  metrics: [accuracy, precision, recall, f1, confusion_matrix]
  threshold: 0.60
```

### Appendix C: Folder Structure (Recommended)

```
crop-disease-detector/
├── README.md
├── .env
├── .gitignore
│
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── components/
│   │   │   ├── UploadScreen.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ImagePanel.jsx
│   │   │   ├── DetectionSummary.jsx
│   │   │   ├── WeatherPanel.jsx
│   │   │   ├── RiskForecast.jsx
│   │   │   ├── AlertBox.jsx
│   │   │   ├── Recommendations.jsx
│   │   │   ├── ReportActions.jsx
│   │   │   └── common/
│   │   │       ├── Badge.jsx
│   │   │       ├── Card.jsx
│   │   │       ├── ProgressBar.jsx
│   │   │       └── Spinner.jsx
│   │   └── utils/
│   │       └── api.js
│   └── public/
│       └── assets/
│
├── backend/
│   ├── requirements.txt
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   ├── routes.py
│   │   └── schemas.py
│   ├── services/
│   │   ├── image_preprocessor.py
│   │   ├── disease_detector.py
│   │   ├── weather_service.py
│   │   ├── risk_calculator.py
│   │   ├── recommendation_engine.py
│   │   └── report_generator.py
│   ├── models/
│   │   └── crop_disease_v1.pth
│   └── utils/
│       ├── heatmap.py
│       └── validators.py
│
├── ml/
│   ├── train.py
│   ├── evaluate.py
│   ├── dataset.py
│   └── notebooks/
│       └── model_development.ipynb
│
├── data/
│   ├── uploads/
│   ├── outputs/
│   ├── results/
│   ├── reports/
│   └── samples/
│       ├── healthy_field_01.jpg
│       ├── diseased_field_01.jpg
│       └── severe_infection_01.jpg
│
├── tests/
│   ├── test_preprocessor.py
│   ├── test_detector.py
│   ├── test_weather.py
│   ├── test_risk.py
│   ├── test_recommendations.py
│   └── test_api.py
│
└── docs/
    ├── PRD_Detailed.md
    ├── architecture.md
    └── slides/
```

### Appendix D: Disease-Specific Knowledge Base

| Disease | Favorable Conditions | Visual Symptoms | Common Crops |
|---|---|---|---|
| **Bacterial Blight** | Warm (25–34°C), humid, rainy | Water-soaked lesions, yellowing leaf tips | Rice, cotton |
| **Leaf Blast** | 20–25°C, high humidity (>90%), overcast | Diamond-shaped lesions with gray centers | Rice |
| **Rust** | 15–25°C, moderate humidity, light rain | Orange-brown pustules on leaf surfaces | Wheat, barley |
| **Leaf Spot** | Warm, wet, poor air circulation | Brown/black circular spots with concentric rings | Multiple crops |
| **Downy Mildew** | Cool nights, warm days, high humidity | Yellow patches on upper leaf; white fuzz below | Grapes, cucurbits |
| **Powdery Mildew** | Warm, dry days; cool, humid nights | White powdery coating on leaves | Wheat, grapes |

---

*End of Document*

**Document Status:** Complete — Awaiting team review and decision on open questions before implementation begins.

# SipSense

**AI-Powered Coffee Shop Customer Feedback Intelligence & Decision-Support Platform**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML%20Pipeline-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![SQLite](https://img.shields.io/badge/SQLite-SQLAlchemy-003B57?logo=sqlite&logoColor=white)](https://www.sqlalchemy.org/)

---

## Overview

**SipSense** is a full-stack web application that bridges customer experience and operational decision-making for coffee shops. Instead of leaving customer comments unread in a raw inbox, SipSense automatically transforms short, unstructured feedback notes into:

1. **Predicted 1–5 Star Sentiment Ratings** via a trained scikit-learn NLP pipeline.
2. **Operational Domain Classification** (`Product`, `Service`, `Ambiance`, `Value`, or `Manual Review`) using a weighted keyword reasoning engine.
3. **Actionable Management Recommendations** pulled from a structured 75-playbook knowledge base mapped to severity and business domain.

Business owners review everything in an authenticated **Owner Analytics Dashboard** featuring KPI summaries, a rating distribution breakdown, real-time search/sorting, and priority-coded action cards.

---

## Screenshots

### Owner Analytics Dashboard
![SipSense Owner Analytics Dashboard](screenshots/dashboard.png)

### Customer Feedback Portal & Admin Login
| Customer Feedback Form | Owner Login |
| :---: | :---: |
| ![SipSense Customer Feedback Form](screenshots/customer-form.png) | ![SipSense Owner Login](screenshots/login.png) |

---

## Key Features

### Customer Feedback Portal
- **Frictionless Submission Form (`/`)**: Clean, mobile-friendly interface with a 280-character live counter, visual progress bar, and threshold warnings.
- **Asynchronous API Integration**: Submits feedback via `POST /api/feedback` using the Fetch API with client-side validation, loading states, and graceful error handling.

### Hybrid AI Reasoning Engine
- **NLP Rating Prediction**: Runs raw customer text through a serialized `scikit-learn` pipeline (`TfidfVectorizer` with 5,000 features + L2-regularized `LogisticRegression`) to predict a 1–5 star rating, with a built-in keyword heuristic fallback if the model artifact is unavailable.
- **Weighted Multi-Domain Categorization**: Uses word-boundary regular expressions to score feedback across four core café pillars—**Product**, **Service**, **Ambiance**, and **Value**. Generic nouns (e.g., *coffee*, *barista*, *place*) are intentionally down-weighted (`0.5×`) relative to high-signal issue or praise terms (e.g., *bitter*, *rude*, *overpriced* at `1.0×`) to surface the true root cause first.
- **Knowledge-Based Recommendations**: Maps `(predicted_rating, primary_category)` to a curated JSON knowledge base (`advice/advice.json`) covering **25 rating-by-category scenarios** (3 tailored playbooks each, 75 total), with automatic `Manual Review` routing for ambiguous notes.

### Owner Analytics Dashboard (`/admin`)
- **Session-Based Authentication**: Protected admin portal using Werkzeug password hashing (`check_password_hash`) and Flask sessions.
- **At-a-Glance Metrics**: Displays total reviews, average predicted rating, and a visual 5-to-1 star distribution bar chart.
- **Severity-Coded Triage Cards**: Color-codes every review by operational urgency (`1: Critical`, `2: Urgent`, `3: Monitor`, `4: Maintain`, `5: Excellence`) alongside category tags and recommended next steps.
- **Live Search & Sorting**: Instant client-side filtering by keyword and sorting by newest, oldest, highest rating, or lowest rating.

---

## System Architecture

```mermaid
flowchart LR
    A["Customer Form (HTML / Vanilla JS)"] -->|POST /api/feedback| B["Flask REST API (api.py)"]
    B -->|Persist Raw Note| C[("SQLite Database (SQLAlchemy ORM)")]
    C -->|Load Feedback| D
    subgraph D["Hybrid Reasoning Engine"]
        direction TB
        D1["1. ML Sentiment Model (TF-IDF + Logistic Regression)"]
        D2["2. Weighted KBD Classifier (Product, Service, Ambiance, Value)"]
        D3["3. Advice Knowledge Base (advice.json - 75 Playbooks)"]
        D1 --> D3
        D2 --> D3
    end
    D -->|Store Rating, Category & Advice| C
    C -->|Render JSON Payload| E["Owner Dashboard (Charts, Search & Triage Cards)"]
```

### Example Reasoning Output

| Customer Feedback | Predicted Rating | Urgency Tier | Detected Category | Sample Actionable Recommendation |
| :--- | :---: | :---: | :--- | :--- |
| *"The barista was rude and the wait in line was way too slow."* | ★☆☆☆☆ (1) | **Critical** | `Service` | *Investigate specific shift logs for behavioral or operational issues.* |
| *"Latte was decent, but the price feels overpriced for the portion."* | ★★☆☆☆ (2) | **Urgent** | `Value, Product` | *Identify specific items perceived as overpriced by the customer base.* |
| *"Cozy atmosphere, fast WiFi, and the matcha latte is delicious!"* | ★★★★★ (5) | **Excellence** | `Ambiance, Product` | *Preserve the unique elements that created this standout atmosphere.* |

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend & API** | Python, Flask, Flask-RESTful, Werkzeug |
| **AI / Machine Learning** | scikit-learn (`TfidfVectorizer`, `LogisticRegression`), `joblib`, Regex KBD Engine |
| **Database & ORM** | SQLite, Flask-SQLAlchemy, SQLAlchemy 2.0 |
| **Frontend** | Jinja2 Templates, Semantic HTML5, Custom CSS3, Vanilla JavaScript (ES6+) |

---

## Project Structure

```text
SipSense/
├── api.py                 # Flask app, REST API resources, routes & hybrid AI engine
├── models.py              # SQLAlchemy ORM models (Users, Feedback)
├── requirements.txt       # Python dependencies
├── model/
│   └── model.pkl          # Trained scikit-learn TF-IDF + Logistic Regression pipeline
├── advice/
│   └── advice.json        # 25-scenario (75-playbook) operational recommendation base
├── templates/
│   ├── index.html         # Customer feedback submission page
│   ├── done.html          # Submission confirmation page
│   ├── login.html         # Owner authentication page
│   └── admin.html         # Owner analytics & recommendation dashboard
├── static/
│   ├── script.js          # Client-side validation, character meter & Fetch submission
│   └── style.css          # Responsive design system and dashboard styling
└── screenshots/
    ├── dashboard.png      # Owner analytics dashboard preview
    ├── customer-form.png  # Customer feedback portal preview
    └── login.png          # Owner login preview
```

---

## API & Route Reference

| Endpoint | Method | Auth Required | Description |
| :--- | :---: | :---: | :--- |
| `/` | `GET` | No | Renders the customer feedback submission form. |
| `/done` | `GET` | No | Displays the post-submission confirmation screen. |
| `/login` | `GET`, `POST` | No | Authenticates shop owners and initializes a session. |
| `/admin` | `GET` | Yes | Runs the reasoning engine and renders the owner analytics dashboard. |
| `/logout` | `GET` | Yes | Clears the active session and redirects to `/login`. |
| `/api/feedback` | `POST` | No | Accepts `{ "content": "..." }` JSON and persists new customer feedback. |
| `/api/feedback` | `GET` | Yes | Returns all analyzed feedback items (`id`, `content`, `rating`, `category`, `advice`) as JSON. |

---

## Getting Started

### Prerequisites
- Python 3.10 or higher
- `pip` (Python package manager)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd SipSense
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Initialize the Database & Create an Admin Account

Run the following one-liner to create the SQLite database tables and seed an owner account for `/admin`:

```bash
python -c "from api import app, db; from models import Users; from werkzeug.security import generate_password_hash; app.app_context().push(); db.create_all(); db.session.add(Users(username='admin', password=generate_password_hash('admin123'))); db.session.commit(); print('Admin user created.')"
```

### 4. Run the Application

```bash
python api.py
```

Open your browser and visit:
- **Customer Feedback Form:** `http://127.0.0.1:5000/`
- **Owner Dashboard Login:** `http://127.0.0.1:5000/login`

---

## Engineering Highlights & Future Roadmap

SipSense was built to demonstrate end-to-end integration of a classical NLP pipeline with a practical business decision-support system. Planned enhancements for production deployment include:

- **Security Hardening**: Move `app.secret_key` to environment variables, add CSRF protection, and enforce password-hash-only authentication.
- **Inference Optimization**: Trigger AI inference on submission (or via a background task queue) rather than re-scoring records on dashboard load, and persist timestamps for trend analysis over time.
- **MLOps & Model Evaluation**: Add the training pipeline/notebook with confusion matrices, F1 scores, and automated retraining scripts.
- **Production Deployment**: Containerize with Docker, serve behind Gunicorn, and migrate persistence from SQLite to PostgreSQL.

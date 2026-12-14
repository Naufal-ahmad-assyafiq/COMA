<div align="center">

# COMA

### Comment Media Analyzer

**Turn Comments into Insights.**

A web-based social media comment analysis platform
powered by Natural Language Processing.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)
![YouTube](https://img.shields.io/badge/YouTube-Data_API-FF0000?style=for-the-badge&logo=youtube&logoColor=white)
![NLP](https://img.shields.io/badge/NLP-Text_Analytics-6366F1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-In_Development-22C55E?style=for-the-badge)

</div>

---

## Overview

COMA (Comment Media Analyzer) is a web application designed
to transform social media comments into structured and
meaningful insights using Natural Language Processing.

The application retrieves public YouTube comments,
processes Indonesian text, generates word visualizations,
extracts numerical text features, and provides an
interactive dashboard for dataset exploration.

COMA was developed as an academic NLP project and
personal software development portfolio.

## Key Features

### YouTube Integration

- YouTube Data API v3 integration
- User-provided API key validation
- Video information retrieval
- Public top-level comment extraction
- Configurable comment collection limit

### Natural Language Processing

COMA implements six text preprocessing stages:

1. Case Folding
2. Noise Removal
3. Tokenization
4. Normalization
5. Stopword Removal
6. Stemming

### Data Visualization

- Word Cloud generation
- Word frequency chart
- Word frequency table
- Dataset statistics
- Downloadable Word Cloud image

### Feature Extraction

- Bag of Words (BoW)
- Term Frequency-Inverse Document Frequency (TF-IDF)
- Feature matrices
- Top TF-IDF word rankings

### Dataset Management

- Comment exploration
- Keyword filtering
- Minimum likes filtering
- Comment sorting
- Pagination
- CSV import
- CSV export
- Filtered dataset export

### User Interface

- Modern analytics dashboard
- Dark and Light Mode
- Responsive layout
- Sidebar navigation
- Loading indicators
- Real-time application notifications
- Persistent theme preferences

## Supported Platforms

| Platform | Status |
|----------|--------|
| YouTube | Available |
| Bluesky | Planned |
| Mastodon | Planned |

## Technology Stack

| Category | Technology |
|----------|------------|
| Programming Language | Python |
| Backend Framework | Flask |
| Frontend | HTML, CSS, JavaScript |
| Natural Language Processing | NLTK, Sastrawi |
| Data Processing | Pandas, NumPy |
| Feature Extraction | Scikit-learn |
| Visualization | Matplotlib, WordCloud |
| External API | YouTube Data API v3 |
| Production Server | Gunicorn |
| Deployment Target | Render |
| Version Control | Git and GitHub |

## Application Workflow

```mermaid
flowchart TD
    A[YouTube API Connection] --> B[Comment Collection]
    B --> C[Case Folding]
    C --> D[Noise Removal]
    D --> E[Tokenization]
    E --> F[Normalization]
    F --> G[Stopword Removal]
    G --> H[Stemming]
    H --> I[Processed Dataset]
    I --> J[Word Cloud]
    I --> K[Word Frequency]
    I --> L[Bag of Words]
    I --> M[TF-IDF]
    I --> N[CSV Export]
    J --> O[Analytics Dashboard]
    K --> O
    L --> O
    M --> O
```

## Project Structure

```text
COMA/
├── services/
│   ├── __init__.py
│   ├── youtube_api.py
│   ├── preprocessing.py
│   ├── visualization.py
│   ├── feature_extraction.py
│   └── dataset.py
├── templates/
│   ├── index.html
│   └── dashboard.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── app.py
├── requirements.txt
├── gunicorn.conf.py
├── render.yaml
├── build.sh
├── .env.example
├── .gitignore
├── .gitattributes
└── README.md
```

## Local Installation

### 1. Clone the repository

Clone this repository using Git and open the project
directory in your terminal.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate the environment on Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Download NLTK resources

```bash
python -m nltk.downloader punkt punkt_tab
```

### 5. Run the application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Getting Started

1. Obtain a YouTube Data API v3 key from Google Cloud Console.
2. Enable YouTube Data API v3.
3. Restrict the API key to the required API.
4. Open COMA.
5. Enter your API key.
6. Connect to YouTube.
7. Enter a public YouTube video URL.
8. Set the number of comments to collect.
9. Start the analysis.
10. Explore the results through the analytics dashboard.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/health | Application health |
| GET | /api/status | Connection status |
| POST | /api/connect | Connect API key |
| POST | /api/disconnect | Disconnect session |
| POST | /api/analyze | Analyze YouTube comments |
| GET | /api/results | Retrieve analysis results |
| GET | /api/comments | Retrieve and filter comments |
| POST | /api/import | Import CSV dataset |
| GET | /api/export | Export CSV dataset |

## Security and Privacy

COMA uses a session-based architecture.

- API keys are supplied by individual users.
- API keys are temporarily stored in server memory.
- API keys are not intentionally stored in browser local storage.
- Session cookies use HTTPOnly and SameSite settings.
- Secure cookies are enabled in production.
- Expired sessions are removed during subsequent requests.
- Generated datasets are excluded from version control.
- User-generated comments are rendered as plain text.
- CSV exports include protection against formula injection.

The application is intended for educational and portfolio
purposes and has not undergone an independent security audit.

## Application Limits

| Configuration | Limit |
|---------------|-------|
| Maximum Comments | 1,000 |
| Maximum NLP Features | 50 |
| Maximum Active Sessions | 2 (Production), 5 (Local) |
| Session Inactivity Timeout | 30 minutes |
| Maximum Request Size | 10 MB |
| Concurrent Analysis | 1 |

Datasets and API connections may be lost when the server
restarts because they are stored in memory.

## Deployment

COMA is configured for deployment on Render using Gunicorn.

Production configuration includes:

- Single Gunicorn worker
- Threaded request handling
- Environment-based secret key
- Automatic dependency installation
- NLTK resource installation
- Health check endpoint
- HTTPS-compatible session cookies

Live deployment is pending verification.

## Roadmap

- [x] YouTube API integration
- [x] Text preprocessing pipeline
- [x] Word Cloud generation
- [x] Word frequency visualization
- [x] Bag of Words
- [x] TF-IDF
- [x] Dataset filtering
- [x] CSV import and export
- [x] Analytics dashboard
- [x] Dark and Light Mode
- [x] Production configuration
- [ ] Public deployment
- [ ] Production performance testing
- [ ] Additional security hardening
- [ ] Interactive charts
- [ ] Bluesky integration
- [ ] Mastodon integration

## Disclaimer

COMA is an independent academic and portfolio project.

The application is not affiliated with YouTube or Google.
Users are responsible for complying with applicable API
terms, privacy requirements, and usage limits.

---

<div align="center">

**COMA — Comment Media Analyzer**

Turn Comments into Insights.

Built with Python, Flask, and Natural Language Processing.

</div>
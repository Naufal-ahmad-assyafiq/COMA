<div align="center">

# COMA

### Comment Media Analyzer

**Turn Comments into Insights.**

A modern web-based social media analytics platform
powered by Natural Language Processing.

![Version](https://img.shields.io/badge/Version-1.1.0-6366F1?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)
![YouTube](https://img.shields.io/badge/YouTube_API-FF0000?style=for-the-badge&logo=youtube&logoColor=white)
![NLP](https://img.shields.io/badge/NLP-22D3EE?style=for-the-badge)

[![Live Demo](https://img.shields.io/badge/LIVE_DEMO-Visit_COMA-6366F1?style=for-the-badge&logo=vercel)](https://coma-gamma.vercel.app)

</div>

---

## Overview

COMA (Comment Media Analyzer) is a web-based analytics
platform designed to transform social media comments
into structured and meaningful insights using Natural
Language Processing (NLP).

The application retrieves public YouTube comments,
processes Indonesian text, generates visualizations,
extracts numerical text features, and provides an
interactive dashboard for data exploration.

COMA was developed as an academic NLP project and
personal software development portfolio.

## Live Demo

**Website:** https://coma-gamma.vercel.app

A valid YouTube Data API v3 key is required to access
the analytics dashboard.

## Key Features

### Social Media Integration

- YouTube Data API v3 integration
- User-provided API key validation
- Public top-level comment collection
- Video metadata retrieval
- Configurable comment collection limit

### Natural Language Processing

COMA implements six text preprocessing stages:

| Stage | Description |
|-------|-------------|
| Case Folding | Converts text to lowercase |
| Noise Removal | Removes unnecessary text elements |
| Tokenization | Splits text into individual tokens |
| Normalization | Converts informal words into standard forms |
| Stopword Removal | Removes less informative words |
| Stemming | Converts words into their root forms |

### Data Visualization

- Word Cloud generation
- Word frequency charts
- Word frequency tables
- Dataset statistics
- Downloadable Word Cloud images

### Feature Extraction

- Bag of Words (BoW)
- Term Frequency-Inverse Document Frequency (TF-IDF)
- Numerical feature matrices
- Top TF-IDF word rankings

### Dataset Management

- Original comment exploration
- Preprocessing result exploration
- Keyword search
- Minimum likes filtering
- Comment sorting
- Pagination
- CSV import and export
- Filtered dataset export

### User Experience

- Modern analytics dashboard
- Dark and Light Mode
- Responsive interface
- Sidebar navigation
- Loading indicators
- Application notifications
- Persistent theme preferences

## Technology Stack

| Category | Technology |
|----------|------------|
| Programming Language | Python |
| Backend Framework | Flask |
| Frontend | HTML, CSS, JavaScript |
| NLP | NLTK, Sastrawi |
| Data Processing | Pandas, NumPy |
| Feature Extraction | Scikit-learn |
| Visualization | Matplotlib, WordCloud |
| API Integration | YouTube Data API v3 |
| Encryption | Cryptography, Fernet |
| Architecture | Stateless Serverless Backend |
| Deployment | Vercel |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User Browser] --> B[COMA Interface]
    B --> C[Flask API on Vercel]
    C --> D[YouTube Data API v3]
    D --> E[Public Comments]
    E --> F[NLP Preprocessing]
    F --> G[Feature Extraction]
    F --> H[Data Visualization]
    G --> I[JSON Analysis Response]
    H --> I
    I --> J[Browser Memory]
    J --> K[Analytics Dashboard]
    K --> L[Dataset Filtering]
    K --> M[CSV Export]
```

## NLP Pipeline

```mermaid
flowchart LR
    A[Raw Text] --> B[Case Folding]
    B --> C[Noise Removal]
    C --> D[Tokenization]
    D --> E[Normalization]
    E --> F[Stopword Removal]
    F --> G[Stemming]
    G --> H[Processed Text]
```

## Project Structure

```text
COMA/
├── services/
│   ├── __init__.py
│   ├── youtube_api.py
│   ├── preprocessing.py
│   ├── feature_extraction.py
│   ├── visualization.py
│   ├── dataset.py
│   └── session_store.py
├── templates/
│   ├── index.html
│   └── dashboard.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── nltk_data/
├── app.py
├── requirements.txt
├── vercel.json
├── .python-version
├── .vercelignore
├── .gitignore
├── .gitattributes
└── README.md
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Naufal-ahmad-assyafiq/COMA.git
cd COMA
```

Access to the repository is required if it is private.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Prepare NLTK resources

```bash
python -m nltk.downloader -d nltk_data punkt punkt_tab
```

### 5. Run the application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Getting Started

1. Obtain a YouTube Data API v3 key.
2. Enable YouTube Data API v3 in Google Cloud Console.
3. Restrict the API key to the required API.
4. Open COMA.
5. Enter and validate your API key.
6. Enter a public YouTube video URL.
7. Configure the number of comments.
8. Start the analysis.
9. Explore the analytics dashboard.
10. Export the dataset or visualization.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Application health check |
| GET | `/api/status` | Connection status |
| POST | `/api/connect` | Validate API key |
| POST | `/api/disconnect` | Disconnect session |
| POST | `/api/analyze` | Analyze YouTube comments |
| POST | `/api/import` | Import CSV dataset |
| POST | `/api/export` | Export CSV dataset |

## Security and Privacy

COMA uses a stateless backend architecture designed
for serverless deployment.

- User-provided API keys
- Fernet-encrypted API credentials
- HTTPOnly session cookies
- Secure cookies in production
- SameSite cookie protection
- Temporary browser-memory dataset storage
- Plain-text rendering of user-generated comments
- CSV formula injection protection
- Environment-based application secret key

COMA does not require an external database.

The application has not undergone an independent
security audit and is intended for educational
and portfolio demonstrations.

## Application Limits

| Configuration | Limit |
|---------------|-------|
| Maximum Comments | 1,000 |
| Maximum NLP Features | 50 |
| API Session Lifetime | 30 minutes |
| Maximum Comment Length | 3,000 characters |
| Maximum Request Size | 4 MB |
| Maximum Analysis Response | 4 MB |
| Configured Execution Timeout | 300 seconds |

Actual processing capacity depends on dataset size,
comment complexity, API quotas, and hosting resources.

Analysis results are stored temporarily in browser
memory and are cleared when the page is refreshed
or closed.

## Deployment

COMA is deployed on Vercel using a stateless Flask
backend.

Deployment configuration includes:

- GitHub integration
- Automatic redeployment
- Encrypted API sessions
- Serverless Python runtime
- Environment variables
- HTTPS
- Configurable execution timeout

## Supported Platforms

| Platform | Status |
|----------|--------|
| YouTube | Available |
| Bluesky | Planned |
| Mastodon | Planned |

## Roadmap

- [x] YouTube Data API integration
- [x] Indonesian text preprocessing
- [x] Word Cloud generation
- [x] Word frequency visualization
- [x] Bag of Words
- [x] TF-IDF
- [x] Dataset management
- [x] CSV import and export
- [x] Analytics dashboard
- [x] Dark and Light Mode
- [x] Encrypted API session
- [x] Stateless backend architecture
- [x] GitHub integration
- [x] Vercel deployment
- [ ] Interactive charts
- [ ] Persistent analysis history
- [ ] Additional security hardening
- [ ] Bluesky integration
- [ ] Mastodon integration

## Disclaimer

COMA is an independent academic and portfolio project.

This application is not affiliated with YouTube,
Google, or Vercel.

Users are responsible for complying with applicable
API terms, privacy requirements, and usage limits.

## Author

**Naufal Ahmad Assyafiq**

Academic Project — Natural Language Processing

---

<div align="center">

### COMA — Comment Media Analyzer

**Turn Comments into Insights.**

Built with Python, Flask, and Natural Language Processing.

</div>
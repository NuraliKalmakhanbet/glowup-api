# GlowUp API

Backend for an app that helps people track **skin and facial-feature progress over time**.
It is about self-development, not about rating attractiveness: the app reports neutral,
descriptive measurements and how they change between photos.

> Status: work in progress (backend MVP).

## Features

- User registration and login with JWT authentication (bcrypt password hashing)
- Photo upload (JPEG/PNG, max 5 MB), stored per user
- Face analysis with MediaPipe Face Landmarker:
  - jaw angle (left / right)
  - face width-to-height ratio
  - left/right symmetry score relative to the nose
- Metrics stored in a flexible name/value table, ready for progress charts
- Users can only access their own scans

## Tech stack

Python, FastAPI, SQLAlchemy, SQLite (PostgreSQL-ready), MediaPipe, OpenCV, PyJWT, bcrypt

## Project structure

```
backend/
├── requirements.txt
└── app/
    ├── main.py            # app entry point
    ├── database.py        # engine, session, Base
    ├── models.py          # User, Scan, Metric, Quote tables
    ├── schemas.py         # request/response models
    ├── security.py        # password hashing, JWT, current user
    ├── routers/
    │   ├── auth.py        # /auth/register, /auth/login, /auth/me
    │   └── scans.py       # /scans, /scans/{id}/analyze
    └── services/
        └── face_metrics.py  # MediaPipe landmark analysis
```

## Getting started

Requirements: Python 3.10+

```bash
git clone https://github.com/<your-username>/glowup-api.git
cd glowup-api/backend

python -m venv venv
# Windows:  venv\Scripts\activate
# Linux/macOS:  source venv/bin/activate

pip install -r requirements.txt
```

Download the MediaPipe model (not stored in the repo):

```powershell
# Windows PowerShell
mkdir app\services\models
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task" -OutFile "app\services\models\face_landmarker.task"
```

```bash
# Linux/macOS
mkdir -p app/services/models
curl -L -o app/services/models/face_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
```

Run the server:

```bash
python -m uvicorn app.main:app --reload
```

Open the interactive docs at http://127.0.0.1:8000/docs.

### Configuration

`SECRET_KEY` (environment variable) is used to sign JWT tokens. A development default is
used if it is not set. Always set your own value in any real deployment.

## API overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Get an access token |
| GET | `/auth/me` | Current user (requires token) |
| POST | `/scans` | Upload a photo (requires token) |
| GET | `/scans` | List your scans (requires token) |
| POST | `/scans/{scan_id}/analyze` | Compute face metrics for a scan |

Example `/analyze` response:

```json
[
  {"name": "jaw_angle_left", "value": 138.7},
  {"name": "jaw_angle_right", "value": 138.1},
  {"name": "face_width_height_ratio", "value": 0.764},
  {"name": "symmetry", "value": 0.957}
]
```

## Notes on the metrics

Values are approximate and computed from a 2D photo. Head rotation, distance and lighting
change them, so compare only photos taken under the same conditions. The metrics are meant
for tracking changes over time, not for diagnosis or judging appearance. Bone-structure
measurements such as jaw angle change very little over weeks.

## Privacy

Face photos are sensitive biometric data. Uploaded images are stored per user and excluded
from version control. A production version needs explicit user consent, encrypted storage
and a way for users to delete their data.

## Roadmap

- [ ] AI coach: explain measurements and progress using an LLM API (Claude), with safe,
      non-diagnostic recommendations
- [ ] Skin metrics (acne, redness, pigmentation)
- [ ] Progress charts and history endpoint
- [ ] Body-positivity quotes endpoint
- [ ] PostgreSQL + Alembic migrations
- [ ] Web client (Next.js) and mobile client (React Native)
- [ ] Account and photo deletion
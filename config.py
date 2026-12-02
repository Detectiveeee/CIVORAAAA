from pathlib import Path

APP_NAME = "CIVORA"
APP_TAGLINE = "Civic Intelligence, Voice, Observation & Responsible Action"
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "data" / "civora.db"
CSS_PATH = BASE_DIR / "assets" / "styles.css"

ISSUE_CATEGORIES = [
    "Disruptive Filming",
    "Eating Where Prohibited",
    "Priority Seating Concern",
    "Littering",
    "Queue Violations",
    "Blocking Entrances or Doors",
    "Public Disturbance",
    "Accessibility Concern",
    "Other",
]

LOCATION_TYPES = [
    "Metro / Train",
    "Bus",
    "Road / Footpath",
    "Park",
    "Public Facility",
    "Community Space",
    "Other",
]

REPORT_STATUSES = ["Submitted", "Under Review", "Reviewed", "Resolved"]
SCENARIO_CATEGORIES = [
    "Priority Seating",
    "Public Transport",
    "Cleanliness",
    "Accessibility",
    "Public Conduct",
]
SCENARIO_DIFFICULTIES = ["Easy", "Medium", "Hard"]

GEMINI_MODEL = "gemini-2.0-flash"

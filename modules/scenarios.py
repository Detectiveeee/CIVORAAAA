import json
from modules.database import get_connection, utc_now

SCENARIOS = [
    {
        "category": "Priority Seating", "difficulty": "Easy",
        "prompt": "A passenger who appears to need priority seating enters a crowded metro.",
        "options": ["Offer a nearby priority seat", "Ignore them", "Record a video", "Move them aside"],
        "correct": 0,
        "explanation": "Offering a seat is considerate and does not assume a person's circumstances.",
        "lesson": "Noticeable need deserves a respectful offer, not a public demand.",
    },
    {
        "category": "Public Transport", "difficulty": "Easy",
        "prompt": "The metro doors are about to close while an exit is crowded.",
        "options": ["Block the doors open", "Stand clear and let people exit", "Push into the crowd", "Film the scene"],
        "correct": 1,
        "explanation": "Keeping exits clear and allowing passengers to disembark first supports safety.",
        "lesson": "Let people exit first, then enter calmly.",
    },
    {
        "category": "Cleanliness", "difficulty": "Medium",
        "prompt": "You see litter beside a public bin.",
        "options": ["Post identifying details online", "Pick it up only if safe and use a bin", "Spread it around", "Confront the previous person"],
        "correct": 1,
        "explanation": "A small safe cleanup can help without creating blame or confrontation.",
        "lesson": "Clean safely and never handle hazardous material.",
    },
    {
        "category": "Accessibility", "difficulty": "Medium",
        "prompt": "A wheelchair user needs to pass through a crowded entrance.",
        "options": ["Move their chair yourself", "Ask how you can help and make space", "Take a photo", "Tell them to wait quietly"],
        "correct": 1,
        "explanation": "Ask permission and follow the person's lead.",
        "lesson": "Respect autonomy and remove avoidable obstacles.",
    },
    {
        "category": "Public Conduct", "difficulty": "Hard",
        "prompt": "A person is filming a disturbance on a busy platform.",
        "options": ["Move closer to capture details", "Move to a clear area and report if immediate safety is at risk", "Shout at passengers", "Post faces online"],
        "correct": 1,
        "explanation": "Privacy, safety, and calm reporting matter more than capturing evidence.",
        "lesson": "Do not share faces or identifiable details in public reports.",
    },
]


def seed_scenarios():
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM civic_scenarios").fetchone()[0]
        if count:
            return
        for item in SCENARIOS:
            conn.execute(
                "INSERT INTO civic_scenarios(category,difficulty,prompt,options,correct_option,explanation,lesson) VALUES(?,?,?,?,?,?,?)",
                (
                    item["category"], item["difficulty"], item["prompt"],
                    json.dumps(item["options"]), item["correct"],
                    item["explanation"], item["lesson"],
                ),
            )


def get_scenarios(category="All", difficulty="All"):
    seed_scenarios()
    query = "SELECT * FROM civic_scenarios WHERE 1=1"
    params = []
    if category != "All":
        query += " AND category=?"
        params.append(category)
    if difficulty != "All":
        query += " AND difficulty=?"
        params.append(difficulty)
    with get_connection() as conn:
        rows = [dict(row) for row in conn.execute(query, params).fetchall()]
    for row in rows:
        row["options"] = json.loads(row["options"])
    return rows


def record_attempt(user_id, scenario_id, selected, is_correct, points):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO scenario_attempts(user_id,scenario_id,selected_option,is_correct,points,attempted_at) VALUES(?,?,?,?,?,?)",
            (user_id, scenario_id, selected, int(is_correct), points, utc_now()),
        )
        conn.execute(
            "INSERT INTO user_activity(user_id,activity_type,description,created_at) VALUES(?,?,?,?)",
            (user_id, "Scenario", f"Completed scenario #{scenario_id}", utc_now()),
        )
        conn.execute(
            "INSERT OR IGNORE INTO achievements(user_id,name,description,earned_at) VALUES(?,?,?,?)",
            (user_id, "First Step", "Completed your first CIVORA civic scenario", utc_now()),
        )

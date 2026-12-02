from pathlib import Path
import streamlit as st

from config import REPORT_STATUSES
from modules.database import get_connection, utc_now


def create_report(user_id, data):
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO reports
            (user_id,category,location_type,location_description,description,summary,awareness,
             image_path,event_time,status,created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (
                user_id, data["category"], data["location_type"], data["location_description"],
                data["description"], data.get("summary"), data.get("awareness"),
                data.get("image_path"), data.get("event_time"), "Submitted", utc_now(),
            ),
        )
        report_id = cursor.lastrowid
        conn.execute(
            "INSERT INTO report_status_history(report_id,old_status,new_status,changed_by,changed_at) VALUES(?,?,?,?,?)",
            (report_id, None, "Submitted", user_id, utc_now()),
        )
        conn.execute(
            "INSERT INTO user_activity(user_id,activity_type,description,created_at) VALUES(?,?,?,?)",
            (user_id, "Report", f"Submitted report #{report_id}: {data['category']}", utc_now()),
        )
    return report_id


def get_user_reports(user_id):
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM reports WHERE user_id=? ORDER BY created_at DESC", (user_id,)
        ).fetchall()]


def get_all_reports():
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(
            """SELECT r.*, u.name, u.email FROM reports r
               JOIN users u ON u.id=r.user_id ORDER BY r.created_at DESC"""
        ).fetchall()]


def update_report_status(report_id, new_status, changed_by):
    if new_status not in REPORT_STATUSES:
        return False
    with get_connection() as conn:
        row = conn.execute("SELECT status FROM reports WHERE id=?", (report_id,)).fetchone()
        if not row:
            return False
        old_status = row["status"]
        conn.execute("UPDATE reports SET status=? WHERE id=?", (new_status, report_id))
        conn.execute(
            "INSERT INTO report_status_history(report_id,old_status,new_status,changed_by,changed_at) VALUES(?,?,?,?,?)",
            (report_id, old_status, new_status, changed_by, utc_now()),
        )
    return True

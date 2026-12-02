import pandas as pd
import plotly.express as px

from modules.database import get_connection


def reports_dataframe(start_date=None, end_date=None, category=None):
    with get_connection() as conn:
        rows = [dict(row) for row in conn.execute(
            "SELECT id,category,location_type,status,created_at FROM reports"
        ).fetchall()]
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["id", "category", "location_type", "status", "created_at"])
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    if start_date:
        df = df[df["created_at"].dt.date >= start_date]
    if end_date:
        df = df[df["created_at"].dt.date <= end_date]
    if category and category != "All":
        df = df[df["category"] == category]
    return df


def category_chart(df):
    counts = df["category"].value_counts().rename_axis("Concern").reset_index(name="Reports")
    return px.bar(counts, x="Concern", y="Reports", color="Reports", color_continuous_scale=["#9ee5cb", "#087b63"])


def location_chart(df):
    counts = df["location_type"].value_counts().rename_axis("Location").reset_index(name="Reports")
    return px.pie(counts, names="Location", values="Reports", hole=0.55, color_discrete_sequence=["#087b63", "#38a9a0", "#76b7d8", "#a9c6a5"])


def status_chart(df):
    counts = df["status"].value_counts().rename_axis("Status").reset_index(name="Reports")
    return px.funnel(counts, x="Reports", y="Status", color="Status")


def monthly_chart(df):
    if df.empty:
        return px.line(title="No report data")
    monthly = df.assign(month=df["created_at"].dt.to_period("M").astype(str)).groupby("month").size().reset_index(name="Reports")
    return px.area(monthly, x="month", y="Reports", markers=True)

"""
Homework 4 - Problem 5
Web Comment Board Application
Author: Amir Akhmetbekov
"""

import csv
import os
import re
from datetime import datetime
from pathlib import Path

from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY", "homework4-problem5-development-key"
)

COMMENTS_FILE = Path(__file__).resolve().parent / "comments.csv"
CSV_FIELDS = ["author", "comment", "hashtags", "date", "time"]


def load_comments():
    """Read comments from the CSV file, newest first."""
    if not COMMENTS_FILE.exists():
        return []

    with COMMENTS_FILE.open("r", newline="", encoding="utf-8") as csv_file:
        comments = list(csv.DictReader(csv_file))

    return sorted(
        comments,
        key=lambda comment: (comment["date"], comment["time"]),
        reverse=True,
    )


def save_comment(author, text, hashtag_text=""):
    """Append one comment and its metadata to the CSV file."""
    file_needs_header = (
        not COMMENTS_FILE.exists() or COMMENTS_FILE.stat().st_size == 0
    )
    timestamp = datetime.now()
    hashtag_matches = re.findall(
        r"(?<!\w)#[A-Za-z0-9_]+", "{} {}".format(text, hashtag_text)
    )
    hashtags = []
    seen_hashtags = set()
    for hashtag in hashtag_matches:
        normalized_hashtag = hashtag.casefold()
        if normalized_hashtag not in seen_hashtags:
            hashtags.append(hashtag)
            seen_hashtags.add(normalized_hashtag)

    with COMMENTS_FILE.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        if file_needs_header:
            writer.writeheader()
        writer.writerow(
            {
                "author": author,
                "comment": text,
                "hashtags": ", ".join(hashtags),
                "date": timestamp.strftime("%Y-%m-%d"),
                "time": timestamp.strftime("%H:%M:%S.%f"),
            }
        )


@app.route("/", methods=["GET", "POST"])
def index():
    error = None

    if request.method == "POST":
        author = request.form.get("author", "").strip()
        hashtag_text = request.form.get("hashtags", "").strip()
        text = request.form.get("comment", "").strip()

        if not author or not text:
            error = "Please enter your name and a comment."
        else:
            session["name"] = author
            save_comment(author, text, hashtag_text)
            return redirect(url_for("index"))

    return render_template(
        "index.html",
        comments=load_comments(),
        name=session.get("name", ""),
        error=error,
    )


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    author_query = request.args.get("author", "").strip()
    search_text = query.casefold()
    author_text = author_query.casefold()
    comments = load_comments()

    if search_text or author_text:
        comments = [
            comment
            for comment in comments
            if (
                not search_text
                or search_text in comment["comment"].casefold()
                or search_text in comment["hashtags"].casefold()
                or search_text in comment["author"].casefold()
            )
            and (
                not author_text
                or author_text in comment["author"].casefold()
            )
        ]
    else:
        comments = []

    return render_template(
        "search.html",
        comments=comments,
        query=query,
        author_query=author_query,
        name=session.get("name", ""),
    )


if __name__ == "__main__":
    app.run(debug=True)

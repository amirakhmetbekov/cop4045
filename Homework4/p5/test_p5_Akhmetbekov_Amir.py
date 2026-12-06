"""Unit tests for the Homework 4, Problem 5 comment board."""

import csv
import tempfile
import time
import unittest
from pathlib import Path

import p5_Akhmetbekov_Amir as comment_board


class CommentBoardTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.original_comments_file = comment_board.COMMENTS_FILE
        comment_board.COMMENTS_FILE = (
            Path(self.temporary_directory.name) / "comments.csv"
        )
        comment_board.app.config["TESTING"] = True
        self.client = comment_board.app.test_client()

    def tearDown(self):
        comment_board.COMMENTS_FILE = self.original_comments_file
        self.temporary_directory.cleanup()

    def post_comment(self, author="Amir", text="Hello #Python", hashtags=""):
        return self.client.post(
            "/",
            data={"author": author, "comment": text, "hashtags": hashtags},
            follow_redirects=True,
        )

    def test_main_page_loads_successfully(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Comment Board", response.data)

    def test_user_can_submit_comment_with_hashtags(self):
        response = self.post_comment(
            author="Amir",
            text="Learning Flask",
            hashtags="#Python #Flask",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Learning Flask", response.data)
        self.assertIn(b"#Python", response.data)
        self.assertIn(b"#Flask", response.data)

    def test_username_is_stored_in_flask_session(self):
        self.post_comment(author="Amir Akhmetbekov")

        with self.client.session_transaction() as saved_session:
            self.assertEqual(saved_session["name"], "Amir Akhmetbekov")

    def test_comment_is_saved_to_csv(self):
        self.post_comment(
            author="Amir",
            text="Learning Flask",
            hashtags="#Python",
        )

        with comment_board.COMMENTS_FILE.open(
            "r", newline="", encoding="utf-8"
        ) as csv_file:
            saved_comments = list(csv.DictReader(csv_file))

        self.assertEqual(len(saved_comments), 1)
        self.assertEqual(saved_comments[0]["author"], "Amir")
        self.assertEqual(saved_comments[0]["comment"], "Learning Flask")
        self.assertEqual(saved_comments[0]["hashtags"], "#Python")
        self.assertTrue(saved_comments[0]["date"])
        self.assertTrue(saved_comments[0]["time"])

    def test_comments_persist_in_a_new_application_session(self):
        self.post_comment(author="Amir", text="Persistent comment")

        new_client = comment_board.app.test_client()
        response = new_client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Persistent comment", response.data)

    def test_comments_display_in_reverse_chronological_order(self):
        self.post_comment(author="First", text="Older comment")
        time.sleep(0.01)
        self.post_comment(author="Second", text="Newer comment")

        response = self.client.get("/")
        page = response.get_data(as_text=True)

        self.assertLess(page.index("Newer comment"), page.index("Older comment"))

    def test_search_by_comment_text(self):
        self.post_comment(text="A quiet afternoon")

        response = self.client.get("/search?q=afternoon")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"A quiet afternoon", response.data)

    def test_search_by_hashtag(self):
        self.post_comment(text="Enjoying the day", hashtags="#Outdoors")

        response = self.client.get("/search?q=%23Outdoors")

        self.assertIn(b"Enjoying the day", response.data)

    def test_search_by_author(self):
        self.post_comment(author="Amir Akhmetbekov", text="An update")

        response = self.client.get("/search?author=Amir")

        self.assertIn(b"An update", response.data)

    def test_combined_text_and_author_search(self):
        self.post_comment(author="Amir", text="Python notes")
        self.post_comment(author="Casey", text="Python ideas")

        response = self.client.get("/search?q=Python&author=Amir")

        self.assertIn(b"Python notes", response.data)
        self.assertNotIn(b"Python ideas", response.data)

    def test_search_is_case_insensitive(self):
        self.post_comment(author="Amir", text="Hello #Python")

        text_result = self.client.get("/search?q=HELLO")
        hashtag_result = self.client.get("/search?q=%23python")
        author_result = self.client.get("/search?author=AMIR")

        self.assertIn(b"Hello #Python", text_result.data)
        self.assertIn(b"Hello #Python", hashtag_result.data)
        self.assertIn(b"Hello #Python", author_result.data)

    def test_empty_search_results_show_message(self):
        response = self.client.get("/search?q=not-found")

        self.assertIn(b"No comments matched your search.", response.data)

    def test_empty_comments_are_rejected(self):
        response = self.client.post(
            "/",
            data={"author": "Amir", "hashtags": "#Python", "comment": "   "},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please enter your name and a comment.", response.data)
        self.assertFalse(comment_board.COMMENTS_FILE.exists())

    def test_both_pages_show_program_author_footer(self):
        self.post_comment(text="Searchable comment")

        home_page = self.client.get("/")
        search_page = self.client.get("/search?q=Searchable")
        footer = b"Program author: Amir Akhmetbekov"

        self.assertIn(footer, home_page.data)
        self.assertIn(footer, search_page.data)


if __name__ == "__main__":
    unittest.main()

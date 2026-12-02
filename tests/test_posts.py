import unittest
from app import create_app, db
from app.posts.models import Post


class PostTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_post(self):
        with self.app.app_context():
            response = self.client.post(
                "/post/create",
                data={
                    "title": "My first post",
                    "content": "This is TDD!",
                    "is_active": "y",
                    "publish_date": "2026-12-02T18:00",
                    "category": "tech",
                },
                follow_redirects=True,
            )
            self.assertEqual(response.status_code, 200)
            self.assertIn("Post added successfully".encode("utf-8"), response.data)

            post = db.session.scalar(db.select(Post).where(Post.title == "My first post"))
            self.assertIsNotNone(post)
            self.assertEqual(post.content, "This is TDD!")
            self.assertEqual(post.author, "Anonymous")

    def test_list_posts(self):
        with self.app.app_context():
            p1 = Post(title="Visible Post", content="Content 1", is_active=True, category="news")
            p2 = Post(title="Hidden Post", content="Content 2", is_active=False, category="other")
            db.session.add_all([p1, p2])
            db.session.commit()

        response = self.client.get("/post")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Visible Post", response.data)
        self.assertNotIn(b"Hidden Post", response.data)

    def test_view_post_detail(self):
        with self.app.app_context():
            post = Post(title="Detail Post", content="Detailed content here", category="publication")
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(f"/post/{post_id}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Detail Post", response.data)
        self.assertIn(b"Detailed content here", response.data)

    def test_update_post(self):
        with self.app.app_context():
            post = Post(title="Old Title", content="Old content", is_active=True, category="news")
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.post(
            f"/post/{post_id}/update",
            data={
                "title": "Updated Title",
                "content": "Updated content",
                "is_active": "y",
                "publish_date": "2026-12-02T19:00",
                "category": "tech",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Updated Title", response.data)

        with self.app.app_context():
            updated = db.session.get(Post, post_id)
            self.assertEqual(updated.title, "Updated Title")
            self.assertEqual(updated.category, "tech")

    def test_delete_post(self):
        with self.app.app_context():
            post = Post(title="To Delete", content="Delete me", category="other")
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.post(f"/post/{post_id}/delete", follow_redirects=True)
        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            deleted = db.session.get(Post, post_id)
            self.assertIsNone(deleted)

    def test_404_not_found(self):
        response = self.client.get("/post/9999")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
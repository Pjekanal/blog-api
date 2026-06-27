from django.contrib.auth import get_user_model
from rest_framework.test import APIClient, APITestCase
from rest_framework import status
from .models import Comment, Post, Tag

User = get_user_model()

class PostSerializerValidationTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass123")
        self.client.force_authenticate(user=self.user)
        self.tag = Tag.objects.create(name="django")
        
    def test_blank_title_is_rejected(self):
        payload = {
            "title": " ",
            "content": "Some content",
            "tags": [self.tag.id],
            "status": "PB",
        }
        response = self.client.post("/api/posts/", payload, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)
        
    def test_blank_content_is_rejected(self):
        payload = {
            "title": "Some title",
            "content": " ",
            "tags": [self.tag.id],
            "status": "PB",
        }
        response = self.client.post("/api/posts/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("content", response.data)
        
    def test_comment_on_draft_post_is_rejected(self):
        post = Post.objects.create(user=self.user, title="test", status="DF", content="test content")
        post.tags.add(self.tag)
        
        payload = {
            "post": post.id,
            "content": "test comment"
        }
        
        response = self.client.post(f"/api/comments/", payload, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("post", response.data)
        
        
class TagPermissionTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="normaluser", password="pass123")
        self.admin = User.objects.create_user(username="adminuser", password="pass123", is_staff=True)
        
    def test_non_admin_cannot_create_tag(self):
        self.client.force_authenticate(user=self.user)
        payload = {
            "name": "python"
        }
        response = self.client.post("/api/tags/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    def test_admin_can_create_tag(self):
        self.client.force_authenticate(user=self.admin)
        payload = {
            "name": "python"
        }
        response = self.client.post("/api/tags/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
class PostOwnerPermissionTest(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owneruser", password="pass123")
        self.stranger = User.objects.create_user(username="strangeruser", password="pass123")
        self.tags = Tag.objects.create(name="django")
        
    def test_owner_can_edit_post(self):
        post = Post.objects.create(title="test django", status="PB", content="test django content", user=self.owner)
        post.tags.add(self.tags)
        
        payload = {
            "tags": [self.tags.id],
            "title": "test djangoo",
            "status": "PB",
            "content": "test djangoo content"
        }
        
        self.client.force_authenticate(user=self.owner)
        response = self.client.put(f"/api/posts/{post.id}/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
    def test_non_owner_cannot_edit_post(self):
        post = Post.objects.create(title="test django", status="PB", content="test django content", user=self.owner)
        post.tags.add(self.tags)
        
        payload = {
            "tags": [self.tags.id],
            "title": "test djangoo",
            "status": "PB",
            "content": "test djangoo content"
        }
        
        self.client.force_authenticate(user=self.stranger)
        response = self.client.put(f"/api/posts/{post.id}/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
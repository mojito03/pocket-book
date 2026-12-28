from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.urls import reverse

from .markdown import render_note
from .models import Category, Note
from .views import navigation


class ReaderTests(TestCase):
    def test_empty_book_and_sample_import(self):
        self.assertContains(self.client.get("/"), "开始写第一篇笔记")
        self.assertEqual(self.client.get("/notes/0/").status_code, 404)
        call_command("seed_notes", stdout=StringIO())
        total = Note.objects.count()
        self.assertGreater(total, 0)
        first = Note.objects.first()
        first.title = "已编辑"
        first.save()
        call_command("seed_notes", stdout=StringIO())
        self.assertEqual(Note.objects.count(), total)
        self.assertContains(self.client.get("/"), "已编辑")
        for note in Note.objects.all():
            self.assertContains(self.client.get(note.get_absolute_url()), note.title)

    def test_nested_navigation(self):
        root = Category.objects.create(name="后端")
        sub = Category.objects.create(name="存储", parent=root)
        leaf = Category.objects.create(name="关系数据库", parent=sub)
        late = Note.objects.create(title="第二篇", category=leaf, body="正文", position=2)
        first = Note.objects.create(title="第一篇", category=leaf, body="正文")
        with self.assertNumQueries(2):
            _, _, notes = navigation()
        self.assertEqual(notes, [first, late])
        response = self.client.get("/")
        self.assertEqual(response.context["path"], [root, sub, leaf])
        self.assertEqual(response.context["following"], late)
        self.assertContains(response, "<details open>", count=3)
        self.assertEqual(self.client.get(late.get_absolute_url()).context["previous"], first)

    def test_drafts_and_search(self):
        chapter = Category.objects.create(name="缓存")
        draft = Note.objects.create(category=chapter, title="内部草稿", body="失效", published=False)
        self.assertNotContains(self.client.get("/"), "内部草稿")
        self.assertEqual(self.client.get(draft.get_absolute_url()).status_code, 404)
        note = Note.objects.create(category=chapter, title="Redis", tags="面试,存储", body="失效")
        for query in ["缓存", "面试", "失效", "redis"]:
            result = self.client.get("/search/", {"q": query}).json()["results"]
            self.assertEqual([n["url"] for n in result], [note.get_absolute_url()])
        self.assertEqual(self.client.post("/search/").status_code, 405)

    def test_markdown(self):
        data = render_note(
            "## 简介\n\n### 示例\n\n```python\nprint(1)\n```\n\n"
            "a | b\n--- | ---\n1 | 2\n\n<script>alert(1)</script>\n"
            '<img src="x" onerror="alert(1)">\n\n[链接](javascript:alert(1))'
        )
        self.assertEqual(data["toc"][0]["children"][0]["name"], "示例")
        for present in ["<table>", "codehilite", 'id="section-简介"']:
            self.assertIn(present, data["html"])
        for blocked in ["<script", "onerror", "javascript:"]:
            self.assertNotIn(blocked, data["html"])


class ManagementTests(TestCase):
    def test_integrity(self):
        root = Category.objects.create(name="根节点")
        child = Category.objects.create(name="子节点", parent=root)
        with self.assertRaises(ProtectedError):
            root.delete()
        root.parent = child
        with self.assertRaises(ValidationError):
            root.full_clean()
        root.parent = root
        with self.assertRaises(ValidationError):
            root.full_clean()
        Note.objects.create(title="笔记", body="内容", category=child)
        with self.assertRaises(ProtectedError):
            child.delete()

    def test_crud_via_admin(self):
        add_category = reverse("admin:handbook_category_add")
        self.assertRedirects(self.client.get(add_category), f"/admin/login/?next={add_category}")
        self.client.force_login(get_user_model().objects.create_superuser("editor"))
        category = dict(name="分类一", icon="folder", position=0)
        self.assertEqual(self.client.post(add_category, category).status_code, 302)
        pk = Category.objects.get().pk
        edit = reverse("admin:handbook_category_change", args=[pk])
        self.client.post(edit, dict(category, name="分类二"))
        self.assertEqual(Category.objects.get().name, "分类二")
        data = dict(category=pk, title="初稿", body="第一版", position=1, published="on")
        self.client.post(reverse("admin:handbook_note_add"), data)
        note = Note.objects.get()
        self.assertContains(self.client.get(note.get_absolute_url()), "第一版")
        edit = reverse("admin:handbook_note_change", args=[note.pk])
        self.client.post(edit, dict(data, body="修订版"))
        self.assertContains(self.client.get("/"), "修订版")
        for model, key in [("note", note.pk), ("category", pk)]:
            url = reverse(f"admin:handbook_{model}_delete", args=[key])
            self.assertEqual(self.client.post(url, {"post": "yes"}).status_code, 302)
        self.assertFalse(Note.objects.exists())
        self.assertFalse(Category.objects.exists())

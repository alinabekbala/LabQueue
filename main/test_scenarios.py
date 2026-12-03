# main/test_scenarios.py
"""Сценарные (e2e) тесты: настоящий браузер проходит путь пользователя.

Запуск: python manage.py test main.test_scenarios
Нужно один раз: pip install playwright && playwright install chromium
Если Playwright не установлен, тесты пропускаются (остальные не ломаются).
"""
import os
import unittest
from datetime import timedelta

from django.contrib.auth.models import User
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.utils import timezone

from .models import LabSlot, Subject, Submission, Teacher

os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # Playwright не установлен
    sync_playwright = None


@unittest.skipIf(sync_playwright is None, "Playwright не установлен")
class StudentBookingScenarioTest(StaticLiveServerTestCase):
    """Сценарий: студент входит -> записывается на слот -> видит запись."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        super().tearDownClass()

    def setUp(self):
        subject = Subject.objects.create(title="Веб")
        teacher = Teacher.objects.create(full_name="Иманбек Р.К.", email="t@e.kz")
        self.slot = LabSlot.objects.create(
            subject=subject, teacher=teacher,
            date_time=timezone.now() + timedelta(days=1),
            classroom="305", max_students=2)
        self.user = User.objects.create_user("stud", "s@e.kz", "pass12345!")
        self.page = self.browser.new_page()
        # внешние ресурсы (CDN Bootstrap) не нужны и могут тормозить тест
        self.page.route("**/*", lambda r: r.continue_()
                        if r.request.url.startswith(self.live_server_url) else r.abort())

    def tearDown(self):
        self.page.close()

    def url(self, path):
        return f"{self.live_server_url}{path}"

    def test_login_and_book_slot(self):
        page = self.page
        # 1. вход
        page.goto(self.url("/login/"))
        page.fill("input[name=username]", "stud")
        page.fill("input[name=password]", "pass12345!")
        page.click("form button:has-text(\"Войти\")")
        page.wait_for_url("**/")
        # 2. страница записи
        page.goto(self.url(f"/book/{self.slot.id}/"))
        page.fill("input[name=student_name]", "Бекбала Алина")
        page.fill("input[name=group_name]", "23-03")
        page.fill("input[name=lab_number]", "3")
        page.fill("input[name=github_url]", "https://github.com/a/b")
        page.click("#book-submit")
        # 3. редирект на «Мои записи», запись видна
        page.wait_for_url("**/submissions/")
        self.assertIn("Бекбала Алина", page.content())
        # 4. проверка в БД
        sub = Submission.objects.get()
        self.assertEqual(sub.student, self.user)
        self.assertEqual(sub.lab_number, 3)

    def test_anonymous_is_redirected_to_login(self):
        self.page.goto(self.url(f"/book/{self.slot.id}/"))
        self.assertIn("/login/", self.page.url)
        self.assertEqual(Submission.objects.count(), 0)

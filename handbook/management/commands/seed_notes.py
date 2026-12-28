import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from handbook.models import Category, Note


class Command(BaseCommand):
    help = "仅在空库中导入示例笔记"

    @transaction.atomic
    def handle(self, *args, **options):
        if Category.objects.exists():
            self.stdout.write("已有分类，跳过导入。")
            return
        data = Path(__file__).resolve().parents[2] / "samples.json"
        for index, item in enumerate(json.loads(data.read_text(encoding="utf-8"))):
            category = Category.objects.create(
                name=item["name"], icon=item["icon"], position=index * 10,
            )
            for order, row in enumerate(item["notes"]):
                Note.objects.create(category=category, position=order * 10, **row)
        self.stdout.write(self.style.SUCCESS(f"已导入 {Note.objects.count()} 篇示例。"))

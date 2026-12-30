from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse


class Category(models.Model):
    ICONS = [
        ("folder", "文件夹"), ("java", "Java"), ("layers", "层叠"),
        ("cpu", "芯片"), ("leaf", "叶子"), ("database", "数据库"),
        ("stack", "缓存"), ("network", "网络"), ("monitor", "系统"),
        ("boxes", "架构"), ("code", "代码"), ("queue", "消息"),
    ]
    name = models.CharField("分类名", max_length=80)
    parent = models.ForeignKey(
        "self", verbose_name="上级分类", blank=True, null=True,
        related_name="children", on_delete=models.PROTECT,
    )
    icon = models.CharField("图标", choices=ICONS, default="folder", max_length=16)
    position = models.PositiveIntegerField("顺序", default=0, help_text="数字小的排在前面")

    class Meta:
        verbose_name = verbose_name_plural = "分类"
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(fields=["parent", "name"], name="unique_sibling"),
            models.UniqueConstraint(fields=["name"], condition=models.Q(parent=None),
                                    name="unique_root"),
        ]

    def clean(self):
        super().clean()
        visited = {self.pk}
        parent_id = self.parent_id
        while parent_id:
            if parent_id in visited:
                raise ValidationError({"parent": "不能选择自身或下级分类作为上级。"})
            visited.add(parent_id)
            parent_id = Category.objects.filter(pk=parent_id).values_list(
                "parent_id", flat=True
            ).first()

    def __str__(self):
        return f"{self.parent} / {self.name}" if self.parent_id else self.name


class Note(models.Model):
    category = models.ForeignKey(
        Category, verbose_name="分类", related_name="notes", on_delete=models.PROTECT
    )
    title = models.CharField("标题", max_length=160)
    body = models.TextField(
        "Markdown 正文", help_text="用 ## 和 ### 生成页内目录，支持表格、引用与围栏代码块。"
    )
    tags = models.CharField("标签", max_length=150, blank=True, help_text="用逗号分隔")
    position = models.PositiveIntegerField("顺序", default=0)
    published = models.BooleanField("发布", default=True)
    updated_at = models.DateTimeField("最后修改", auto_now=True)

    class Meta:
        verbose_name = verbose_name_plural = "知识点"
        ordering = ["position", "id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("note", args=[self.pk])

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.replace("，", ",").split(",") if tag.strip()]


class HomePage(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    # A missing or deleted note is a valid preference with a public fallback.
    note_id = models.PositiveBigIntegerField(
        "默认知识点 ID", blank=True, null=True,
        help_text="例如 /notes/23/ 填 23。留空、文章不存在或未发布时，显示目录中第一篇已发布的知识点。",
    )

    class Meta:
        verbose_name = verbose_name_plural = "默认起始页"
        constraints = [
            models.CheckConstraint(condition=models.Q(id=1), name="handbook_single_homepage"),
        ]

    def __str__(self):
        return "全站默认起始页"

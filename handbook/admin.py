from django.contrib import admin
from django.db import models
from django.forms import Textarea

from .models import Category, HomePage, Note

admin.site.site_header = "口袋书 · 内容管理"
admin.site.site_title = "口袋书"
admin.site.index_title = "知识库"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "icon", "position")
    list_editable = ("position",)
    search_fields = ("name",)
    list_filter = ("parent",)
    list_select_related = ("parent",)


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("title", "id", "category", "published", "position", "updated_at")
    list_editable = ("published", "position")
    list_filter = ("published", "category")
    list_select_related = ("category",)
    search_fields = ("title", "body", "tags")
    fields = ("title", "category", "tags", "body", ("position", "published"), "updated_at")
    readonly_fields = ("updated_at",)
    formfield_overrides = {
        models.TextField: {"widget": Textarea(attrs={
            "rows": 26, "style": "width:95%;font:15px/1.7 monospace", "spellcheck": "false"
        })}
    }


@admin.register(HomePage)
class HomePageAdmin(admin.ModelAdmin):
    list_display = ("__str__", "note_id", "destination")
    list_editable = ("note_id",)
    readonly_fields = ("destination",)

    @admin.display(description="首页显示")
    def destination(self, obj):
        if obj and obj.note_id is not None:
            note = Note.objects.filter(pk=obj.note_id, published=True).first()
            if note:
                return note.title
            return "该 ID 不存在或未发布，按目录顺序显示第一篇已发布的知识点"
        return "按目录顺序显示第一篇已发布的知识点"

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not HomePage.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

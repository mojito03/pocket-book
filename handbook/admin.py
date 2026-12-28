from django.contrib import admin
from django.db import models
from django.forms import Textarea

from .models import Category, Note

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
    list_display = ("title", "category", "published", "position", "updated_at")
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

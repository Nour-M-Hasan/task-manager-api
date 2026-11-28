from django.contrib import admin
from .models import Category, Task

# Register your models here.
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "owner")

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin) :
    list_display = ("title", "status", "priority", "due_date", "owner")
    list_filter = ("status", "priority")
    search_fields = ("title",)
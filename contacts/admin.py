from django.contrib import admin

from .models import Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("nom", "prenom", "email", "entreprise", "groupe", "created_at")
    list_filter = ("groupe",)
    search_fields = ("nom", "prenom", "email", "entreprise")

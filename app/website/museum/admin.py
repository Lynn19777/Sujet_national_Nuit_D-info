from django.contrib import admin

from .models import Exhibit, GuestbookEntry, Room, YearChronicle

admin.site.site_header = "Musée des réussites de l'Humanité — administration"
admin.site.site_title = "Musée 2006–2046"
admin.site.index_title = "Gérer les collections du musée"


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ["name", "theme", "order"]
    list_editable = ["order"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Exhibit)
class ExhibitAdmin(admin.ModelAdmin):
    list_display = ["title", "year", "room", "origin", "memory", "is_featured"]
    list_filter = ["room", "origin", "memory", "is_featured"]
    list_editable = ["is_featured"]
    search_fields = ["title", "summary", "description", "who"]
    prepopulated_fields = {"slug": ["title"]}


@admin.register(YearChronicle)
class YearChronicleAdmin(admin.ModelAdmin):
    list_display = ["year", "edition_label", "night_subject", "participants"]
    search_fields = ["context", "outlook", "night_subject", "night_note"]
    fieldsets = [
        ("L'année", {"fields": ["year", "context", "outlook"]}),
        (
            "La Nuit de l'Info cette année-là",
            {"fields": ["night_subject", "night_partner", "night_dates", "night_icon", "night_note",
                        "participants", "teams", "sites", "schools", "challenges"]},
        ),
    ]

    @admin.display(description="édition")
    def edition_label(self, obj):
        return obj.edition_label


@admin.register(GuestbookEntry)
class GuestbookEntryAdmin(admin.ModelAdmin):
    list_display = ["display_name", "message", "created_at", "is_visible"]
    list_filter = ["is_visible"]
    list_editable = ["is_visible"]
    search_fields = ["name", "message"]

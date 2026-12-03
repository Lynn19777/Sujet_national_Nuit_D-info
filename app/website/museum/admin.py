from django.contrib import admin

from .models import (
    Collection,
    Exhibit,
    Exhibition,
    GuestbookEntry,
    GuidedTour,
    Room,
    TourStop,
    YearChronicle,
)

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


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ["name", "order"]
    filter_horizontal = ["exhibits"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Exhibition)
class ExhibitionAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "starts_at", "ends_at", "status_label"]
    list_filter = ["kind"]
    filter_horizontal = ["exhibits"]
    prepopulated_fields = {"slug": ["title"]}

    @admin.display(description="statut")
    def status_label(self, obj):
        return obj.status_label


class TourStopInline(admin.StackedInline):
    model = TourStop
    extra = 0
    autocomplete_fields = ["exhibit"]


@admin.register(GuidedTour)
class GuidedTourAdmin(admin.ModelAdmin):
    list_display = ["title", "audience", "duration_minutes", "order"]
    prepopulated_fields = {"slug": ["title"]}
    inlines = [TourStopInline]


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

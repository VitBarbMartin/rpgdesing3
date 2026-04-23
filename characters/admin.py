from django.contrib import admin
from .models import Character, Attack


class AttackInline(admin.TabularInline):
    model = Attack
    extra = 1


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ['name', 'char_class', 'level', 'race', 'alignment', 'updated_at']
    list_filter = ['char_class', 'race', 'alignment']
    search_fields = ['name', 'background']
    inlines = [AttackInline]

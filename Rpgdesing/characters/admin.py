from django.contrib import admin

from .models import (
	Character,
	UserProfile,
	Party,
	PartyMember,
	PartyInitiativeTracker,
	PartyInitiativeEntry,
	PartyAsset,
	ChatRoom,
	ChatMessage,
	CharacterKit,
	LevelupRecommendation,
)


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
	list_display = ("name", "system_type", "character_class", "race", "level", "owner", "has_starting_kit")
	list_filter = ("system_type", "character_class", "race", "alignment", "level")
	search_fields = ("name", "owner__username")


@admin.register(Party)
class PartyAdmin(admin.ModelAdmin):
	list_display = ("name", "game_master", "get_member_count", "is_active", "created_at")
	list_filter = ("is_active", "created_at")
	search_fields = ("name", "game_master__username", "join_token")
	readonly_fields = ("join_token", "created_at", "updated_at")
	fields = (
		"name",
		"game_master",
		"description",
		"campaign_world",
		"max_players",
		"is_active",
		"join_token",
		"created_at",
		"updated_at",
	)

	def get_member_count(self, obj):
		return obj.get_member_count()
	get_member_count.short_description = "Total de Membros"


@admin.register(PartyMember)
class PartyMemberAdmin(admin.ModelAdmin):
	list_display = ("user", "party", "character", "is_active", "joined_at")
	list_filter = ("party", "is_active", "joined_at")
	search_fields = ("user__username", "party__name", "character__name")


@admin.register(PartyInitiativeTracker)
class PartyInitiativeTrackerAdmin(admin.ModelAdmin):
	list_display = ("party", "is_active", "current_round", "created_by", "created_at")
	list_filter = ("is_active", "current_round", "created_at")
	search_fields = ("party__name", "created_by__username")


@admin.register(PartyInitiativeEntry)
class PartyInitiativeEntryAdmin(admin.ModelAdmin):
	list_display = ("tracker", "user", "character", "roll_total", "roll_expression", "created_at")
	list_filter = ("created_at",)
	search_fields = ("tracker__party__name", "user__username", "character__name", "roll_expression")


@admin.register(PartyAsset)
class PartyAssetAdmin(admin.ModelAdmin):
	list_display = ("name", "party", "asset_type", "level", "challenge_rating", "is_preset", "is_public_visible")
	list_filter = ("asset_type", "is_preset", "is_public_visible", "party")
	search_fields = ("name", "party__name", "description", "notes")
	fields = (
		"party",
		"created_by",
		"name",
		"asset_type",
		"description",
		"is_preset",
		"is_public_visible",
		"race",
		"character_class",
		"level",
		"armor_class",
		"hit_points",
		"challenge_rating",
		"notes",
	)


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
	list_display = ("party", "title", "is_in_session", "created_at")
	list_filter = ("is_in_session", "created_at")
	search_fields = ("party__name", "title")
	fields = (
		"party",
		"title",
		"current_scene",
		"is_in_session",
		"created_at",
		"updated_at",
	)
	readonly_fields = ("created_at", "updated_at")


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
	list_display = ("sender", "guest_name", "party_asset", "sender_type", "room", "is_action", "is_roll", "created_at")
	list_filter = ("sender_type", "is_action", "is_roll", "created_at")
	search_fields = ("sender__username", "guest_name", "party_asset__name", "room__party__name", "content")
	readonly_fields = ("created_at",)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
	list_display = ("user", "display_name", "theme", "avatar_icon", "updated_at")
	list_filter = ("theme", "avatar_icon")
	search_fields = ("user__username", "display_name", "bio")


@admin.register(CharacterKit)
class CharacterKitAdmin(admin.ModelAdmin):
	list_display = ("character_class", "recommended_race", "level", "recommended_hit_points", "recommended_armor_class")
	list_filter = ("character_class", "recommended_race", "level")
	fields = (
		"character_class",
		"recommended_race",
		"level",
		"recommended_strength",
		"recommended_dexterity",
		"recommended_constitution",
		"recommended_intelligence",
		"recommended_wisdom",
		"recommended_charisma",
		"recommended_armor_class",
		"recommended_hit_points",
		"description",
	)


@admin.register(LevelupRecommendation)
class LevelupRecommendationAdmin(admin.ModelAdmin):
	list_display = ("character_class", "level", "recommended_attribute", "hit_points_increase")
	list_filter = ("character_class", "level")
	search_fields = ("character_class", "recommended_attribute")

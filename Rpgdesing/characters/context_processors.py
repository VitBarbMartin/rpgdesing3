from .models import UserProfile


THEME_PRESETS = {
	"ember": {"label": "Ember", "primary": "#7a3b1f"},
	"emerald": {"label": "Emerald", "primary": "#1f6f4a"},
	"midnight": {"label": "Midnight", "primary": "#24324a"},
	"parchment": {"label": "Parchment", "primary": "#8b6914"},
}


def user_profile_context(request):
	if not request.user.is_authenticated:
		return {
			"user_profile": None,
			"theme_name": "ember",
			"theme_primary": THEME_PRESETS["ember"]["primary"],
		}

	profile, _ = UserProfile.objects.get_or_create(user=request.user)
	theme = THEME_PRESETS.get(profile.theme, THEME_PRESETS["ember"])
	return {
		"user_profile": profile,
		"theme_name": profile.theme,
		"theme_primary": theme["primary"],
	}
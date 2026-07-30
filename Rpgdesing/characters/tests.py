from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from unittest.mock import patch

from .models import Character, CharacterKit, Party, PartyInitiativeEntry, PartyMember
from .forms import CallOfCthulhuCharacterForm, Tormenta20CharacterForm, CharacterForm
from .utils import roll_dice_expression


class DiceRollTests(TestCase):

	def test_roll_dice_supports_d20_shorthand(self):
		with patch("characters.utils.random.randint", return_value=17):
			result = roll_dice_expression("d20")

		self.assertIsNotNone(result)
		self.assertEqual(result["quantity"], 1)
		self.assertEqual(result["sides"], 20)
		self.assertEqual(result["modifier"], 0)
		self.assertEqual(result["results"], [17])
		self.assertEqual(result["total"], 17)

	def test_roll_dice_supports_positive_modifier(self):
		with patch("characters.utils.random.randint", side_effect=[4, 6]):
			result = roll_dice_expression("2d6+3")

		self.assertIsNotNone(result)
		self.assertEqual(result["quantity"], 2)
		self.assertEqual(result["sides"], 6)
		self.assertEqual(result["modifier"], 3)
		self.assertEqual(result["results"], [4, 6])
		self.assertEqual(result["total"], 13)

	def test_roll_dice_rejects_invalid_expression(self):
		self.assertIsNone(roll_dice_expression("2x6"))


class CharacterAccessTests(TestCase):
	def setUp(self):
		User = get_user_model()
		self.owner = User.objects.create_user(username="owner", password="pass12345")
		self.master = User.objects.create_user(username="master", password="pass12345")
		self.other = User.objects.create_user(username="other", password="pass12345")
		self.party = Party.objects.create(name="Mesa", game_master=self.master)
		self.character = Character.objects.create(
			owner=self.owner,
			name="Arthos",
			race="human",
			character_class="fighter",
			alignment="tn",
			level=1,
			strength=12,
			dexterity=11,
			constitution=12,
			intelligence=10,
			wisdom=10,
			charisma=10,
			max_hit_points=12,
			current_hit_points=12,
			armor_class=15,
		)
		PartyMember.objects.create(party=self.party, user=self.owner, character=self.character)

	def test_master_can_view_member_character(self):
		self.client.login(username="master", password="pass12345")
		response = self.client.get(reverse("characters:detail", kwargs={"pk": self.character.pk}))
		self.assertEqual(response.status_code, 200)
		self.assertFalse(response.context["can_edit_character"])

	def test_other_player_cannot_view_character(self):
		self.client.login(username="other", password="pass12345")
		response = self.client.get(reverse("characters:detail", kwargs={"pk": self.character.pk}))
		self.assertEqual(response.status_code, 403)


class CharacterKitTests(TestCase):

	def test_apply_starting_kit_prefers_matching_race(self):
		owner = get_user_model().objects.create_user(username="kit-owner", password="pass12345")
		CharacterKit.objects.create(
			character_class="fighter",
			recommended_race="human",
			recommended_strength=16,
			recommended_dexterity=12,
			recommended_constitution=14,
			recommended_intelligence=10,
			recommended_wisdom=10,
			recommended_charisma=10,
			recommended_armor_class=17,
			recommended_hit_points=13,
		)
		CharacterKit.objects.create(
			character_class="fighter",
			recommended_race="elf",
			recommended_strength=18,
			recommended_dexterity=16,
			recommended_constitution=15,
			recommended_intelligence=10,
			recommended_wisdom=10,
			recommended_charisma=10,
			recommended_armor_class=18,
			recommended_hit_points=14,
		)
		character = Character.objects.create(
			owner=owner,
			name="Base",
			race="human",
			character_class="fighter",
			alignment="tn",
			level=1,
			strength=10,
			dexterity=10,
			constitution=10,
			intelligence=10,
			wisdom=10,
			charisma=10,
			max_hit_points=10,
			current_hit_points=10,
			armor_class=10,
		)

		character.apply_starting_kit()
		character.refresh_from_db()

		self.assertEqual(character.strength, 16)
		self.assertEqual(character.dexterity, 12)
		self.assertEqual(character.armor_class, 17)
		self.assertEqual(character.current_hit_points, 13)


class InitiativeTrackingTests(TestCase):

	def setUp(self):
		User = get_user_model()
		self.owner = User.objects.create_user(username="hero", password="pass12345")
		self.master = User.objects.create_user(username="gm", password="pass12345")
		self.party = Party.objects.create(name="Mesa", game_master=self.master)
		self.character = Character.objects.create(
			owner=self.owner,
			name="Lia",
			race="human",
			character_class="fighter",
			alignment="tn",
			level=1,
			strength=12,
			dexterity=14,
			constitution=12,
			intelligence=10,
			wisdom=10,
			charisma=10,
			max_hit_points=12,
			current_hit_points=12,
			armor_class=15,
			initiative_bonus=2,
		)
		PartyMember.objects.create(party=self.party, user=self.owner, character=self.character)

	def test_initiative_command_creates_tracker_entry(self):
		self.client.login(username="hero", password="pass12345")
		with patch("characters.utils.random.randint", return_value=15):
			response = self.client.post(
				reverse("characters:chat-send", kwargs={"party_pk": self.party.pk}),
				{"content": "/initiative"},
			)

		self.assertEqual(response.status_code, 200)
		self.assertTrue(response.json()["success"])
		self.assertEqual(PartyInitiativeEntry.objects.count(), 1)
		entry = PartyInitiativeEntry.objects.first()
		self.assertEqual(entry.roll_total, 17)
		self.assertEqual(entry.roll_modifier, 2)


class CharacterSystemFormTests(TestCase):

	def test_cthulhu_form_changes_name_label(self):
		form = CallOfCthulhuCharacterForm()
		self.assertEqual(form.fields["name"].label, "Nome do Investigador")
		self.assertNotIn("starting_kit", form.visible_field_names)
		self.assertEqual(form.system_defaults["system_data"]["system"], "cthulhu")
		self.assertIn("highlights", form.system_defaults["system_data"])
		self.assertIn("resources", form.system_defaults["system_data"])

	def test_tormenta_form_changes_name_label(self):
		form = Tormenta20CharacterForm()
		self.assertEqual(form.fields["name"].label, "Nome do Herói")
		self.assertEqual(form.system_key, "tormenta20")
		self.assertEqual(form.system_defaults["system_data"]["system"], "tormenta20")
		self.assertIn("highlights", form.system_defaults["system_data"])
		self.assertIn("resources", form.system_defaults["system_data"])

	def test_dnd_form_keeps_starter_kit(self):
		form = CharacterForm()
		self.assertIn("starting_kit", form.visible_field_names)

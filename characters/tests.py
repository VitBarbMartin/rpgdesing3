from django.test import TestCase
from django.urls import reverse

from .models import Character, ability_modifier


class AbilityModifierTest(TestCase):
    def test_modifier_10_is_0(self):
        self.assertEqual(ability_modifier(10), 0)

    def test_modifier_8_is_minus1(self):
        self.assertEqual(ability_modifier(8), -1)

    def test_modifier_20_is_5(self):
        self.assertEqual(ability_modifier(20), 5)

    def test_modifier_1_is_minus5(self):
        self.assertEqual(ability_modifier(1), -5)


class CharacterModelTest(TestCase):
    def setUp(self):
        self.character = Character.objects.create(
            name='Aragorn',
            char_class='Fighter',
            level=5,
            race='Human',
            alignment='LG',
            strength=18,
            dexterity=14,
            constitution=16,
            intelligence=12,
            wisdom=13,
            charisma=15,
            proficiency_bonus=3,
            prof_str_save=True,
            prof_athletics=True,
            max_hit_points=52,
            current_hit_points=52,
            armor_class=17,
            speed=30,
        )

    def test_str(self):
        self.assertEqual(str(self.character), 'Aragorn — Fighter 5')

    def test_str_modifier(self):
        self.assertEqual(self.character.str_modifier, 4)  # 18 → +4

    def test_dex_modifier(self):
        self.assertEqual(self.character.dex_modifier, 2)

    def test_con_modifier(self):
        self.assertEqual(self.character.con_modifier, 3)

    def test_proficient_saving_throw(self):
        # STR save with proficiency: +4 + 3 = +7
        self.assertEqual(self.character.str_save, 7)

    def test_non_proficient_saving_throw(self):
        # DEX save without proficiency: +2 + 0 = +2
        self.assertEqual(self.character.dex_save, 2)

    def test_proficient_skill(self):
        # Athletics (STR) with proficiency: +4 + 3 = +7
        self.assertEqual(self.character.athletics, 7)

    def test_non_proficient_skill(self):
        # Acrobatics (DEX) without proficiency: +2 + 0 = +2
        self.assertEqual(self.character.acrobatics, 2)

    def test_passive_perception(self):
        # Passive perception = 10 + perception bonus
        # Perception (WIS) without proficiency: (13-10)//2 = 1
        self.assertEqual(self.character.passive_perception, 11)


class CharacterViewsTest(TestCase):
    def setUp(self):
        self.character = Character.objects.create(
            name='Gandalf',
            char_class='Wizard',
            level=20,
            race='Human',
            alignment='NG',
            strength=10,
            dexterity=12,
            constitution=14,
            intelligence=20,
            wisdom=18,
            charisma=16,
        )

    def test_list_view(self):
        response = self.client.get(reverse('character_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gandalf')

    def test_detail_view(self):
        response = self.client.get(reverse('character_detail', args=[self.character.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gandalf')
        self.assertContains(response, 'Wizard')

    def test_create_view_get(self):
        response = self.client.get(reverse('character_create'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create')

    def test_create_view_post(self):
        data = {
            'name': 'Legolas',
            'char_class': 'Ranger',
            'level': 10,
            'race': 'Elf',
            'alignment': 'CG',
            'experience_points': 64000,
            'strength': 12,
            'dexterity': 20,
            'constitution': 14,
            'intelligence': 13,
            'wisdom': 14,
            'charisma': 12,
            'armor_class': 16,
            'initiative': 5,
            'speed': 35,
            'max_hit_points': 80,
            'current_hit_points': 80,
            'temporary_hit_points': 0,
            'hit_dice': 'd10',
            'death_save_successes': 0,
            'death_save_failures': 0,
            'proficiency_bonus': 4,
            'prof_str_save': False,
            'prof_dex_save': True,
            'prof_con_save': False,
            'prof_int_save': False,
            'prof_wis_save': True,
            'prof_cha_save': False,
            'copper': 0,
            'silver': 0,
            'electrum': 0,
            'gold': 100,
            'platinum': 0,
            # Formset management form
            'attacks-TOTAL_FORMS': '3',
            'attacks-INITIAL_FORMS': '0',
            'attacks-MIN_NUM_FORMS': '0',
            'attacks-MAX_NUM_FORMS': '1000',
            # Empty extra forms
            'attacks-0-name': '',
            'attacks-0-attack_bonus': '',
            'attacks-0-damage_dice': '',
            'attacks-0-damage_type': '',
            'attacks-1-name': '',
            'attacks-1-attack_bonus': '',
            'attacks-1-damage_dice': '',
            'attacks-1-damage_type': '',
            'attacks-2-name': '',
            'attacks-2-attack_bonus': '',
            'attacks-2-damage_dice': '',
            'attacks-2-damage_type': '',
        }
        response = self.client.post(reverse('character_create'), data)
        self.assertEqual(Character.objects.filter(name='Legolas').count(), 1)

    def test_edit_view_get(self):
        response = self.client.get(reverse('character_edit', args=[self.character.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gandalf')

    def test_delete_view_get(self):
        response = self.client.get(reverse('character_delete', args=[self.character.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gandalf')

    def test_delete_view_post(self):
        pk = self.character.pk
        response = self.client.post(reverse('character_delete', args=[pk]))
        self.assertRedirects(response, reverse('character_list'))
        self.assertEqual(Character.objects.filter(pk=pk).count(), 0)


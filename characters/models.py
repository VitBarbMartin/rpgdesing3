from django.db import models


ALIGNMENT_CHOICES = [
    ('LG', 'Lawful Good'),
    ('NG', 'Neutral Good'),
    ('CG', 'Chaotic Good'),
    ('LN', 'Lawful Neutral'),
    ('TN', 'True Neutral'),
    ('CN', 'Chaotic Neutral'),
    ('LE', 'Lawful Evil'),
    ('NE', 'Neutral Evil'),
    ('CE', 'Chaotic Evil'),
]

RACE_CHOICES = [
    ('Human', 'Human'),
    ('Elf', 'Elf'),
    ('Dwarf', 'Dwarf'),
    ('Halfling', 'Halfling'),
    ('Gnome', 'Gnome'),
    ('Half-Elf', 'Half-Elf'),
    ('Half-Orc', 'Half-Orc'),
    ('Tiefling', 'Tiefling'),
    ('Dragonborn', 'Dragonborn'),
    ('Other', 'Other'),
]

CLASS_CHOICES = [
    ('Barbarian', 'Barbarian'),
    ('Bard', 'Bard'),
    ('Cleric', 'Cleric'),
    ('Druid', 'Druid'),
    ('Fighter', 'Fighter'),
    ('Monk', 'Monk'),
    ('Paladin', 'Paladin'),
    ('Ranger', 'Ranger'),
    ('Rogue', 'Rogue'),
    ('Sorcerer', 'Sorcerer'),
    ('Warlock', 'Warlock'),
    ('Wizard', 'Wizard'),
]

DICE_CHOICES = [
    ('d4', 'd4'),
    ('d6', 'd6'),
    ('d8', 'd8'),
    ('d10', 'd10'),
    ('d12', 'd12'),
    ('d20', 'd20'),
]


def ability_modifier(score):
    """Return the D&D ability modifier for a given ability score."""
    return (score - 10) // 2


class Character(models.Model):
    # Basic Info
    name = models.CharField(max_length=100)
    char_class = models.CharField(max_length=50, choices=CLASS_CHOICES, verbose_name='Class')
    level = models.PositiveSmallIntegerField(default=1)
    background = models.CharField(max_length=100, blank=True)
    race = models.CharField(max_length=50, choices=RACE_CHOICES, default='Human')
    alignment = models.CharField(max_length=2, choices=ALIGNMENT_CHOICES, default='TN')
    experience_points = models.PositiveIntegerField(default=0)

    # Ability Scores
    strength = models.PositiveSmallIntegerField(default=10)
    dexterity = models.PositiveSmallIntegerField(default=10)
    constitution = models.PositiveSmallIntegerField(default=10)
    intelligence = models.PositiveSmallIntegerField(default=10)
    wisdom = models.PositiveSmallIntegerField(default=10)
    charisma = models.PositiveSmallIntegerField(default=10)

    # Combat
    armor_class = models.SmallIntegerField(default=10)
    initiative = models.SmallIntegerField(default=0)
    speed = models.PositiveSmallIntegerField(default=30)
    max_hit_points = models.PositiveSmallIntegerField(default=10)
    current_hit_points = models.SmallIntegerField(default=10)
    temporary_hit_points = models.SmallIntegerField(default=0)
    hit_dice = models.CharField(max_length=5, choices=DICE_CHOICES, default='d8')

    # Death saves
    death_save_successes = models.PositiveSmallIntegerField(default=0)
    death_save_failures = models.PositiveSmallIntegerField(default=0)

    # Proficiency
    proficiency_bonus = models.SmallIntegerField(default=2)

    # Saving throw proficiencies (checkboxes)
    prof_str_save = models.BooleanField(default=False)
    prof_dex_save = models.BooleanField(default=False)
    prof_con_save = models.BooleanField(default=False)
    prof_int_save = models.BooleanField(default=False)
    prof_wis_save = models.BooleanField(default=False)
    prof_cha_save = models.BooleanField(default=False)

    # Skills proficiencies
    prof_acrobatics = models.BooleanField(default=False)
    prof_animal_handling = models.BooleanField(default=False)
    prof_arcana = models.BooleanField(default=False)
    prof_athletics = models.BooleanField(default=False)
    prof_deception = models.BooleanField(default=False)
    prof_history = models.BooleanField(default=False)
    prof_insight = models.BooleanField(default=False)
    prof_intimidation = models.BooleanField(default=False)
    prof_investigation = models.BooleanField(default=False)
    prof_medicine = models.BooleanField(default=False)
    prof_nature = models.BooleanField(default=False)
    prof_perception = models.BooleanField(default=False)
    prof_performance = models.BooleanField(default=False)
    prof_persuasion = models.BooleanField(default=False)
    prof_religion = models.BooleanField(default=False)
    prof_sleight_of_hand = models.BooleanField(default=False)
    prof_stealth = models.BooleanField(default=False)
    prof_survival = models.BooleanField(default=False)

    # Personality
    personality_traits = models.TextField(blank=True)
    ideals = models.TextField(blank=True)
    bonds = models.TextField(blank=True)
    flaws = models.TextField(blank=True)

    # Features & Equipment
    features_and_traits = models.TextField(blank=True)
    equipment = models.TextField(blank=True)
    other_proficiencies_and_languages = models.TextField(blank=True)

    # Currency
    copper = models.PositiveIntegerField(default=0)
    silver = models.PositiveIntegerField(default=0)
    electrum = models.PositiveIntegerField(default=0)
    gold = models.PositiveIntegerField(default=0)
    platinum = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} — {self.char_class} {self.level}"

    # --- Ability modifier properties ---
    @property
    def str_modifier(self):
        return ability_modifier(self.strength)

    @property
    def dex_modifier(self):
        return ability_modifier(self.dexterity)

    @property
    def con_modifier(self):
        return ability_modifier(self.constitution)

    @property
    def int_modifier(self):
        return ability_modifier(self.intelligence)

    @property
    def wis_modifier(self):
        return ability_modifier(self.wisdom)

    @property
    def cha_modifier(self):
        return ability_modifier(self.charisma)

    # --- Saving throws ---
    def _save_bonus(self, modifier, proficient):
        return modifier + (self.proficiency_bonus if proficient else 0)

    @property
    def str_save(self):
        return self._save_bonus(self.str_modifier, self.prof_str_save)

    @property
    def dex_save(self):
        return self._save_bonus(self.dex_modifier, self.prof_dex_save)

    @property
    def con_save(self):
        return self._save_bonus(self.con_modifier, self.prof_con_save)

    @property
    def int_save(self):
        return self._save_bonus(self.int_modifier, self.prof_int_save)

    @property
    def wis_save(self):
        return self._save_bonus(self.wis_modifier, self.prof_wis_save)

    @property
    def cha_save(self):
        return self._save_bonus(self.cha_modifier, self.prof_cha_save)

    # --- Skill bonuses ---
    def _skill_bonus(self, modifier, proficient):
        return modifier + (self.proficiency_bonus if proficient else 0)

    @property
    def acrobatics(self):
        return self._skill_bonus(self.dex_modifier, self.prof_acrobatics)

    @property
    def animal_handling(self):
        return self._skill_bonus(self.wis_modifier, self.prof_animal_handling)

    @property
    def arcana(self):
        return self._skill_bonus(self.int_modifier, self.prof_arcana)

    @property
    def athletics(self):
        return self._skill_bonus(self.str_modifier, self.prof_athletics)

    @property
    def deception(self):
        return self._skill_bonus(self.cha_modifier, self.prof_deception)

    @property
    def history(self):
        return self._skill_bonus(self.int_modifier, self.prof_history)

    @property
    def insight(self):
        return self._skill_bonus(self.wis_modifier, self.prof_insight)

    @property
    def intimidation(self):
        return self._skill_bonus(self.cha_modifier, self.prof_intimidation)

    @property
    def investigation(self):
        return self._skill_bonus(self.int_modifier, self.prof_investigation)

    @property
    def medicine(self):
        return self._skill_bonus(self.wis_modifier, self.prof_medicine)

    @property
    def nature(self):
        return self._skill_bonus(self.int_modifier, self.prof_nature)

    @property
    def perception(self):
        return self._skill_bonus(self.wis_modifier, self.prof_perception)

    @property
    def performance(self):
        return self._skill_bonus(self.cha_modifier, self.prof_performance)

    @property
    def persuasion(self):
        return self._skill_bonus(self.cha_modifier, self.prof_persuasion)

    @property
    def religion(self):
        return self._skill_bonus(self.int_modifier, self.prof_religion)

    @property
    def sleight_of_hand(self):
        return self._skill_bonus(self.dex_modifier, self.prof_sleight_of_hand)

    @property
    def stealth(self):
        return self._skill_bonus(self.dex_modifier, self.prof_stealth)

    @property
    def survival(self):
        return self._skill_bonus(self.wis_modifier, self.prof_survival)

    @property
    def passive_perception(self):
        return 10 + self.perception


class Attack(models.Model):
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='attacks')
    name = models.CharField(max_length=100)
    attack_bonus = models.SmallIntegerField(default=0)
    damage_dice = models.CharField(max_length=20, help_text='e.g. 1d8, 2d6+3')
    damage_type = models.CharField(max_length=50, blank=True, help_text='e.g. Slashing, Piercing, Fire')

    def __str__(self):
        return f"{self.name} ({self.damage_dice} {self.damage_type})"

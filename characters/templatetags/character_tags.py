from django import template

register = template.Library()


@register.filter
def ability_score_list(character):
    """Return list of (label, score, modifier) tuples for the 6 ability scores."""
    return [
        ('Strength', character.strength, character.str_modifier),
        ('Dexterity', character.dexterity, character.dex_modifier),
        ('Constitution', character.constitution, character.con_modifier),
        ('Intelligence', character.intelligence, character.int_modifier),
        ('Wisdom', character.wisdom, character.wis_modifier),
        ('Charisma', character.charisma, character.cha_modifier),
    ]


@register.filter
def saving_throws_list(character):
    """Return list of (label, value, proficient) tuples for saving throws."""
    return [
        ('Strength', character.str_save, character.prof_str_save),
        ('Dexterity', character.dex_save, character.prof_dex_save),
        ('Constitution', character.con_save, character.prof_con_save),
        ('Intelligence', character.int_save, character.prof_int_save),
        ('Wisdom', character.wis_save, character.prof_wis_save),
        ('Charisma', character.cha_save, character.prof_cha_save),
    ]


@register.filter
def skills_list(character):
    """Return list of (label, value, proficient) tuples for all skills."""
    return [
        ('Acrobatics (DEX)', character.acrobatics, character.prof_acrobatics),
        ('Animal Handling (WIS)', character.animal_handling, character.prof_animal_handling),
        ('Arcana (INT)', character.arcana, character.prof_arcana),
        ('Athletics (STR)', character.athletics, character.prof_athletics),
        ('Deception (CHA)', character.deception, character.prof_deception),
        ('History (INT)', character.history, character.prof_history),
        ('Insight (WIS)', character.insight, character.prof_insight),
        ('Intimidation (CHA)', character.intimidation, character.prof_intimidation),
        ('Investigation (INT)', character.investigation, character.prof_investigation),
        ('Medicine (WIS)', character.medicine, character.prof_medicine),
        ('Nature (INT)', character.nature, character.prof_nature),
        ('Perception (WIS)', character.perception, character.prof_perception),
        ('Performance (CHA)', character.performance, character.prof_performance),
        ('Persuasion (CHA)', character.persuasion, character.prof_persuasion),
        ('Religion (INT)', character.religion, character.prof_religion),
        ('Sleight of Hand (DEX)', character.sleight_of_hand, character.prof_sleight_of_hand),
        ('Stealth (DEX)', character.stealth, character.prof_stealth),
        ('Survival (WIS)', character.survival, character.prof_survival),
    ]

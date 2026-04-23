from django import forms
from django.forms import inlineformset_factory, BaseInlineFormSet

from .models import Character, Attack


class CharacterForm(forms.ModelForm):
    class Meta:
        model = Character
        fields = [
            # Basic Info
            'name', 'char_class', 'level', 'background', 'race', 'alignment', 'experience_points',
            # Ability Scores
            'strength', 'dexterity', 'constitution', 'intelligence', 'wisdom', 'charisma',
            # Combat
            'armor_class', 'initiative', 'speed',
            'max_hit_points', 'current_hit_points', 'temporary_hit_points', 'hit_dice',
            'death_save_successes', 'death_save_failures',
            # Proficiency
            'proficiency_bonus',
            # Saving throw proficiencies
            'prof_str_save', 'prof_dex_save', 'prof_con_save',
            'prof_int_save', 'prof_wis_save', 'prof_cha_save',
            # Skills
            'prof_acrobatics', 'prof_animal_handling', 'prof_arcana', 'prof_athletics',
            'prof_deception', 'prof_history', 'prof_insight', 'prof_intimidation',
            'prof_investigation', 'prof_medicine', 'prof_nature', 'prof_perception',
            'prof_performance', 'prof_persuasion', 'prof_religion', 'prof_sleight_of_hand',
            'prof_stealth', 'prof_survival',
            # Personality
            'personality_traits', 'ideals', 'bonds', 'flaws',
            # Features & Equipment
            'features_and_traits', 'equipment', 'other_proficiencies_and_languages',
            # Currency
            'copper', 'silver', 'electrum', 'gold', 'platinum',
        ]
        widgets = {
            'personality_traits': forms.Textarea(attrs={'rows': 3}),
            'ideals': forms.Textarea(attrs={'rows': 3}),
            'bonds': forms.Textarea(attrs={'rows': 3}),
            'flaws': forms.Textarea(attrs={'rows': 3}),
            'features_and_traits': forms.Textarea(attrs={'rows': 5}),
            'equipment': forms.Textarea(attrs={'rows': 5}),
            'other_proficiencies_and_languages': forms.Textarea(attrs={'rows': 4}),
        }


class AttackForm(forms.ModelForm):
    class Meta:
        model = Attack
        fields = ['name', 'attack_bonus', 'damage_dice', 'damage_type']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make all fields not required so empty extra rows are skipped
        for field in self.fields.values():
            field.required = False


class BaseAttackFormSet(BaseInlineFormSet):
    def save_new_objects(self, commit=True):
        self.new_objects = []
        for form in self.extra_forms:
            if not form.has_changed():
                continue
            # Skip forms where name is empty (truly blank row)
            if not form.cleaned_data.get('name'):
                continue
            if self.can_delete and self._should_delete_form(form):
                continue
            self.new_objects.append(self.save_new(form, commit=commit))
            if not commit:
                self.saved_forms.append(form)
        return self.new_objects


AttackFormSet = inlineformset_factory(
    Character,
    Attack,
    form=AttackForm,
    formset=BaseAttackFormSet,
    fields=['name', 'attack_bonus', 'damage_dice', 'damage_type'],
    extra=3,
    can_delete=True,
)

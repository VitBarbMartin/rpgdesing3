import json

from django import forms

from .models import Character, CharacterKit, Party, PartyAsset, ChatMessage, UserProfile


CHARACTER_SYSTEM_PRESETS = {
    "dnd_fighter": {
        "label": "D&D 5e - Guerreiro equilibrado",
        "system_type": "dnd5e",
        "system_data": {
            "system": "dnd5e",
            "role": "frontline",
            "recommended_play": "Combate físico e proteção do grupo",
        },
        "values": {
            "race": "human",
            "character_class": "fighter",
            "alignment": "tn",
            "level": 1,
            "strength": 15,
            "dexterity": 14,
            "constitution": 14,
            "intelligence": 10,
            "wisdom": 11,
            "charisma": 10,
            "max_hit_points": 12,
            "current_hit_points": 12,
            "armor_class": 16,
            "initiative_bonus": 2,
            "speed": 30,
        },
    },
    "cthulhu_investigator": {
        "label": "Call of Cthulhu - Investigador",
        "system_type": "cthulhu",
        "system_data": {
            "system": "cthulhu",
            "summary": "Investigador resistente, focado em pistas, sobrevivência e sanidade.",
            "highlights": ["Horror investigativo", "Controle de sanidade", "Leitura de pistas"],
            "attributes": {
                "forca": 50,
                "destreza": 60,
                "constituicao": 50,
                "inteligencia": 65,
                "aparencia": 55,
                "poder": 60,
                "educacao": 70,
                "sanidade": 60,
                "sorte": 50,
            },
            "resources": {
                "hp": 10,
                "mp": 12,
                "sanity": 60,
                "luck": 50,
                "movimento": 8,
            },
            "skills": ["Lutar", "Persuasão", "Biblioteconomia", "Ocultismo"],
            "sheet_notes": "Base pronta para investigadores. Ajuste ocupação, perícias e recursos ao cenário.",
        },
        "values": {
            "race": "human",
            "character_class": "rogue",
            "alignment": "tn",
            "level": 1,
            "strength": 10,
            "dexterity": 12,
            "constitution": 10,
            "intelligence": 14,
            "wisdom": 13,
            "charisma": 12,
            "max_hit_points": 10,
            "current_hit_points": 10,
            "armor_class": 10,
            "initiative_bonus": 1,
            "speed": 30,
        },
    },
    "tormenta20_hero": {
        "label": "Tormenta20 - Herói de Campanha",
        "system_type": "tormenta20",
        "system_data": {
            "system": "tormenta20",
            "summary": "Herói de linha de frente pronto para campanhas de fantasia heróica.",
            "highlights": ["Combate marcial", "Base versátil", "Progressão de grupo"],
            "attributes": {
                "forca": 16,
                "destreza": 14,
                "constituicao": 14,
                "inteligencia": 12,
                "sabedoria": 12,
                "carisma": 10,
            },
            "resources": {
                "pv": 18,
                "pm": 4,
                "defesa": 15,
                "deslocamento": 30,
            },
            "skills": ["Percepção", "Luta", "Fortitude", "Iniciativa"],
            "sheet_notes": "Use como base para guerreiro, paladino, bárbaro ou outra classe de combate.",
        },
        "values": {
            "race": "human",
            "character_class": "fighter",
            "alignment": "tn",
            "level": 1,
            "strength": 16,
            "dexterity": 14,
            "constitution": 14,
            "intelligence": 12,
            "wisdom": 12,
            "charisma": 10,
            "max_hit_points": 18,
            "current_hit_points": 18,
            "armor_class": 15,
            "initiative_bonus": 2,
            "speed": 30,
        },
    },
}


class CharacterForm(forms.ModelForm):
    system_key = "dnd5e"
    system_label = "D&D 5e"
    form_description = "Ficha padrão de D&D 5e com kit inicial opcional."
    visible_field_names = [
        "system_type",
        "name",
        "race",
        "character_class",
        "alignment",
        "background",
        "level",
        "experience",
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma",
        "max_hit_points",
        "current_hit_points",
        "armor_class",
        "initiative_bonus",
        "speed",
        "notes",
        "starting_kit",
    ]
    field_label_overrides = {
        "name": "Nome do Personagem",
    }
    starting_kit_enabled = True

    ability_fields = (
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma",
    )

    starting_kit = forms.ModelChoiceField(
        queryset=CharacterKit.objects.none(),
        required=False,
        label="Base pronta",
        help_text="Escolha uma base de classe e raça para preencher a ficha automaticamente.",
    )

    character_preset = forms.ChoiceField(
        required=False,
        label="Preset de sistema",
        choices=[("", "Criar manualmente")] + [(key, preset["label"]) for key, preset in CHARACTER_SYSTEM_PRESETS.items()],
        help_text="Escolhe um pacote inicial para D&D 5e, Call of Cthulhu ou Tormenta20.",
    )
    character_system_data = forms.CharField(required=False, widget=forms.HiddenInput())

    class Meta:
        model = Character
        fields = [
            "system_type",
            "name",
            "race",
            "character_class",
            "alignment",
            "background",
            "level",
            "experience",
            "strength",
            "dexterity",
            "constitution",
            "intelligence",
            "wisdom",
            "charisma",
            "max_hit_points",
            "current_hit_points",
            "armor_class",
            "initiative_bonus",
            "speed",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["system_type"].widget = forms.HiddenInput()
        self.fields["character_preset"].widget = forms.HiddenInput()
        self.fields["character_system_data"].widget = forms.HiddenInput()

        if not self.starting_kit_enabled and "starting_kit" in self.fields:
            self.fields["starting_kit"].widget = forms.HiddenInput()
        elif "starting_kit" in self.fields:
            self.fields["starting_kit"].queryset = CharacterKit.objects.filter(
                level=1,
                recommended_race__gt="",
            ).order_by(
                "character_class",
                "recommended_race",
            )

        self.fields["system_type"].initial = self.system_key

        self.fields["character_system_data"].initial = json.dumps(
            self.instance.system_data or {},
            ensure_ascii=False,
        )

        for field_name, label in self.field_label_overrides.items():
            if field_name in self.fields:
                self.fields[field_name].label = label

        for field_name, label in getattr(self, "field_help_overrides", {}).items():
            if field_name in self.fields:
                self.fields[field_name].help_text = label

        for field_name in self.ability_fields:
            field = self.fields[field_name]
            field.widget.attrs.update(
                {
                    "min": 3,
                    "max": 18,
                    "step": 1,
                    "inputmode": "numeric",
                    "data-ability-score": "true",
                }
            )
            field.help_text = "Valor entre 3 e 18."

        if self.starting_kit_enabled and self.instance.pk and self.instance.level == 1:
            matching_kit = CharacterKit.objects.filter(
                character_class=self.instance.character_class,
                level=1,
                recommended_race=self.instance.race,
            ).first()
            if not matching_kit:
                matching_kit = CharacterKit.objects.filter(
                    character_class=self.instance.character_class,
                    level=1,
                    recommended_race__gt="",
                ).first()
            if matching_kit:
                self.initial["starting_kit"] = matching_kit.pk

        if self.instance.pk:
            for preset_key, preset in CHARACTER_SYSTEM_PRESETS.items():
                if preset["system_type"] == self.instance.system_type:
                    self.initial["character_preset"] = preset_key
                    break

        if not self.instance.pk:
            self._apply_system_defaults_to_initial()

    def _apply_system_defaults_to_initial(self):
        defaults = getattr(self, "system_defaults", {})
        for field_name, value in defaults.items():
            self.initial.setdefault(field_name, value)

    def clean_level(self):
        value = self.cleaned_data["level"]
        if value < 1 or value > 20:
            raise forms.ValidationError("O nível deve estar entre 1 e 20.")
        return value

    def clean(self):
        cleaned_data = super().clean()
        system_type = cleaned_data.get("system_type")
        starting_kit = cleaned_data.get("starting_kit")
        current_hp = cleaned_data.get("current_hit_points")
        max_hp = cleaned_data.get("max_hit_points")
        preset_key = cleaned_data.get("character_preset")
        preset = CHARACTER_SYSTEM_PRESETS.get(preset_key or "")
        if preset:
            cleaned_data["system_type"] = preset["system_type"]
            for field_name, value in preset["values"].items():
                cleaned_data[field_name] = value
            cleaned_data["system_data"] = preset["system_data"]
            starting_kit = None
            system_type = preset["system_type"]

        if system_type != "dnd5e":
            cleaned_data["starting_kit"] = None

        if (
            starting_kit is None
            and current_hp is not None
            and max_hp is not None
            and current_hp > max_hp
        ):
            self.add_error("current_hit_points", "PV atual não pode ser maior que PV máximo.")

        for field in self.ability_fields:
            value = cleaned_data.get(field)
            if value is not None and (value < 3 or value > 18):
                self.add_error(field, "Atributos devem estar entre 3 e 18.")

        if system_type == "dnd5e":
            if not cleaned_data.get("race"):
                self.add_error("race", "Selecione uma raça para D&D 5e.")
            if not cleaned_data.get("character_class"):
                self.add_error("character_class", "Selecione uma classe para D&D 5e.")

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        starting_kit = self.cleaned_data.get("starting_kit")
        system_data = self.cleaned_data.get("system_data") or {}
        system_data_blob = self.cleaned_data.get("character_system_data")
        if system_data_blob:
            try:
                system_data = json.loads(system_data_blob)
            except json.JSONDecodeError:
                system_data = {}

        preset_key = self.cleaned_data.get("character_preset")
        preset = CHARACTER_SYSTEM_PRESETS.get(preset_key or "")
        if preset:
            instance.system_type = preset["system_type"]
            for field_name, value in preset["values"].items():
                setattr(instance, field_name, value)
            system_data = preset["system_data"]
        elif self.system_key != "dnd5e":
            instance.system_type = self.system_key
            for field_name, value in getattr(self, "system_defaults", {}).items():
                if field_name == "system_data":
                    continue
                if field_name in self.visible_field_names:
                    continue
                setattr(instance, field_name, value)
            system_data = getattr(self, "system_defaults", {}).get("system_data", system_data)

        if starting_kit:
            instance.character_class = starting_kit.character_class
            if starting_kit.recommended_race:
                instance.race = starting_kit.recommended_race
            instance.level = starting_kit.level
            instance.strength = max(instance.strength, starting_kit.recommended_strength)
            instance.dexterity = max(instance.dexterity, starting_kit.recommended_dexterity)
            instance.constitution = max(instance.constitution, starting_kit.recommended_constitution)
            instance.intelligence = max(instance.intelligence, starting_kit.recommended_intelligence)
            instance.wisdom = max(instance.wisdom, starting_kit.recommended_wisdom)
            instance.charisma = max(instance.charisma, starting_kit.recommended_charisma)
            instance.armor_class = starting_kit.recommended_armor_class
            instance.max_hit_points = starting_kit.recommended_hit_points
            instance.current_hit_points = starting_kit.recommended_hit_points

        instance.system_data = system_data

        if commit:
            instance.save()
            self.save_m2m()

        return instance


class CallOfCthulhuCharacterForm(CharacterForm):
    system_key = "cthulhu"
    system_label = "Call of Cthulhu"
    form_description = "Ficha simplificada para investigadores e cenários de horror."
    visible_field_names = [
        "system_type",
        "name",
        "background",
        "level",
        "experience",
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma",
        "max_hit_points",
        "current_hit_points",
        "armor_class",
        "initiative_bonus",
        "speed",
        "notes",
    ]
    field_label_overrides = {
        "name": "Nome do Investigador",
        "background": "Profissão / Ocupação",
        "notes": "Anotações do Caso",
    }
    starting_kit_enabled = False
    system_defaults = {
        "race": "",
        "character_class": "",
        "alignment": "tn",
        "level": 1,
        "strength": 10,
        "dexterity": 12,
        "constitution": 10,
        "intelligence": 14,
        "wisdom": 13,
        "charisma": 12,
        "max_hit_points": 10,
        "current_hit_points": 10,
        "armor_class": 10,
        "initiative_bonus": 1,
        "speed": 30,
        "system_data": {
            "system": "cthulhu",
            "summary": "Investigador pronto para foco em pistas, sobrevivência e sanidade.",
            "highlights": ["Sanidade em destaque", "Perícias investigativas", "Recursos limitados"],
            "attributes": {
                "forca": 50,
                "destreza": 60,
                "constituicao": 50,
                "inteligencia": 65,
                "aparencia": 55,
                "poder": 60,
                "educacao": 70,
                "sanidade": 60,
                "sorte": 50,
            },
            "resources": {
                "hp": 10,
                "mp": 12,
                "sanity": 60,
                "luck": 50,
                "movimento": 8,
            },
            "skills": ["Biblioteconomia", "Ocultismo", "Persuasão", "Lutar"],
            "sheet_notes": "Base focada em investigação, terror e resistência psicológica.",
        },
    }


class Tormenta20CharacterForm(CharacterForm):
    system_key = "tormenta20"
    system_label = "Tormenta20"
    form_description = "Ficha com foco em heróis de fantasia brasileira e progressão marcial/arcana."
    visible_field_names = [
        "system_type",
        "name",
        "race",
        "character_class",
        "background",
        "level",
        "experience",
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma",
        "max_hit_points",
        "current_hit_points",
        "armor_class",
        "initiative_bonus",
        "speed",
        "notes",
    ]
    field_label_overrides = {
        "name": "Nome do Herói",
        "race": "Raça / Origem",
        "character_class": "Classe",
        "background": "Histórico / Poder de Origem",
    }
    starting_kit_enabled = False
    system_defaults = {
        "race": "human",
        "character_class": "fighter",
        "alignment": "tn",
        "level": 1,
        "strength": 16,
        "dexterity": 14,
        "constitution": 14,
        "intelligence": 12,
        "wisdom": 12,
        "charisma": 10,
        "max_hit_points": 18,
        "current_hit_points": 18,
        "armor_class": 15,
        "initiative_bonus": 2,
        "speed": 30,
        "system_data": {
            "system": "tormenta20",
            "summary": "Herói de fantasia heroica com atributos e recursos para combate direto.",
            "highlights": ["Linha de frente", "Base agressiva", "Recursos simplificados"],
            "attributes": {
                "forca": 16,
                "destreza": 14,
                "constituicao": 14,
                "inteligencia": 12,
                "sabedoria": 12,
                "carisma": 10,
            },
            "resources": {
                "pv": 18,
                "pm": 4,
                "defesa": 15,
                "deslocamento": 30,
            },
            "skills": ["Percepção", "Luta", "Fortitude", "Iniciativa"],
            "sheet_notes": "Base pronta para classes marciais, mas fácil de ajustar para outras funções.",
        },
    }


SYSTEM_CHARACTER_FORMS = {
    "dnd5e": CharacterForm,
    "cthulhu": CallOfCthulhuCharacterForm,
    "tormenta20": Tormenta20CharacterForm,
}


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["display_name", "avatar_icon", "theme", "accent_color", "bio"]
        widgets = {
            "accent_color": forms.TextInput(attrs={"type": "color"}),
            "bio": forms.Textarea(attrs={"rows": 4}),
        }


class PartyForm(forms.ModelForm):
    """Formulário para criar/editar uma party."""
    class Meta:
        model = Party
        fields = [
            "name",
            "description",
            "campaign_world",
            "max_players",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Descrição da campanha..."}),
            "campaign_world": forms.TextInput(attrs={"placeholder": "Ex: Reinos Esquecidos, Eberron, etc..."}),
        }


class PartyJoinForm(forms.Form):
    """Formulário para entrar em uma party."""
    character = forms.ModelChoiceField(
        queryset=None,
        label="Escolha seu personagem",
        widget=forms.RadioSelect,
        help_text="Qual personagem você quer levar para esta campanha?"
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtra apenas personagens do usuário
        self.fields['character'].queryset = Character.objects.filter(owner=user)


class ChatMessageForm(forms.ModelForm):
    """Formulário para enviar mensagens no chat."""
    class Meta:
        model = ChatMessage
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Digite sua ação ou mensagem... (use /roll para dados, /action para ações)",
                "class": "form-control"
            }),
        }

    def clean_content(self):
        content = self.cleaned_data.get("content", "").strip()
        if not content:
            raise forms.ValidationError("A mensagem não pode estar vazia.")
        if len(content) > 2000:
            raise forms.ValidationError("A mensagem não pode ter mais de 2000 caracteres.")
        return content


class PartyAssetForm(forms.ModelForm):
    """Formulário para cadastrar personagens/NPCs/monstros pré-prontos."""

    class Meta:
        model = PartyAsset
        fields = [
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
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class PublicGuestJoinForm(forms.Form):
    """Formulário para entrar no chat público como convidado."""

    guest_name = forms.CharField(label="Seu nome", max_length=80)
    party_asset = forms.ModelChoiceField(
        queryset=PartyAsset.objects.none(),
        label="Personagem / NPC / Monstro",
        required=False,
    )

    def __init__(self, party, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["party_asset"].queryset = party.assets.filter(is_public_visible=True)

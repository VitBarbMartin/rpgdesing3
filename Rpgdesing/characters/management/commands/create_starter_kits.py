"""
Comando para criar kits iniciais padrão para todas as classes.
"""
from django.core.management.base import BaseCommand
from characters.models import Character, CharacterKit, LevelupRecommendation


class Command(BaseCommand):
    help = "Cria kits iniciais padrão para personagens nível 1"

    def handle(self, *args, **options):
        # Kits iniciais para nível 1
        kits_data = [
            {
                "class": "barbarian",
                "race": "half_orc",
                "strength": 15,
                "dexterity": 13,
                "constitution": 16,
                "intelligence": 8,
                "wisdom": 11,
                "charisma": 10,
                "ac": 12,
                "hp": 12,
                "desc": "Bárbaro feroz com foco em Força e Constituição"
            },
            {
                "class": "bard",
                "race": "half_elf",
                "strength": 10,
                "dexterity": 14,
                "constitution": 12,
                "intelligence": 12,
                "wisdom": 13,
                "charisma": 15,
                "ac": 13,
                "hp": 8,
                "desc": "Bardo carismático e ágil"
            },
            {
                "class": "cleric",
                "race": "dwarf",
                "strength": 13,
                "dexterity": 10,
                "constitution": 14,
                "intelligence": 10,
                "wisdom": 15,
                "charisma": 13,
                "ac": 16,
                "hp": 10,
                "desc": "Clérigo dedicado à fé e cura"
            },
            {
                "class": "druid",
                "race": "elf",
                "strength": 10,
                "dexterity": 11,
                "constitution": 12,
                "intelligence": 10,
                "wisdom": 15,
                "charisma": 12,
                "ac": 13,
                "hp": 9,
                "desc": "Druida conectado com a natureza"
            },
            {
                "class": "fighter",
                "race": "human",
                "strength": 15,
                "dexterity": 14,
                "constitution": 14,
                "intelligence": 10,
                "wisdom": 11,
                "charisma": 10,
                "ac": 17,
                "hp": 12,
                "desc": "Guerreiro experiente em combate"
            },
            {
                "class": "monk",
                "race": "human",
                "strength": 13,
                "dexterity": 15,
                "constitution": 12,
                "intelligence": 10,
                "wisdom": 14,
                "charisma": 10,
                "ac": 14,
                "hp": 9,
                "desc": "Monge disciplinado e rápido"
            },
            {
                "class": "paladin",
                "race": "dragonborn",
                "strength": 15,
                "dexterity": 10,
                "constitution": 13,
                "intelligence": 10,
                "wisdom": 13,
                "charisma": 14,
                "ac": 17,
                "hp": 11,
                "desc": "Paladino justo e poderoso"
            },
            {
                "class": "ranger",
                "race": "elf",
                "strength": 13,
                "dexterity": 15,
                "constitution": 13,
                "intelligence": 11,
                "wisdom": 14,
                "charisma": 10,
                "ac": 14,
                "hp": 11,
                "desc": "Patrulheiro rastreador da floresta"
            },
            {
                "class": "rogue",
                "race": "halfling",
                "strength": 10,
                "dexterity": 16,
                "constitution": 11,
                "intelligence": 12,
                "wisdom": 12,
                "charisma": 13,
                "ac": 15,
                "hp": 9,
                "desc": "Ladino ágil e astuto"
            },
            {
                "class": "sorcerer",
                "race": "tiefling",
                "strength": 10,
                "dexterity": 12,
                "constitution": 13,
                "intelligence": 11,
                "wisdom": 12,
                "charisma": 15,
                "ac": 12,
                "hp": 9,
                "desc": "Feiticeiro com magia inata"
            },
            {
                "class": "warlock",
                "race": "tiefling",
                "strength": 10,
                "dexterity": 12,
                "constitution": 12,
                "intelligence": 12,
                "wisdom": 13,
                "charisma": 15,
                "ac": 12,
                "hp": 9,
                "desc": "Bruxo que fez um pacto arcano"
            },
            {
                "class": "wizard",
                "race": "elf",
                "strength": 8,
                "dexterity": 12,
                "constitution": 12,
                "intelligence": 15,
                "wisdom": 13,
                "charisma": 10,
                "ac": 12,
                "hp": 8,
                "desc": "Mago estudioso da magia"
            },
        ]

        created = 0
        for kit in kits_data:
            obj, created_flag = CharacterKit.objects.update_or_create(
                character_class=kit["class"],
                level=1,
                recommended_race=kit["race"],
                defaults={
                    "recommended_strength": kit["strength"],
                    "recommended_dexterity": kit["dexterity"],
                    "recommended_constitution": kit["constitution"],
                    "recommended_intelligence": kit["intelligence"],
                    "recommended_wisdom": kit["wisdom"],
                    "recommended_charisma": kit["charisma"],
                    "recommended_armor_class": kit["ac"],
                    "recommended_hit_points": kit["hp"],
                    "description": kit["desc"],
                }
            )
            if created_flag:
                created += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Base criada: {dict(Character.CLASS_CHOICES).get(kit["class"])} / {dict(Character.RACE_CHOICES).get(kit["race"])}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'⚠ Base atualizada: {dict(Character.CLASS_CHOICES).get(kit["class"])} / {dict(Character.RACE_CHOICES).get(kit["race"])}')
                )

        # Recomendações de nivelamento
        levelup_data = [
            {"class": "barbarian", "level": 2, "attr": "Constituição +1", "ability": "Fúria Não Controlada", "hp": 7},
            {"class": "barbarian", "level": 5, "attr": "Força +2", "ability": "Ataque Extra", "hp": 7},
            {"class": "bard", "level": 2, "attr": "Carisma +1", "ability": "Bard Expertise", "hp": 5},
            {"class": "cleric", "level": 2, "attr": "Sabedoria +1", "ability": "Canalizar Divindade", "hp": 6},
            {"class": "fighter", "level": 2, "attr": "Força +1", "ability": "Estilo de Combate", "hp": 7},
            {"class": "fighter", "level": 5, "attr": "Força +1", "ability": "Ataque Extra", "hp": 7},
            {"class": "wizard", "level": 2, "attr": "Inteligência +1", "ability": "Assistente Arcano", "hp": 5},
            {"class": "rogue", "level": 2, "attr": "Destreza +1", "ability": "Ação Astuta", "hp": 6},
        ]

        levelup_created = 0
        for rec in levelup_data:
            obj, created_flag = LevelupRecommendation.objects.get_or_create(
                character_class=rec["class"],
                level=rec["level"],
                defaults={
                    "recommended_attribute": rec["attr"],
                    "recommended_ability_improvement": rec["ability"],
                    "hit_points_increase": rec["hp"],
                }
            )
            if created_flag:
                levelup_created += 1

        self.stdout.write(
            self.style.SUCCESS(f'\n✅ Concluído! {created} kits e {levelup_created} recomendações criadas.')
        )

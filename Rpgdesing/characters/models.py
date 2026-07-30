from django.conf import settings
from django.db import models
import uuid
import secrets


def generate_join_token():
	"""Gera um token único para entrar na party."""
	return secrets.token_urlsafe(15)[:20]


class UserProfile(models.Model):
	"""Preferências visuais e de identidade do usuário."""
	THEME_CHOICES = [
		("ember", "Ember"),
		("emerald", "Emerald"),
		("midnight", "Midnight"),
		("parchment", "Parchment"),
	]

	AVATAR_ICON_CHOICES = [
		("sword", "Espada"),
		("shield", "Escudo"),
		("scroll", "Pergaminho"),
		("crown", "Coroa"),
		("eye", "Olho"),
		("mask", "Máscara"),
		("skull", "Caveira"),
		("star", "Estrela"),
	]

	user = models.OneToOneField(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="profile",
	)
	display_name = models.CharField("Nome de Exibição", max_length=80, blank=True)
	avatar_icon = models.CharField("Ícone", max_length=20, choices=AVATAR_ICON_CHOICES, default="sword")
	theme = models.CharField("Tema", max_length=20, choices=THEME_CHOICES, default="ember")
	accent_color = models.CharField("Cor de Destaque", max_length=7, default="#b8892b")
	bio = models.TextField("Bio", blank=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		verbose_name = "Perfil"
		verbose_name_plural = "Perfis"

	def __str__(self):
		return self.display_name or self.user.username

	def avatar_label(self):
		return dict(self.AVATAR_ICON_CHOICES).get(self.avatar_icon, self.avatar_icon)


class Character(models.Model):
	SYSTEM_TYPE_CHOICES = [
		("dnd5e", "D&D 5e"),
		("cthulhu", "Call of Cthulhu"),
		("tormenta20", "Tormenta20"),
	]

	RACE_CHOICES = [
		("human", "Humano"),
		("elf", "Elfo"),
		("dwarf", "Anão"),
		("halfling", "Halfling"),
		("dragonborn", "Draconato"),
		("tiefling", "Tiefling"),
		("gnome", "Gnomo"),
		("half_orc", "Meio-Orc"),
		("half_elf", "Meio-Elfo"),
	]

	CLASS_CHOICES = [
		("barbarian", "Bárbaro"),
		("bard", "Bardo"),
		("cleric", "Clérigo"),
		("druid", "Druida"),
		("fighter", "Guerreiro"),
		("monk", "Monge"),
		("paladin", "Paladino"),
		("ranger", "Patrulheiro"),
		("rogue", "Ladino"),
		("sorcerer", "Feiticeiro"),
		("warlock", "Bruxo"),
		("wizard", "Mago"),
	]

	ALIGNMENT_CHOICES = [
		("lg", "Leal e Bom"),
		("ng", "Neutro e Bom"),
		("cg", "Caótico e Bom"),
		("ln", "Leal e Neutro"),
		("tn", "Neutro"),
		("cn", "Caótico e Neutro"),
		("le", "Leal e Mau"),
		("ne", "Neutro e Mau"),
		("ce", "Caótico e Mau"),
	]

	owner = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="characters",
	)
	system_type = models.CharField("Sistema", max_length=20, choices=SYSTEM_TYPE_CHOICES, default="dnd5e")
	name = models.CharField("Nome", max_length=80)
	race = models.CharField("Raça", max_length=20, choices=RACE_CHOICES, blank=True, default="")
	character_class = models.CharField("Classe", max_length=20, choices=CLASS_CHOICES, blank=True, default="")
	alignment = models.CharField("Tendência", max_length=2, choices=ALIGNMENT_CHOICES)
	background = models.CharField("Antecedente", max_length=80, blank=True)
	system_data = models.JSONField("Dados do Sistema", default=dict, blank=True)

	level = models.PositiveSmallIntegerField("Nível", default=1)
	experience = models.PositiveIntegerField("XP", default=0)

	strength = models.PositiveSmallIntegerField("Força", default=10)
	dexterity = models.PositiveSmallIntegerField("Destreza", default=10)
	constitution = models.PositiveSmallIntegerField("Constituição", default=10)
	intelligence = models.PositiveSmallIntegerField("Inteligência", default=10)
	wisdom = models.PositiveSmallIntegerField("Sabedoria", default=10)
	charisma = models.PositiveSmallIntegerField("Carisma", default=10)

	max_hit_points = models.PositiveSmallIntegerField("PV Máximo", default=10)
	current_hit_points = models.PositiveSmallIntegerField("PV Atual", default=10)
	armor_class = models.PositiveSmallIntegerField("Classe de Armadura", default=10)
	initiative_bonus = models.SmallIntegerField("Bônus de Iniciativa", default=0)
	speed = models.PositiveSmallIntegerField("Deslocamento", default=30)

	notes = models.TextField("Notas", blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	# Kit inicial
	has_starting_kit = models.BooleanField("Kit Inicial Aplicado", default=False)

	class Meta:
		ordering = ["name"]
		verbose_name = "Personagem"
		verbose_name_plural = "Personagens"

	def __str__(self):
		return f"{self.name} (Nv. {self.level})"

	@staticmethod
	def ability_modifier(score):
		return (score - 10) // 2

	def apply_starting_kit(self):
		"""Aplica kit inicial automático se for nível 1."""
		if self.level == 1 and not self.has_starting_kit:
			kit = CharacterKit.objects.filter(
				character_class=self.character_class,
				level=1,
				recommended_race=self.race,
			).first()
			if not kit:
				kit = CharacterKit.objects.filter(
					character_class=self.character_class,
					level=1
					,
					recommended_race__gt="",
				).first()
			if not kit:
				kit = CharacterKit.objects.filter(
					character_class=self.character_class,
					level=1
				).first()
			if kit:
				self.strength = max(self.strength, kit.recommended_strength)
				self.dexterity = max(self.dexterity, kit.recommended_dexterity)
				self.constitution = max(self.constitution, kit.recommended_constitution)
				self.intelligence = max(self.intelligence, kit.recommended_intelligence)
				self.wisdom = max(self.wisdom, kit.recommended_wisdom)
				self.charisma = max(self.charisma, kit.recommended_charisma)
				self.armor_class = kit.recommended_armor_class
				self.max_hit_points = kit.recommended_hit_points
				self.current_hit_points = kit.recommended_hit_points
				self.has_starting_kit = True
				self.save()

	def get_levelup_recommendations(self):
		"""Retorna recomendações para o nível atual."""
		return LevelupRecommendation.objects.filter(
			character_class=self.character_class,
			level__lte=self.level
		).order_by("-level")


class Party(models.Model):
	"""Grupo de jogadores em uma campanha RPG."""
	name = models.CharField("Nome da Party", max_length=100)
	game_master = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="parties_owned",
		verbose_name="Mestre de Jogo"
	)
	members = models.ManyToManyField(
		settings.AUTH_USER_MODEL,
		through="PartyMember",
		related_name="parties_joined",
		verbose_name="Membros"
	)
	
	# Link único para entrar
	join_token = models.CharField(
		"Token de Entrada",
		max_length=20,
		unique=True,
		default=generate_join_token
	)
	
	description = models.TextField("Descrição da Campanha", blank=True)
	campaign_world = models.CharField("Mundo da Campanha", max_length=100, blank=True)
	
	max_players = models.PositiveSmallIntegerField("Máximo de Jogadores", default=20)
	is_active = models.BooleanField("Party Ativa", default=True)
	
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["-created_at"]
		verbose_name = "Party"
		verbose_name_plural = "Parties"

	def __str__(self):
		return f"{self.name} (Mestre: {self.game_master.username})"

	def get_member_count(self):
		"""Retorna número atual de membros (incluindo Mestre)."""
		return self.members.count() + 1

	def can_add_member(self):
		"""Verifica se é possível adicionar novo membro."""
		return self.get_member_count() < self.max_players


class PartyMember(models.Model):
	"""Associação entre usuário, party e seu personagem na party."""
	party = models.ForeignKey(
		Party,
		on_delete=models.CASCADE,
		related_name="party_members"
	)
	user = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="party_memberships"
	)
	character = models.ForeignKey(
		Character,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="party_memberships",
		verbose_name="Personagem na Party"
	)
	
	joined_at = models.DateTimeField(auto_now_add=True)
	is_active = models.BooleanField("Membro Ativo", default=True)

	class Meta:
		unique_together = ("party", "user")
		verbose_name = "Membro da Party"
		verbose_name_plural = "Membros da Party"

	def __str__(self):
		char_name = self.character.name if self.character else "Sem personagem"
		return f"{self.user.username} ({char_name}) em {self.party.name}"


class PartyInitiativeTracker(models.Model):
	"""Tracker atual de iniciativa de uma party."""
	party = models.OneToOneField(
		Party,
		on_delete=models.CASCADE,
		related_name="initiative_tracker",
	)
	is_active = models.BooleanField("Ativo", default=True)
	current_round = models.PositiveSmallIntegerField("Rodada Atual", default=1)
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="initiative_trackers_created",
	)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		verbose_name = "Tracker de Iniciativa"
		verbose_name_plural = "Trackers de Iniciativa"

	def __str__(self):
		return f"Iniciativa - {self.party.name}"


class PartyInitiativeEntry(models.Model):
	"""Entrada de iniciativa de um membro da party."""
	tracker = models.ForeignKey(
		PartyInitiativeTracker,
		on_delete=models.CASCADE,
		related_name="entries",
	)
	user = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="initiative_entries",
	)
	character = models.ForeignKey(
		Character,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="initiative_entries",
	)
	roll_total = models.IntegerField("Total", default=0)
	roll_modifier = models.IntegerField("Modificador", default=0)
	roll_expression = models.CharField("Expressão", max_length=40, blank=True)
	note = models.CharField("Observação", max_length=120, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["-roll_total", "created_at"]
		unique_together = ("tracker", "user")
		verbose_name = "Entrada de Iniciativa"
		verbose_name_plural = "Entradas de Iniciativa"

	def __str__(self):
		return f"{self.user.username}: {self.roll_total}"


class PartyAsset(models.Model):
	"""Conteúdo pré-pronto de uma party: personagens, NPCs, monstros e anotações."""
	ASSET_TYPE_CHOICES = [
		("character", "Personagem"),
		("npc", "NPC"),
		("monster", "Monstro"),
		("note", "Adendo / Nota"),
	]

	party = models.ForeignKey(
		Party,
		on_delete=models.CASCADE,
		related_name="assets",
	)
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="party_assets_created",
	)

	name = models.CharField("Nome", max_length=120)
	asset_type = models.CharField("Tipo", max_length=20, choices=ASSET_TYPE_CHOICES)
	description = models.TextField("Descrição", blank=True)
	is_preset = models.BooleanField("Pré-pronto", default=True)
	is_public_visible = models.BooleanField("Visível no link público", default=True)

	race = models.CharField("Raça", max_length=50, blank=True)
	character_class = models.CharField("Classe", max_length=50, blank=True)
	level = models.PositiveSmallIntegerField("Nível", default=1)
	armor_class = models.PositiveSmallIntegerField("CA", default=10)
	hit_points = models.PositiveSmallIntegerField("PV", default=1)
	challenge_rating = models.DecimalField("ND", max_digits=3, decimal_places=1, default=0)
	notes = models.TextField("Notas", blank=True)

	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["asset_type", "name"]
		verbose_name = "Conteúdo da Party"
		verbose_name_plural = "Conteúdos da Party"
		unique_together = ("party", "name", "asset_type")

	def __str__(self):
		return f"{self.name} ({self.get_asset_type_display()})"


class ChatRoom(models.Model):
	"""Sala de chat/campanha RPG para uma party."""
	party = models.OneToOneField(
		Party,
		on_delete=models.CASCADE,
		related_name="chat_room"
	)
	
	title = models.CharField("Título da Sessão", max_length=100, blank=True)
	current_scene = models.TextField("Cena Atual", blank=True)
	ai_master_prompt = models.TextField(
		"Instruções para IA Mestre",
		default="Você é um Mestre de Dungeon. Conduza a campanha de forma envolvente e siga as regras de D&D 5e."
	)
	
	is_in_session = models.BooleanField("Em Sessão", default=False)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		verbose_name = "Sala de Chat"
		verbose_name_plural = "Salas de Chat"

	def __str__(self):
		return f"Chat - {self.party.name}"


class ChatMessage(models.Model):
	"""Mensagem no chat da party."""
	SENDER_TYPE_CHOICES = [
		("player", "Jogador"),
		("ai_master", "IA Mestre"),
		("system", "Sistema"),
	]

	room = models.ForeignKey(
		ChatRoom,
		on_delete=models.CASCADE,
		related_name="messages"
	)
	sender = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		related_name="chat_messages"
	)
	guest_name = models.CharField("Nome do Convidado", max_length=80, blank=True)
	party_asset = models.ForeignKey(
		PartyAsset,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="chat_messages",
	)
	
	sender_type = models.CharField(
		"Tipo de Remetente",
		max_length=20,
		choices=SENDER_TYPE_CHOICES,
		default="player"
	)
	content = models.TextField("Mensagem")
	
	is_action = models.BooleanField("É uma Ação", default=False)  # /action para ações
	is_roll = models.BooleanField("É um Rolo", default=False)    # /roll para dados
	
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["created_at"]
		verbose_name = "Mensagem de Chat"
		verbose_name_plural = "Mensagens de Chat"

	def __str__(self):
		sender_name = self.sender.username if self.sender else self.guest_name or "Sistema"
		return f"{sender_name}: {self.content[:50]}"


class CharacterKit(models.Model):
	"""Kit inicial recomendado para personagens de nível 1."""
	character_class = models.CharField(
		"Classe",
		max_length=20,
		choices=Character.CLASS_CHOICES
	)
	recommended_race = models.CharField(
		"Raça Recomendada",
		max_length=20,
		choices=Character.RACE_CHOICES,
		blank=True,
		default="",
		help_text="Raça sugerida para essa base pronta."
	)
	level = models.PositiveSmallIntegerField("Nível", default=1)
	
	recommended_strength = models.PositiveSmallIntegerField("Força Recomendada", default=10)
	recommended_dexterity = models.PositiveSmallIntegerField("Destreza Recomendada", default=10)
	recommended_constitution = models.PositiveSmallIntegerField("Constituição Recomendada", default=10)
	recommended_intelligence = models.PositiveSmallIntegerField("Inteligência Recomendada", default=10)
	recommended_wisdom = models.PositiveSmallIntegerField("Sabedoria Recomendada", default=10)
	recommended_charisma = models.PositiveSmallIntegerField("Carisma Recomendado", default=10)
	
	recommended_armor_class = models.PositiveSmallIntegerField("CA Recomendada", default=10)
	recommended_hit_points = models.PositiveSmallIntegerField("PV Recomendado", default=10)
	
	description = models.TextField("Descrição do Kit", blank=True)

	class Meta:
		unique_together = ("character_class", "level", "recommended_race")
		verbose_name = "Kit de Personagem"
		verbose_name_plural = "Kits de Personagem"

	def __str__(self):
		race = dict(Character.RACE_CHOICES).get(self.recommended_race)
		class_name = dict(Character.CLASS_CHOICES).get(self.character_class)
		if race:
			return f"Base {class_name} / {race} - Nv. {self.level}"
		return f"Base {class_name} - Nv. {self.level}"


class LevelupRecommendation(models.Model):
	"""Recomendações de aumento ao subir de nível."""
	character_class = models.CharField(
		"Classe",
		max_length=20,
		choices=Character.CLASS_CHOICES
	)
	level = models.PositiveSmallIntegerField("Nível")
	
	recommended_attribute = models.CharField(
		"Atributo Recomendado",
		max_length=50,
		help_text="Ex: Força +2 ou Destreza +1"
	)
	recommended_ability_improvement = models.CharField(
		"Melhoria Recomendada",
		max_length=200,
		blank=True,
		help_text="Ex: Ataque, Defesa, Magia"
	)
	hit_points_increase = models.PositiveSmallIntegerField("Aumento de PV", default=5)
	
	description = models.TextField("Descrição e Dicas", blank=True)

	class Meta:
		unique_together = ("character_class", "level")
		ordering = ["character_class", "level"]
		verbose_name = "Recomendação de Aumento"
		verbose_name_plural = "Recomendações de Aumento"

	def __str__(self):
		return f"{dict(Character.CLASS_CHOICES).get(self.character_class)} - Nv. {self.level}"

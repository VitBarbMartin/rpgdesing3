from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, RedirectView, UpdateView, View
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
import random
import re

from .forms import (
	CharacterForm,
	SYSTEM_CHARACTER_FORMS,
	PartyForm,
	PartyJoinForm,
	ChatMessageForm,
	PublicGuestJoinForm,
	ProfileForm,
)
from .models import (
	Character,
	CharacterKit,
	Party,
	PartyMember,
	PartyAsset,
	PartyInitiativeEntry,
	PartyInitiativeTracker,
	ChatRoom,
	ChatMessage,
	UserProfile,
)
from .utils import format_roll_result, roll_dice_expression


SYSTEM_SHEET_LAYOUTS = {
	"cthulhu": {
		"quick_stats": [
			("Sanidade", ("resources", "sanity"), "—"),
			("HP", ("resources", "hp"), "—"),
			("MP", ("resources", "mp"), "—"),
			("Sorte", ("resources", "luck"), "—"),
		],
		"sections": [
			{
				"title": "Características",
				"source": "attributes",
				"kind": "pairs",
				"labels": {
					"forca": "FOR",
					"destreza": "DES",
					"constituicao": "CON",
					"inteligencia": "INT",
					"aparencia": "APA",
					"poder": "POD",
					"educacao": "EDU",
					"sanidade": "SAN",
					"sorte": "SOR",
				},
			},
			{
				"title": "Recursos",
				"source": "resources",
				"kind": "pairs",
				"labels": {
					"hp": "HP",
					"mp": "MP",
					"sanity": "SAN",
					"luck": "SORTE",
					"movimento": "MOV",
				},
			},
			{
				"title": "Perícias de foco",
				"source": "skills",
				"kind": "list",
			},
		],
	},
	"tormenta20": {
		"quick_stats": [
			("FOR", ("attributes", "forca"), "—"),
			("PV", ("resources", "pv"), "—"),
			("PM", ("resources", "pm"), "—"),
			("DEF", ("resources", "defesa"), "—"),
		],
		"sections": [
			{
				"title": "Atributos heróicos",
				"source": "attributes",
				"kind": "pairs",
				"labels": {
					"forca": "FOR",
					"destreza": "DES",
					"constituicao": "CON",
					"inteligencia": "INT",
					"sabedoria": "SAB",
					"carisma": "CAR",
				},
			},
			{
				"title": "Recursos de combate",
				"source": "resources",
				"kind": "pairs",
				"labels": {
					"pv": "PV",
					"pm": "PM",
					"defesa": "DEF",
					"deslocamento": "DESLOC",
				},
			},
			{
				"title": "Foco da base",
				"source": "skills",
				"kind": "list",
			},
		],
	},
}


def _get_nested_value(source, path, default="—"):
	value = source
	for key in path:
		if not isinstance(value, dict):
			return default
		value = value.get(key)
		if value in (None, ""):
			return default
	return value


def _build_sheet_layout(character):
	system_data = character.system_data or {}
	layout = SYSTEM_SHEET_LAYOUTS.get(character.system_type, SYSTEM_SHEET_LAYOUTS["tormenta20"])
	quick_stats = [
		{
			"label": label,
			"value": _get_nested_value(system_data, path, default),
		}
		for label, path, default in layout["quick_stats"]
	]

	sections = []
	for section in layout["sections"]:
		source = system_data.get(section["source"], [])
		if section["kind"] == "pairs" and isinstance(source, dict):
			entries = [
				{
					"label": section["labels"].get(key, key.replace("_", " ").upper()),
					"value": value,
				}
				for key, value in source.items()
			]
			sections.append({"title": section["title"], "kind": "pairs", "entries": entries})
		elif section["kind"] == "list" and isinstance(source, list) and source:
			sections.append({"title": section["title"], "kind": "list", "items": source})

	return {
		"system_summary": system_data.get("summary") or character.get_system_type_display(),
		"system_highlights": system_data.get("highlights", []),
		"sheet_notes": system_data.get("sheet_notes", ""),
		"quick_stats": quick_stats,
		"sections": sections,
	}


class HomeView(RedirectView):
	pattern_name = "characters:list"


class OwnedCharacterMixin(LoginRequiredMixin, UserPassesTestMixin):
	model = Character

	def test_func(self):
		character = self.get_object()
		return character.owner == self.request.user


def user_can_view_character(user, character):
	if character.owner_id == user.id:
		return True

	return PartyMember.objects.filter(
		party__game_master=user,
		character=character,
	).exists()


class CharacterDetailMixin(LoginRequiredMixin, UserPassesTestMixin):
	model = Character

	def test_func(self):
		character = self.get_object()
		return user_can_view_character(self.request.user, character)


class CharacterListView(LoginRequiredMixin, ListView):
	model = Character
	template_name = "characters/character_list.html"
	context_object_name = "characters"

	def get_queryset(self):
		return Character.objects.filter(owner=self.request.user)


class CharacterDetailView(CharacterDetailMixin, DetailView):
	model = Character
	template_name = "characters/character_detail.html"
	context_object_name = "character"

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		character = context["character"]
		context.update(_build_sheet_layout(character))
		context["can_edit_character"] = character.owner == self.request.user
		context["ability_breakdown"] = [
			{"label": "FOR", "score": character.strength, "modifier": Character.ability_modifier(character.strength)},
			{"label": "DES", "score": character.dexterity, "modifier": Character.ability_modifier(character.dexterity)},
			{"label": "CON", "score": character.constitution, "modifier": Character.ability_modifier(character.constitution)},
			{"label": "INT", "score": character.intelligence, "modifier": Character.ability_modifier(character.intelligence)},
			{"label": "SAB", "score": character.wisdom, "modifier": Character.ability_modifier(character.wisdom)},
			{"label": "CAR", "score": character.charisma, "modifier": Character.ability_modifier(character.charisma)},
		]
		context["visible_parties"] = Party.objects.filter(
			game_master=self.request.user,
			party_members__character=character,
		).distinct()
		return context


class CharacterCreateView(LoginRequiredMixin, CreateView):
	model = Character
	template_name = "characters/character_form.html"
	success_url = reverse_lazy("characters:list")

	def get_system_key(self):
		return self.request.GET.get("system") or self.request.POST.get("system_type") or "dnd5e"

	def get_form_class(self):
		return SYSTEM_CHARACTER_FORMS.get(self.get_system_key(), CharacterForm)

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		system_key = self.get_system_key()
		form_class = self.get_form_class()
		system_defaults = getattr(form_class, "system_defaults", {})
		system_data = system_defaults.get("system_data", {})
		context["system_options"] = [
			{"value": key, "label": form.system_label}
			for key, form in SYSTEM_CHARACTER_FORMS.items()
		]
		context["selected_system"] = system_key
		context["selected_system_label"] = form_class.system_label
		context["selected_system_description"] = form_class.form_description
		context["selected_system_summary"] = system_data.get("summary", form_class.form_description)
		context["selected_system_highlights"] = system_data.get("highlights", [])
		context["starter_kits_data"] = list(
			CharacterKit.objects.filter(level=1, recommended_race__gt="")
			.values(
				"id",
				"character_class",
				"recommended_race",
				"recommended_strength",
				"recommended_dexterity",
				"recommended_constitution",
				"recommended_intelligence",
				"recommended_wisdom",
				"recommended_charisma",
				"recommended_armor_class",
				"recommended_hit_points",
			)
		)
		return context

	def form_valid(self, form):
		form.instance.owner = self.request.user
		response = super().form_valid(form)
		
		# Aplicar kit inicial somente para D&D 5e
		if form.instance.level == 1 and form.instance.system_type == "dnd5e":
			form.instance.apply_starting_kit()
		
		return response


class CharacterUpdateView(OwnedCharacterMixin, UpdateView):
	template_name = "characters/character_form.html"
	success_url = reverse_lazy("characters:list")

	def get_system_key(self):
		if self.request.method == "POST":
			return self.request.POST.get("system_type") or self.get_object().system_type
		return self.request.GET.get("system") or self.get_object().system_type

	def get_form_class(self):
		return SYSTEM_CHARACTER_FORMS.get(self.get_system_key(), CharacterForm)

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		form_class = self.get_form_class()
		system_defaults = getattr(form_class, "system_defaults", {})
		system_data = system_defaults.get("system_data", {})
		context["system_options"] = [
			{"value": key, "label": form.system_label}
			for key, form in SYSTEM_CHARACTER_FORMS.items()
		]
		context["selected_system"] = self.get_system_key()
		context["selected_system_label"] = form_class.system_label
		context["selected_system_description"] = form_class.form_description
		context["selected_system_summary"] = system_data.get("summary", form_class.form_description)
		context["selected_system_highlights"] = system_data.get("highlights", [])
		context["starter_kits_data"] = list(
			CharacterKit.objects.filter(level=1, recommended_race__gt="")
			.values(
				"id",
				"character_class",
				"recommended_race",
				"recommended_strength",
				"recommended_dexterity",
				"recommended_constitution",
				"recommended_intelligence",
				"recommended_wisdom",
				"recommended_charisma",
				"recommended_armor_class",
				"recommended_hit_points",
			)
		)
		return context

	def form_valid(self, form):
		response = super().form_valid(form)
		
		# Se o personagem subiu de nível e ainda não tem kit, aplicar somente em D&D 5e
		if form.instance.level == 1 and not form.instance.has_starting_kit and form.instance.system_type == "dnd5e":
			form.instance.apply_starting_kit()
		
		return response


class CharacterDeleteView(OwnedCharacterMixin, DeleteView):
	template_name = "characters/character_confirm_delete.html"
	success_url = reverse_lazy("characters:list")


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
	model = UserProfile
	form_class = ProfileForm
	template_name = "profile/profile_form.html"
	success_url = reverse_lazy("characters:list")

	def get_object(self, queryset=None):
		profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
		return profile

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context["profile"] = self.get_object()
		return context


class SignUpView(CreateView):
	form_class = UserCreationForm
	template_name = "registration/signup.html"
	success_url = reverse_lazy("login")


# ===========================
# PARTIES - Views
# ===========================

class PartyListView(LoginRequiredMixin, ListView):
	"""Lista as parties do usuário (como mestre e como jogador)."""
	model = Party
	template_name = "parties/party_list.html"
	context_object_name = "parties"
	paginate_by = 10

	def get_queryset(self):
		# Parties como mestre
		owned = Party.objects.filter(game_master=self.request.user)
		# Parties como jogador
		joined = Party.objects.filter(
			party_members__user=self.request.user,
			party_members__is_active=True
		)
		# Combinar e remover duplicatas
		return (owned | joined).distinct().order_by("-created_at")

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context['owned_parties'] = Party.objects.filter(game_master=self.request.user)
		context['joined_parties'] = Party.objects.filter(
			party_members__user=self.request.user,
			party_members__is_active=True
		).distinct()
		return context


class PartyDetailView(LoginRequiredMixin, DetailView):
	"""Detalhes de uma party - para mestre e membros."""
	model = Party
	template_name = "parties/party_detail.html"
	context_object_name = "party"

	def get_queryset(self):
		# Só o mestre ou membros da party podem ver
		return Party.objects.filter(
			Q(game_master=self.request.user) |
			Q(party_members__user=self.request.user)
		)

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		party = self.get_object()
		initiative_tracker = getattr(party, "initiative_tracker", None)
		
		context['is_game_master'] = party.game_master == self.request.user
		context['is_member'] = party.party_members.filter(user=self.request.user).exists()
		context['member_count'] = party.get_member_count()
		context['can_add_member'] = party.can_add_member()
		context['chat_room'] = getattr(party, 'chat_room', None)
		context['initiative_tracker'] = initiative_tracker
		context['initiative_entries'] = initiative_tracker.entries.select_related('user', 'character').all() if initiative_tracker else []
		context['join_url'] = self.request.build_absolute_uri(
			reverse('characters:party-join', kwargs={'token': party.join_token})
		)
		
		return context


class PartyCreateView(LoginRequiredMixin, CreateView):
	"""Criar uma nova party. O usuário atual vira o mestre."""
	model = Party
	form_class = PartyForm
	template_name = "parties/party_form.html"
	success_url = reverse_lazy("characters:party-list")

	def form_valid(self, form):
		form.instance.game_master = self.request.user
		response = super().form_valid(form)
		
		# Criar ChatRoom associado
		ChatRoom.objects.get_or_create(party=form.instance)
		
		return response


class PartyUpdateView(LoginRequiredMixin, UpdateView):
	"""Editar uma party - só o mestre pode."""
	model = Party
	form_class = PartyForm
	template_name = "parties/party_form.html"

	def get_queryset(self):
		return Party.objects.filter(game_master=self.request.user)

	def get_success_url(self):
		return reverse_lazy("characters:party-detail", kwargs={"pk": self.object.pk})


class PartyDeleteView(LoginRequiredMixin, DeleteView):
	"""Deletar uma party - só o mestre pode."""
	model = Party
	template_name = "parties/party_confirm_delete.html"
	success_url = reverse_lazy("characters:party-list")

	def get_queryset(self):
		return Party.objects.filter(game_master=self.request.user)


class PartyJoinView(LoginRequiredMixin, View):
	"""Entrar em uma party usando o token único."""
	template_name = "parties/party_join_confirm.html"

	def get(self, request, token):
		party = get_object_or_404(Party, join_token=token, is_active=True)
		
		# Verificar se já é membro
		if party.party_members.filter(user=request.user).exists():
			return redirect("characters:party-detail", pk=party.pk)
		
		# Verificar limite de players
		if not party.can_add_member():
			return render(request, "parties/party_full.html", {"party": party})
		
		# Mostrar form para escolher personagem
		form = PartyJoinForm(request.user)
		context = {"party": party, "form": form}
		return render(request, self.template_name, context)

	def post(self, request, token):
		party = get_object_or_404(Party, join_token=token, is_active=True)
		
		if not party.can_add_member():
			return JsonResponse({"error": "Essa party está cheia!"}, status=400)
		
		form = PartyJoinForm(request.user, request.POST)
		if form.is_valid():
			character = form.cleaned_data["character"]
			
			# Criar membro da party
			PartyMember.objects.get_or_create(
				party=party,
				user=request.user,
				defaults={"character": character}
			)
			
			return redirect("characters:party-detail", pk=party.pk)
		
		context = {"party": party, "form": form}
		return render(request, self.template_name, context)


class PartyLeaveView(LoginRequiredMixin, View):
	"""Sair de uma party."""
	
	def post(self, request, pk):
		party = get_object_or_404(Party, pk=pk)
		
		# Não permitir mestre sair (deve deletar a party)
		if party.game_master == request.user:
			return JsonResponse({"error": "O mestre não pode sair. Deleta a party."}, status=403)
		
		# Remover membros
		party.party_members.filter(user=request.user).delete()
		
		return redirect("characters:party-list")


# ===========================
# CHAT - Views
# ===========================

class ChatRoomView(LoginRequiredMixin, DetailView):
	"""Sala de chat de uma party."""
	model = ChatRoom
	template_name = "chat/room.html"
	context_object_name = "room"

	def get_object(self):
		party = get_object_or_404(Party, pk=self.kwargs['party_pk'])
		chat_room, _ = ChatRoom.objects.get_or_create(party=party)
		return chat_room

	def get_queryset(self):
		# Só mestre ou membros podem ver
		return ChatRoom.objects.filter(
			party__game_master=self.request.user
		) | ChatRoom.objects.filter(
			party__party_members__user=self.request.user
		)

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		party = context['room'].party
		initiative_tracker = getattr(party, "initiative_tracker", None)
		
		context['party'] = party
		context['is_game_master'] = party.game_master == self.request.user
		context['members'] = party.party_members.all()
		context['messages'] = context['room'].messages.all().order_by('created_at')
		context['form'] = ChatMessageForm()
		context['initiative_tracker'] = initiative_tracker
		context['initiative_entries'] = initiative_tracker.entries.select_related('user', 'character').all() if initiative_tracker else []
		
		return context


class ChatMessageSendView(LoginRequiredMixin, View):
	"""Enviar mensagem no chat."""

	def _extract_initiative_expression(self, content):
		normalized = content.strip().lower()
		if normalized.startswith("/initiative"):
			return content[len("/initiative"):].strip()
		if normalized.startswith("/roll initiative"):
			return content[len("/roll initiative"):].strip()
		return None
	
	def post(self, request, party_pk):
		party = get_object_or_404(Party, pk=party_pk)
		chat_room, _ = ChatRoom.objects.get_or_create(party=party)
		
		# Verificar se é membro ou mestre
		is_member = party.party_members.filter(user=request.user).exists()
		is_master = party.game_master == request.user
		
		if not (is_member or is_master):
			return JsonResponse({"error": "Não autorizado"}, status=403)
		
		form = ChatMessageForm(request.POST)
		if form.is_valid():
			content = form.cleaned_data['content']
			initiative_expression = self._extract_initiative_expression(content)
			initiative_roll = False
			if initiative_expression is not None:
				member = party.party_members.select_related("character").filter(user=request.user).first()
				character = member.character if member else None
				expression = initiative_expression or "1d20"
				roll_result = roll_dice_expression(expression)
				if roll_result is None:
					return JsonResponse({"error": "Formato inválido. Use /initiative, /initiative 1d20+2 ou /roll initiative 1d20+2."}, status=400)

				initiative_bonus = character.initiative_bonus if character else 0
				if not initiative_expression and initiative_bonus:
					roll_result["modifier"] += initiative_bonus
					roll_result["total"] += initiative_bonus

				tracker, _ = PartyInitiativeTracker.objects.get_or_create(
					party=party,
					defaults={"created_by": request.user},
				)
				tracker.is_active = True
				tracker.save(update_fields=["is_active", "updated_at"])

				PartyInitiativeEntry.objects.update_or_create(
					tracker=tracker,
					user=request.user,
					defaults={
						"character": character,
						"roll_total": roll_result["total"],
						"roll_modifier": roll_result["modifier"],
						"roll_expression": expression,
						"note": "Iniciativa",
					},
				)

				content = f"Iniciativa: {format_roll_result(roll_result)}"
				initiative_roll = True
			
			# Determinar tipo de mensagem
			is_action = content.startswith("/action ")
			is_roll = initiative_roll or content.startswith("/roll ")
			
			if is_action:
				content = content.replace("/action ", "", 1)
			elif content.startswith("/roll "):
				content = content.replace("/roll ", "", 1)

			roll_result = None
			if not initiative_roll and is_roll:
				roll_result = roll_dice_expression(content)
				if roll_result is None:
					return JsonResponse({"error": "Formato inválido. Use d20, 1d20 ou 2d6+3."}, status=400)
				content = format_roll_result(roll_result)
			
			# Criar mensagem
			message = ChatMessage.objects.create(
				room=chat_room,
				sender=request.user,
				sender_type="player",
				content=content,
				is_action=is_action,
				is_roll=is_roll,
			)

			return JsonResponse({
				"success": True,
				"message_id": message.id,
				"sender": request.user.username,
				"content": message.content,
				"is_action": message.is_action,
				"is_roll": message.is_roll,
				"created_at": message.created_at.isoformat(),
			})
		
		return JsonResponse({"error": "Mensagem inválida"}, status=400)


class ChatMessagesLoadView(LoginRequiredMixin, View):
	"""Carregar mensagens do chat (AJAX)."""
	
	def get(self, request, party_pk):
		party = get_object_or_404(Party, pk=party_pk)
		chat_room, _ = ChatRoom.objects.get_or_create(party=party)
		
		# Verificar acesso
		is_member = party.party_members.filter(user=request.user).exists()
		is_master = party.game_master == request.user
		
		if not (is_member or is_master):
			return JsonResponse({"error": "Não autorizado"}, status=403)
		
		# Carregar últimas mensagens
		last_id = request.GET.get('last_id', 0)
		messages = chat_room.messages.filter(id__gt=last_id).order_by('created_at')
		
		data = {
			"messages": [
				{
					"id": msg.id,
					"sender": msg.sender.username if msg.sender else msg.guest_name or (msg.party_asset.name if msg.party_asset else "Sistema"),
					"sender_type": msg.sender_type,
					"content": msg.content,
					"is_action": msg.is_action,
					"is_roll": msg.is_roll,
					"created_at": msg.created_at.isoformat(),
				}
				for msg in messages
			]
		}
		
		return JsonResponse(data)


class PublicPartyDetailView(DetailView):
	"""Página pública da party acessível por token compartilhado."""
	model = Party
	template_name = "public/public_party_detail.html"
	context_object_name = "party"

	def get_object(self):
		return get_object_or_404(Party, join_token=self.kwargs["token"], is_active=True)

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		party = context["party"]
		context["visible_assets"] = party.assets.filter(is_public_visible=True)
		context["join_url"] = self.request.build_absolute_uri(
			reverse("characters:public-party", kwargs={"token": party.join_token})
		)
		context["chat_url"] = self.request.build_absolute_uri(
			reverse("characters:public-chat-room", kwargs={"token": party.join_token})
		)
		context["chat_room"] = ChatRoom.objects.filter(party=party).first()
		return context


class PublicChatRoomView(DetailView):
	"""Chat público da party, sem login."""
	model = ChatRoom
	template_name = "public/public_chat_room.html"
	context_object_name = "room"

	def get_object(self):
		party = get_object_or_404(Party, join_token=self.kwargs["token"], is_active=True)
		chat_room, _ = ChatRoom.objects.get_or_create(party=party)
		return chat_room

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		party = context["room"].party
		guest_name = self.request.session.get(f"public_guest_name_{party.pk}", "")
		guest_asset_id = self.request.session.get(f"public_guest_asset_{party.pk}")
		context["party"] = party
		context["visible_assets"] = party.assets.filter(is_public_visible=True)
		context["guest_name"] = guest_name
		context["guest_asset_id"] = guest_asset_id
		context["guest_form"] = PublicGuestJoinForm(party, initial={"guest_name": guest_name, "party_asset": guest_asset_id})
		context["messages"] = context["room"].messages.all().order_by("created_at")
		context["join_url"] = self.request.build_absolute_uri(
			reverse("characters:public-party", kwargs={"token": party.join_token})
		)
		return context


class PublicGuestJoinView(View):
	"""Registra nome e personagem/NPC/monstro do convidado na sessão."""

	def post(self, request, token):
		party = get_object_or_404(Party, join_token=token, is_active=True)
		form = PublicGuestJoinForm(party, request.POST)
		if form.is_valid():
			request.session[f"public_guest_name_{party.pk}"] = form.cleaned_data["guest_name"]
			selected_asset = form.cleaned_data.get("party_asset")
			request.session[f"public_guest_asset_{party.pk}"] = selected_asset.id if selected_asset else None
			return redirect("characters:public-chat-room", token=token)
		return render(request, "public/public_chat_room.html", {
			"party": party,
			"room": ChatRoom.objects.get_or_create(party=party)[0],
			"visible_assets": party.assets.filter(is_public_visible=True),
			"guest_name": self.request.session.get(f"public_guest_name_{party.pk}", ""),
			"guest_asset_id": self.request.session.get(f"public_guest_asset_{party.pk}"),
			"guest_form": PublicGuestJoinForm(party, initial={
				"guest_name": self.request.session.get(f"public_guest_name_{party.pk}", ""),
				"party_asset": self.request.session.get(f"public_guest_asset_{party.pk}"),
			}),
			"messages": party.chat_room.messages.all().order_by("created_at") if hasattr(party, "chat_room") else [],
			"join_url": self.request.build_absolute_uri(reverse("characters:public-party", kwargs={"token": party.join_token})),
			"form_errors": form.errors,
		})


class PublicChatMessageSendView(View):
	"""Envia mensagens no chat público."""

	def post(self, request, token):
		party = get_object_or_404(Party, join_token=token, is_active=True)
		chat_room, _ = ChatRoom.objects.get_or_create(party=party)
		guest_name = request.session.get(f"public_guest_name_{party.pk}")
		if not guest_name:
			return JsonResponse({"error": "Defina seu nome de convidado primeiro."}, status=400)

		guest_asset_id = request.session.get(f"public_guest_asset_{party.pk}")
		guest_asset = None
		if guest_asset_id:
			guest_asset = party.assets.filter(pk=guest_asset_id, is_public_visible=True).first()

		form = ChatMessageForm(request.POST)
		if not form.is_valid():
			return JsonResponse({"error": "Mensagem inválida"}, status=400)

		content = form.cleaned_data["content"]
		is_action = content.startswith("/action ")
		is_roll = content.startswith("/roll ")
		if is_action:
			content = content.replace("/action ", "", 1)
		elif is_roll:
			content = content.replace("/roll ", "", 1)

		roll_result = None
		if is_roll:
			roll_result = roll_dice_expression(content)
			if roll_result is None:
				return JsonResponse({"error": "Formato inválido. Use d20, 1d20 ou 2d6+3."}, status=400)
			content = format_roll_result(roll_result)

		message = ChatMessage.objects.create(
			room=chat_room,
			sender=None,
			guest_name=guest_name,
			party_asset=guest_asset,
			sender_type="player",
			content=content,
			is_action=is_action,
			is_roll=is_roll,
		)

		return JsonResponse({
			"success": True,
			"message_id": message.id,
			"sender": guest_name,
			"content": message.content,
			"is_action": message.is_action,
			"is_roll": message.is_roll,
			"created_at": message.created_at.isoformat(),
		})


class PublicChatMessagesLoadView(View):
	"""Carrega mensagens do chat público."""

	def get(self, request, token):
		party = get_object_or_404(Party, join_token=token, is_active=True)
		chat_room, _ = ChatRoom.objects.get_or_create(party=party)
		last_id = request.GET.get("last_id", 0)
		messages = chat_room.messages.filter(id__gt=last_id).order_by("created_at")
		data = {
			"messages": [
				{
					"id": msg.id,
					"sender": msg.sender.username if msg.sender else msg.guest_name or (msg.party_asset.name if msg.party_asset else "Sistema"),
					"sender_type": msg.sender_type,
					"content": msg.content,
					"is_action": msg.is_action,
					"is_roll": msg.is_roll,
					"created_at": msg.created_at.isoformat(),
				}
				for msg in messages
			]
		}
		return JsonResponse(data)

from django.urls import path

from . import views

app_name = "characters"

urlpatterns = [
    # Home e redirecionamentos
    path("", views.HomeView.as_view(), name="home"),
    
    # Personagens
    path("personagens/", views.CharacterListView.as_view(), name="list"),
    path("personagens/novo/", views.CharacterCreateView.as_view(), name="create"),
    path("personagens/<int:pk>/", views.CharacterDetailView.as_view(), name="detail"),
    path("personagens/<int:pk>/editar/", views.CharacterUpdateView.as_view(), name="update"),
    path("personagens/<int:pk>/excluir/", views.CharacterDeleteView.as_view(), name="delete"),
    
    # Cadastro
    path("cadastro/", views.SignUpView.as_view(), name="signup"),
    path("perfil/", views.ProfileUpdateView.as_view(), name="profile"),
    
    # Parties
    path("parties/", views.PartyListView.as_view(), name="party-list"),
    path("parties/nova/", views.PartyCreateView.as_view(), name="party-create"),
    path("parties/<int:pk>/", views.PartyDetailView.as_view(), name="party-detail"),
    path("parties/<int:pk>/editar/", views.PartyUpdateView.as_view(), name="party-update"),
    path("parties/<int:pk>/excluir/", views.PartyDeleteView.as_view(), name="party-delete"),
    path("parties/<int:pk>/sair/", views.PartyLeaveView.as_view(), name="party-leave"),
    path("parties/entrar/<str:token>/", views.PartyJoinView.as_view(), name="party-join"),

    # Acesso público por link compartilhado
    path("public/parties/<str:token>/", views.PublicPartyDetailView.as_view(), name="public-party"),
    path("public/parties/<str:token>/entrar/", views.PublicGuestJoinView.as_view(), name="public-guest-join"),
    path("public/parties/<str:token>/chat/", views.PublicChatRoomView.as_view(), name="public-chat-room"),
    path("public/parties/<str:token>/chat/enviar/", views.PublicChatMessageSendView.as_view(), name="public-chat-send"),
    path("public/parties/<str:token>/chat/carregar/", views.PublicChatMessagesLoadView.as_view(), name="public-chat-load"),
    
    # Chat
    path("parties/<int:party_pk>/chat/", views.ChatRoomView.as_view(), name="chat-room"),
    path("parties/<int:party_pk>/chat/enviar/", views.ChatMessageSendView.as_view(), name="chat-send"),
    path("parties/<int:party_pk>/chat/carregar/", views.ChatMessagesLoadView.as_view(), name="chat-load"),
]

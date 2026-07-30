# rpgdesing3 - Forja de Heróis

Sistema web completo para criar, gerenciar personagens de D&D e jogar em campanhas colaborativas com IA como Mestre de Jogo.

## 🎮 Funcionalidades

### ✅ Gerenciamento de Personagens
- **CRUD Completo**: Criar, ler, atualizar e deletar personagens
- **Atributos D&D 5e**: Força, Destreza, Constituição, Inteligência, Sabedoria, Carisma
- **Ficha Completa**: Nível, XP, PV, CA, iniciativa, deslocamento, tendência
- **Kit Inicial Automático**: Personagens nível 1 recebem atributos recomendados
- **Recomendações de Progressão**: Dicas automáticas ao subir de nível
- **Sistema de Segurança**: Cada usuário vê apenas seus personagens

### 🎭 Parties e Campanhas
- **Criar Parties**: Mestres criam campanhas para até 20 jogadores
- **Link Único**: Token de convite para outros jogadores entrarem
- **Seleção de Personagem**: Jogadores escolhem qual personagem levar para a party
- **Limite de Membros**: Máximo 20 jogadores + 1 Mestre por party
- **Party Ativa/Inativa**: Mastre controla o status da campanha

### 💬 Chat em Tempo Real
- **Chat de Party**: Todos os membros conversam na mesma sala
- **Sistema de Mensagens**: Mensagens de jogadores, Mestre e sistema
- **Ações de Jogo**: Use `/action sua ação` para fazer ações no jogo
- **Rolar Dados**: Use `/roll 1d20` para rolar dados (sistema registra)
- **Refresh Automático**: Mensagens atualizam a cada 2 segundos

### 🤖 IA Mestre de Jogo
- **OpenAI GPT Integration**: IA responde como Mestre de Dungeon
- **Respostas Contexttualizadas**: IA conhece membros, mundo e histórico
- **Instruções Customizadas**: Cada party pode ter prompt customizado para o Mestre
- **Fallback Gracioso**: Chat funciona sem IA (modo offline)

---

## 📋 Requisitos

- Python 3.10+
- Django 6.0+
- SQLite (incluído)
- OpenAI API Key (opcional - para IA Mestre)

---

## 🚀 Como Instalar e Rodar

### 1. Clone e Prepare o Ambiente

```bash
cd Rpgdesing
python3 -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Crie as Tabelas

```bash
python manage.py migrate
```

### 3. Crie um Superusuário (Admin)

```bash
python manage.py createsuperuser
```

### 4. (Opcional) Configure a IA Mestre

Crie um arquivo `.env` na pasta `Rpgdesing/`:

```env
OPENAI_API_KEY=sk-sua-chave-aqui
GPT_MODEL=gpt-4-turbo
```

Obtenha sua chave em: https://platform.openai.com/api-keys

### 5. Rode o Servidor

```bash
python manage.py runserver
```

Acesse:
- **App**: http://127.0.0.1:8000/
- **Admin**: http://127.0.0.1:8000/admin/

### Deploy no Google Cloud

Para rodar em Google Cloud, configure estas variáveis no ambiente:

```env
DEBUG=False
SECRET_KEY=sua-chave-secreta
ALLOWED_HOSTS=seu-dominio-ou-ip
CSRF_TRUSTED_ORIGINS=https://seu-dominio-ou-ip
DATABASE_URL=sqlite:///db.sqlite3
```

O comando de inicialização recomendado aplica as migrações e prepara os arquivos estáticos antes de subir o servidor:

```bash
bash Rpgdesing/entrypoint.sh
```

Se você usar o Cloud SQL do Google, substitua `DATABASE_URL` pela URL do PostgreSQL do banco gerenciado.

---

## 📖 Como Usar

### Para Jogadores

1. **Criar Conta** → Clique em "Criar conta" na homepage
2. **Criar Personagem** → Vá para "Novo personagem" e preencha os dados
   - Se for nível 1, receberá kit inicial automático
3. **Entrar em Uma Party** → Peça o link do Mestre (ex: `/parties/entrar/ABC123...`)
4. **Escolher Personagem** → Selecione qual personagem levar
5. **Jogar no Chat** → Acesse o chat da party e comece a jogar!

**Dicas do Chat:**
- Digite normalmente para falar
- `/action você faz algo` para descrever ações
- `/roll 1d20` para rolar dados

### Para Mestres

1. **Criar Party** → Clique em "Parties" → "Criar Nova Party"
   - Nome, descrição, mundo da campanha, máximo de jogadores
2. **Copiar Link de Convite** → Vá para o detalhe da party, copie o link
3. **Compartilhar com Jogadores** → Envie o link
4. **Gerenciar Party** → No detalhe veja membros, personagens, status
5. **Entrar no Chat** → Clique em "💬 Chat" e comece a narrar!

**Dicas para Mestres:**
- Configure instruções customizadas no painel admin para personalizar a IA
- Use `/action ` para descrever o que acontece no mundo
- Acompanhe os rolis dos dados dos jogadores no chat

---

## 🏗️ Estrutura do Projeto

```
Rpgdesing/
├── config/                    # Configurações Django
│   ├── settings.py           # Configurações principais
│   ├── urls.py              # URLs globais
│   └── wsgi.py              # WSGI
├── characters/              # App principal
│   ├── models.py            # Character, Party, ChatRoom, etc
│   ├── views.py             # Views para todas funcionalidades
│   ├── forms.py             # Formulários
│   ├── admin.py             # Configuração do admin
│   ├── urls.py              # URLs das views
│   ├── utils.py             # Utilitários (IA, etc)
│   └── migrations/          # Migrações de banco
├── templates/               # Templates HTML
│   ├── base.html           # Template base
│   ├── parties/            # Templates de parties
│   ├── chat/               # Template do chat
│   ├── characters/         # Templates de personagens
│   └── registration/       # Templates de auth
├── static/                 # Arquivos estáticos
│   └── css/               # CSS customizado
├── db.sqlite3             # Banco de dados
├── manage.py              # CLI Django
└── requirements.txt       # Dependências
```

---

## 🗄️ Modelos de Dados

### Character
- `name`: Nome do personagem
- `race`, `character_class`: Raça e classe
- `level`, `experience`: Nível e XP
- `strength`, `dexterity`, `constitution`, `intelligence`, `wisdom`, `charisma`: Atributos
- `max_hit_points`, `current_hit_points`: PV
- `armor_class`: Classe de Armadura
- `has_starting_kit`: Flag para kit inicial aplicado

### Party
- `name`: Nome da campanha
- `game_master`: Usuário que mestrou
- `members`: Usuários na party (através de PartyMember)
- `join_token`: Token único para entrar
- `max_players`: Máximo 20 jogadores
- `is_active`: Ativa ou não

### ChatRoom
- `party`: OneToOne com Party
- `current_scene`: Descrição cena atual
- `ai_master_prompt`: Instruções customizadas para IA
- `is_in_session`: Se está em sessão ativa

### ChatMessage
- `room`: Chat room
- `sender`: Usuário que enviou
- `content`: Conteúdo
- `is_action`,`is_roll`: Tipo de mensagem
- `sender_type`: "player", "ai_master", "system"

---

## 🔧 Configuração Avançada

### Customizar IA Mestre

No admin Django (`/admin/`), edite a ChatRoom e mude o campo `ai_master_prompt`:

```
Você é um Mestre de Dungeon experiente em campanhas horror.
Respostas devem ser:
- Assustadoras e imersivas
- Detalhadas e descritivas
- Sempre em português
- Limitadas a 150-200 palavras
```

### Criar Kits Iniciais

No admin, crie registros de `CharacterKit`:
- Classe: Guerreiro
- Nível: 1
- Força Recomendada: 15
- Carisma Recomendado: 10
- etc...

### Setup para Produção

```bash
# Crie arquivo .env com segurança
DEBUG=False
SECRET_KEY=sua-chave-secreta-mega-grande
OPENAI_API_KEY=sk-...

# Rode collectstatic
python manage.py collectstatic

# Use Gunicorn + Nginx em produção
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

---

## 🐛 Troubleshooting

**"Erro de IA Mestre não disponível"**
- Verifique se `OPENAI_API_KEY` está configurada em `.env`
- O chat funciona normalmente sem IA

**"Party cheia"**
- Máximo 20 jogadores + 1 Mestre = 21 pessoas
- Pça ao Mestre aumentar `max_players` ou alguém sair

**"Mensagens não carregam no chat"**
- Verifique conexão com servidor
- O refresh é automático a cada 2 segundos
- Teste em outro navegador

---

## 📝 Roadmap Futuro

- [ ] WebSocket para chat real-time (em vez de polling)
- [ ] Sistema de dados com roller
- [ ] Histórico de sessões salvo
- [ ] Integração com Discord
- [ ] Suporte a múltiplas campanhas simultâneas
- [ ] Sistema de inventário
- [ ] Testes automatizados
- [ ] Backup automático de dados

---

## 📄 Licença

Este projeto é experimental e criado para fins educacionais.

---

## 🤝 Contribuindo

Encontrou um bug ou tem uma ideia? Abra uma issue ou PR!

---

**Forja de Heróis** - Where Legends Are Born 🗡️⚔️
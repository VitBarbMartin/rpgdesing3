# 🚀 Guia de Setup Completo - RPG Design 3

## ✅ Pré-requisitos

- Python 3.10+
- pip (gerenciador de pacotes Python)
- Git (para clonar o repositório)
- Uma chave OpenAI API (opcional, apenas para IA Mestre)

---

## 📦 Instalação Passo a Passo

### 1. Clone o Repositório

```bash
git clone https://github.com/VitBarbMartin/rpgdesing3.git
cd rpgdesing3
```

### 2. Crie um Ambiente Virtual

```bash
python3 -m venv .venv
```

### 3. Ative o Ambiente Virtual

**No Linux/Mac:**
```bash
source Rpgdesing/.venv/bin/activate
```

**No Windows:**
```bash
Rpgdesing\.venv\Scripts\activate
```

### 4. Instale as Dependências

```bash
cd Rpgdesing
pip install -r requirements.txt
```

Espere até ver `Successfully installed...`

### 5. Crie o Banco de Dados

```bash
python manage.py migrate
```

Você verá: `Applying ...`

### 6. Crie um Admin (Mestre)

```bash
python manage.py createsuperuser
```

Preencha:
- Username: `seu_usuario`
- Email: `seu_email@exemplo.com`
- Password: `sua_senha`
- Confirme: `sua_senha`

### 7. (Opcional) Configure a IA Mestre

Crie um arquivo `.env` na pasta `Rpgdesing/`:

```bash
nano .env  # ou use seu editor favorito
```

Adicione:
```env
OPENAI_API_KEY=sk-sua-chave-api-aqui
GPT_MODEL=gpt-4-turbo
```

Salve (Ctrl+X, Y, Enter no nano).

Obtenha sua chave em: https://platform.openai.com/api-keys

### 8. Crie os Kits Iniciais (Dataset Padrão)

```bash
python manage.py create_starter_kits
```

Você verá:
```
✓ Kit criado: Bárbaro
✓ Kit criado: Bardo
...
✅ Concluído! 12 kits e 8 recomendações criadas.
```

### 9. Inicie o Servidor

```bash
python manage.py runserver
```

Você verá:
```
Django version 6.0.4, using settings 'config.settings'
Starting development server at http://127.0.0.1:8000/
```

---

## 🌐 Acessando o Sistema

### Endereços Principais

| URL | Descrição |
|-----|-----------|
| http://127.0.0.1:8000/ | 🏠 Homepage |
| http://127.0.0.1:8000/admin/ | ⚙️ Painel Admin (login necessário) |
| http://127.0.0.1:8000/personagens/ | 👤 Meus Personagens |
| http://127.0.0.1:8000/parties/ | 🎭 Minhas Parties |

---

## 🎮 Primeiro Teste - Criar uma Campanha

### 1. Crie uma Conta

- Homepage → "Criar conta"
- Preencha username, email, senha
- Clique em "Enviar"

### 2. Faça Login

- Homepage → "Entrar"
- Use suas credenciais

### 3. Crie um Personagem

- Clique em "Novo personagem"
- Preencha os dados (nome, raça, classe, etc)
- Se for nível 1, receberá kit automaticamente
- Clique em "Criar"

### 4. Crie una Party (Campanha)

- Clique em "Parties"
- Clique em "Criar Nova Party"
- Preencha:
  - Nome: "A Tomba Esquecida"
  - Descrição: "Uma aventura épica às ruínas"
  - Mundo: "Reinos Esquecidos"
  - Máx Jogadores: 20
- Clique em "Criar Party"

### 5. Copie o Link de Convite

- Vá para o detalhe da party
- Copie o link verde (token)
- Compartilhe com outros jogadores: `http://127.0.0.1:8000/parties/entrar/SeuTokenAqui`

### 6. Entre no Chat

- Clique em "💬 Chat"
- Digite uma mensagem
- Veja a resposta da IA Mestre (se configurada)

---

## 🔧 Comandos Úteis

```bash
# Ver todos os comandos disponíveis
python manage.py help

# Limpar o banco (CUIDADO - deleta dados!)
python manage.py flush

# Ver erros de sintaxe
python manage.py check

# Criar migrações após mudanças nos models
python manage.py makemigrations

# Aplicar migrações
python manage.py migrate

# Abrir console Python com Django carregado
python manage.py shell

# Listar todas as URLs
python manage.py show_urls

# Resetar dados (mantém estrutura)
python manage.py migrate zero
```

---

## 🐛 Troubleshooting

### "Port 8000 is already in use"

```bash
# Mate o processo
kill -9 $(lsof -t -i :8000)

# Ou especifique outra porta
python manage.py runserver 8001
```

### "ModuleNotFoundError: No module named 'X'"

```bash
# Reinstale dependências
pip install -r requirements.txt
```

### "IA Mestre não responde"

- Verifique se `OPENAI_API_KEY` está em `.env`
- Sem IA é normal - o chat apenas registra mensagens
- Crie um prompt no admin para testar

### "Não consigo entrar em uma party"

- Verifique se o link está correto
- Certifique-se que a party não está cheia
- Role a página para ver se foi adicionado

---

## 📊 Admin Django

O painel admin permite gerenciar tudo:

1. Acesse: http://127.0.0.1:8000/admin/
2. Login com suas credenciais de superuser
3. Gerencie:
   - ✏️ Personagens
   - 🎭 Parties
   - 💬 Chat Rooms
   - 🤖 IA Mestre (prompts)
   - 📚 Kits e Recomendações

---

## 🚀 Dicas de Uso

### Para Jogadores

✅ **DOs:**
- Use `/action você derruba a porta` para ações
- Use `/roll 1d20` para fazer dados
- Descreva bem suas ações
- Interaja com outros jogadores

❌ **DON'Ts:**
- Não abuse de rolis
- Não metagaming
- Não desconecte sem avisar

### Para Mestres

✅ **DOs:**
- Configure um prompt customizado para sua IA
- Controle o número de membros
- Descrições épicas e imersivas
- Use emojis para clareza

❌ **DON'Ts:**
- Não permita power gaming
- Não seja muito severo
- Não deixe morrer a diversão

---

## 📚 Estrutura de Pastas

```
rpgdesing3/
├── README.md              # Documentação principal
├── SETUP.md              # Este arquivo
├── .env.example          # Exemplo de variáveis
└── Rpgdesing/
    ├── manage.py
    ├── requirements.txt
    ├── db.sqlite3       # Banco de dados
    ├── config/          # Configurações Django
    ├── characters/      # App principal
    ├── templates/       # HTML)
    ├── static/          # CSS/JS
    └── .venv/           # Ambiente virtual
```

---

## 🔐 Segurança

**Para Produção:**

```bash
# 1. Configure DEBUG=False em settings.py
# 2. Gere nova SECRET_KEY
# 3. Configure ALLOWED_HOSTS
# 4. Use variáveis de ambiente
# 5. Use Gunicorn + Nginx
# 6. Configure HTTPS/SSL
# 7. Configure backup de banco
```

Veja: https://docs.djangoproject.com/en/6.0/howto/deployment/

---

## 📞 Suporte

Se tiver problemas:

1. Verifique se o Python 3.10+ está instalado
2. Confirme que o virtual env está ativado
3. Rode `python manage.py check` para ver erros
4. Verifique o console de erros
5. Abra uma issue no GitHub

---

## ✨ Próximos Passos Opcionais

- [ ] Criar mais personagens de teste
- [ ] Testar todas as classes e raças
- [ ] Configurar a IA Mestre com prompt customizado
- [ ] Criar múltiplas parties
- [ ] Convidar amigos para testar
- [ ] Personalizar CSS
- [ ] Adicionar mais tipos de ações

---

**Tudo pronto? Que comece a aventura!** 🗡️⚔️


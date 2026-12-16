# SmartDesk

[![SmartDesk API tests](https://github.com/regezxs/smartdesk-it-service-management/actions/workflows/tests.yml/badge.svg?branch=main&event=push)](https://github.com/regezxs/smartdesk-it-service-management/actions/workflows/tests.yml)

Sistema de demonstração para abertura e acompanhamento de chamados de suporte de TI em uma operação de e-commerce.

O projeto conecta uma interface web a uma API REST com FastAPI e a um banco MySQL. Os dados de demonstração são fictícios.

## Funcionalidades

- Login com e-mail e senha, usando tokens JWT.
- Senhas armazenadas como hashes.
- Permissões por perfil, verificadas pela API.
- Solicitantes podem abrir chamados e consultar os próprios chamados.
- Analistas podem atribuir responsáveis e atualizar status.
- Histórico de mudanças de status e atribuições.
- Busca por texto e filtros por status e prioridade.
- Indicadores de chamados na interface.
- Análises de chamados e SLA em SQL e Power BI.

## Tecnologias

- Python 3.15
- FastAPI e Uvicorn
- MySQL e MySQL Connector/Python
- JWT e pwdlib
- HTML, CSS e JavaScript
- Power BI Desktop
- Swagger UI

## Estrutura do projeto

    backend/
      database.py
      main.py
      security.py
      requirements.txt
    frontend/
      index.html
      css/style.css
      js/script.js
    reports/
      smartdesk_dashboard.pbix
      dashboard_preview.png
    scripts/
      generate_demo_data.py
      reset_demo_password.py
      set_demo_passwords.py
    sql/
      00_create_database.sql
      01_create_tables.sql
      02_insert_data.sql
      03_insert_users.sql
      04_insert_tickets.sql
      05_analysis.sql
      06_sla_analysis.sql

## Configuração local

### 1. Prepare o banco de dados

No MySQL Workbench, execute os scripts de criação e inserção da pasta `sql` na ordem numérica. Execute os scripts de inserção uma única vez para evitar duplicidade. Os arquivos de análise contêm consultas para explorar os dados.

O script `scripts/generate_demo_data.py` pode gerar chamados fictícios adicionais após a configuração inicial.

### 2. Configure as variáveis locais

Na raiz do projeto, copie `.env.example` para um arquivo chamado `.env` e preencha as configurações da sua instalação local do MySQL. Defina também um valor secreto próprio para `JWT_SECRET_KEY`.

O arquivo `.env` é local e não deve ser enviado ao GitHub. O repositório inclui apenas o modelo `.env.example`, sem credenciais reais.

### 3. Prepare o ambiente Python

Na pasta principal do projeto, execute no PowerShell:

    py -3.15 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

### 4. Configure as senhas das contas de demonstração

Depois de inserir os usuários no banco, execute uma vez:

    .\.venv\Scripts\python.exe -m scripts.set_demo_passwords

O script solicita as senhas localmente e salva somente os hashes no banco. Para trocar a senha de uma conta depois, execute:

    .\.venv\Scripts\python.exe -m scripts.reset_demo_password

As senhas não são armazenadas no código nem devem ser adicionadas ao repositório.

### 5. Inicie a API

Na raiz do projeto, execute:

    .\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload

A API ficará disponível em `http://127.0.0.1:8000`. A documentação interativa fica em `http://127.0.0.1:8000/docs`.

### 6. Abra o frontend

No VS Code, abra `frontend/index.html` e clique em **Go Live**. Mantenha a API em execução enquanto usa a interface.

O CORS está configurado para os endereços locais `http://127.0.0.1:5500` e `http://localhost:5500`.

## Autenticação e permissões

Na tela do site, entre com o e-mail e a senha configurados para uma conta. O token fica armazenado na sessão do navegador e expira após 30 minutos.

Na documentação Swagger, use o botão **Authorize** antes de chamar as rotas protegidas. No formulário de login do Swagger, informe o e-mail no campo `username`.

A API identifica o solicitante pelo usuário autenticado ao criar um chamado. Solicitantes têm acesso aos próprios chamados. A equipe de suporte pode atribuir responsáveis e alterar status, conforme as permissões do perfil. A autorização é sempre aplicada pelo backend.

## Rotas da API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Mensagem inicial |
| GET | `/health` | Verificação de funcionamento |
| POST | `/token` | Login e geração do token |
| GET | `/users/me` | Perfil do usuário autenticado |
| GET | `/tickets` | Lista os chamados acessíveis ao usuário |
| POST | `/tickets` | Cria um chamado para o usuário autenticado |
| GET | `/tickets/{ticket_id}` | Consulta um chamado |
| GET | `/tickets/{ticket_id}/history` | Consulta o histórico de alterações |
| PATCH | `/tickets/{ticket_id}/status` | Atualiza o status e registra a alteração |
| PATCH | `/tickets/{ticket_id}/assignment` | Atribui o chamado e registra a alteração |

## Dashboard de chamados e SLA

Relatório interativo desenvolvido no Power BI: `reports/smartdesk_dashboard.pbix`.

O painel permite analisar chamados por status, prioridade, categoria e mês, com filtros por período e prioridade. Também apresenta indicadores relacionados ao atendimento e ao cumprimento dos SLAs.

![Dashboard SmartDesk](reports/dashboard_preview.png)

## Segurança do ambiente de demonstração

- Não compartilhe nem envie o arquivo `.env` ao GitHub.
- Não inclua senhas ou tokens em código, commits, capturas de tela ou documentação.
- Troque as senhas de demonstração antes de usar o projeto fora do ambiente local.
- O projeto usa dados fictícios e é destinado a demonstração e portfólio.
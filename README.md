# SmartDesk

Sistema de demonstração para abertura, consulta e acompanhamento de chamados de suporte de TI em uma operação de e-commerce.

O projeto conecta uma interface web a uma API REST com FastAPI e a um banco de dados MySQL. Os dados cadastrados são fictícios.

## Funcionalidades

- Listagem de chamados e resumo por volume, atividade e prioridade crítica.
- Abertura de chamados pela interface.
- Consulta de um chamado pelo identificador.
- Atualização do status do chamado.
- Registro da mudança de status na tabela de histórico.

## Tecnologias

- Python 3.15
- FastAPI e Uvicorn
- MySQL e MySQL Connector/Python
- HTML, CSS e JavaScript
- Swagger UI para consultar e interagir com a API

## Estrutura do projeto

```text
backend/
  database.py
  main.py
  requirements.txt
frontend/
  index.html
  css/
    style.css
  js/
    script.js
sql/
  00_create_database.sql
  01_create_tables.sql
  02_insert_data.sql
  03_insert_users.sql
  04_insert_tickets.sql
  05_analysis.sql
```

## Configuração local

### 1. Prepare o banco de dados

No MySQL Workbench, execute os scripts da pasta `sql` na ordem numérica. Os arquivos de inserção devem ser executados uma vez para evitar duplicidade.

### 2. Prepare o ambiente Python

Na pasta principal do projeto, execute no PowerShell:

```powershell
py -3.15 -m venv .venv
```

Crie um arquivo `.env` na raiz do projeto com as configurações da sua instalação local do MySQL:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD="sua senha local do MySQL"
DB_NAME=smartdesk
```

Não compartilhe nem envie o arquivo `.env` ao GitHub. O `.gitignore` do projeto está configurado para ignorá-lo.

Instale as dependências:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

### 3. Inicie a API

Na raiz do projeto, execute:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --app-dir backend
```

A API ficará disponível em `http://127.0.0.1:8000`. A documentação interativa do Swagger fica em `http://127.0.0.1:8000/docs`.

### 4. Abra o frontend

No VS Code, abra `frontend/index.html` e clique em **Go Live**. Mantenha a API em execução enquanto usa a interface.

## Rotas da API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Mensagem inicial |
| GET | `/health` | Verificação de funcionamento |
| GET | `/tickets` | Lista os chamados |
| GET | `/tickets/{ticket_id}` | Consulta um chamado |
| POST | `/tickets` | Cria um chamado |
| PATCH | `/tickets/{ticket_id}/status` | Atualiza o status e registra o histórico |
| GET | `/tickets/{ticket_id}/history` | Consulta o histórico de alterações do chamado |

## Observação sobre o protótipo

O projeto ainda não tem autenticação. Por isso, a interface usa o identificador fixo de uma analista fictícia ao registrar mudanças de status. Essa identificação deverá ser substituída pelo usuário autenticado numa etapa futura.

## Próximas melhorias

- Implementar autenticação e níveis de acesso.
- Adicionar filtros e busca de chamados.
- Calcular indicadores de SLA com datas de resposta e resolução.
- Expandir a análise dos dados e criar um dashboard gerencial.

## Dashboard de Chamados e SLA

Relatório interativo desenvolvido no Power BI: `reports/smartdesk_dashboard.pbix`.

O painel apresenta indicadores de chamados abertos, em atendimento e concluídos, além do cumprimento dos SLAs de resposta e resolução. Também permite analisar os chamados por status, prioridade, categoria e mês, com filtros por período e prioridade.

Os dados de demonstração são fictícios. O script `scripts/generate_demo_data.py` gera 300 chamados para análise.

![Dashboard SmartDesk](reports/dashboard_preview.png)

## Funcionalidades

- Abertura e consulta de chamados.
- Atualização de status com registro no histórico.
- Atribuição de chamados a analistas.
- Busca por texto e filtros por status e prioridade na interface.
- Análise de chamados e indicadores de SLA no Power BI.
# 🚀 API de Gerenciamento de Tarefas

Este é um projeto de API REST para um sistema de Gerenciamento de Tarefas (To-Do), construído em Python usando FastAPI, SQLAlchemy e PostgreSQL.

O projeto segue uma arquitetura modular com separação de responsabilidades (API, Serviços, Repositórios) e é validado por uma suíte de testes abrangente, incluindo testes unitários, de integração, funcionais e de caixa-branca (cobertura).

---

## 🛠️ Principais Tecnologias

* **Python 3.10+**
* **FastAPI:** Para a construção da API REST.
* **SQLAlchemy:** ORM para comunicação com o banco de dados.
* **PostgreSQL:** Banco de dados relacional (requer `psycopg2-binary`).
* **Pydantic:** Para validação e serialização de dados.
* **Pytest:** Para a suíte de testes completa (Unit, Integration, Functional).
* **Pytest-Mock:** Para mockar dependências em testes unitários.
* **Pytest-Cov:** Para relatórios de cobertura (Testes de Caixa-Branca).
* **Cosmic Ray:** Para Testes de Mutação (Windows).

---

## ⚙️ Configuração e Instalação

Siga os passos abaixo para configurar e rodar o projeto localmente.

### 1. Pré-requisitos: PostgreSQL

Você precisa ter um servidor PostgreSQL instalado e rodando na sua máquina.

Este projeto exige **dois bancos de dados** separados (um para desenvolvimento e outro para testes).

Abra o `psql` ou Dbeaver e rode os seguintes comandos:

```sql
CREATE DATABASE todo_db;
CREATE DATABASE todo_test_db;
```
2. Arquivo de Configuração

O projeto usa um arquivo .env para gerenciar as credenciais. Certifique-se de que o arquivo .env na raiz do projeto está com os dados corretos de conexão com o seu PostgreSQL local.
Ini, TOML

# .env
DATABASE_URL=postgresql://postgres:1605@localhost:5432/todo_db
DB_USER=postgres
DB_PASSWORD=1605
LOG_LEVEL=INFO

3. Ambiente Virtual (venv)

É crucial usar um ambiente virtual para isolar as dependências.

Como você está no Windows (PowerShell):

Crie o venv:
PowerShell

python -m venv venv

Ative o venv:
PowerShell

.\venv\Scripts\Activate.ps1

    Se você receber um erro de "execução de scripts", rode este comando primeiro e tente ativar novamente: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

4. Instale as Dependências

Com o venv ativo, instale todos os requirements (incluindo pytest e cosmic-ray):
PowerShell

pip install -r requirements.txt

▶️ Rodando a Aplicação

Com o venv ativo e o PostgreSQL rodando, inicie o servidor da API:
PowerShell

uvicorn app.main:app --reload

A API estará disponível e com a documentação interativa (Swagger) no seguinte endereço: http://127.0.0.1:8000/docs

🧪 Rodando os Testes

Para rodar os testes, mantenha seu venv ativo e use os seguintes comandos no terminal, na raiz do projeto.

1. Rodar Todos os Testes (Unit, Integration, Functional)

Este comando executará todos os 56+ testes. (Requer que o banco todo_test_db exista).
PowerShell

pytest

2. Testes de Caixa-Branca (Cobertura)

Para gerar o relatório de cobertura de código (o seu teste de caixa-branca):
PowerShell

pytest --cov-report=html

Este comando cria uma pasta htmlcov/ na raiz do projeto. Abra o arquivo index.html dentro dela no seu navegador para ver o relatório detalhado.

3. Testes de Mutação (Cosmic Ray)

Para rodar os testes de mutação (o mutmut não é compatível com Windows, por isso usamos o cosmic-ray):

Criar o plano de mutação:
PowerShell

cosmic-ray init pyproject.toml session.sqlite

Executar os testes de mutação (pode demorar):
PowerShell

cosmic-ray exec session.sqlite

Ver o relatório no terminal:
PowerShell

cosmic-ray report session.sqlite


O Gemini pode cometer erros. Por isso, é bom checar as respostas.
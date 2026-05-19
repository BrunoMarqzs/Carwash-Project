# CarWash - Sistema de Gerenciamento de Lava Jato

Sistema para gerenciamento de um lava jato, com cadastro de usuarios, veiculos,
servicos, ordens de servico, dashboard financeiro, login no frontend e
persistencia em banco SQLite.

O projeto possui tres partes principais:

- **Backend**: regras de negocio, modelos, repositorios, autenticacao e persistencia.
- **API**: endpoints FastAPI usados pelo frontend.
- **Frontend**: dashboard web em React para operar o sistema.

---

## Funcionalidades

- Cadastro, edicao e exclusao de clientes.
- Cadastro, edicao e exclusao de servicos.
- Cadastro, edicao e exclusao de veiculos.
- Criacao, cancelamento, conclusao e exclusao de ordens de servico.
- Status real da ordem: `Aberta`, `Em andamento`, `Concluida` e `Cancelada`.
- Agenda de atendimentos com data/hora.
- Controle de pagamento: `Pendente` e `Pago`.
- Regras de exclusao para impedir remover dados que ja estao em uso.
- Dashboard financeiro com total faturado, quantidade de ordens, clientes e servico mais vendido.
- Busca, filtros e paginacao nas telas principais.
- Login no frontend com controle de sessao.
- Protecao das paginas internas quando o usuario nao esta logado.
- Autenticacao com token, perfil `admin` e perfil `funcionario`.
- Permissoes diferentes por perfil de acesso.
- Separacao entre clientes e contas de acesso: admin/funcionario nao aparecem na lista de clientes.
- Relatorios de faturamento, servicos mais vendidos, clientes recorrentes e exportacao CSV.
- Testes automatizados para validacoes e banco SQLite.
- Persistencia em SQLite.
- Geracao de relatorios em HTML e TXT.

---

## Como Rodar

Requisitos:

- Python 3.10+
- Node.js
- npm

### 1. Rodar a API

Na raiz do projeto:

```powershell
cd C:\Users\bruno\Downloads\Carwash-Project
python -m uvicorn carwash.api.main:app --reload --app-dir src
```

A API fica disponivel em:

```text
http://127.0.0.1:8000
```

Documentacao automatica da API:

```text
http://127.0.0.1:8000/docs
```

### 2. Rodar o frontend

Em outro terminal:

```powershell
cd C:\Users\bruno\Downloads\Carwash-Project\frontend
npm.cmd run dev
```

O sistema web fica disponivel em:

```text
http://localhost:5173
```

### 3. Rodar a versao CLI

Tambem existe uma interface por terminal:

```powershell
cd C:\Users\bruno\Downloads\Carwash-Project
python src\main.py
```

---

## Backend, API e Frontend

### Backend

O backend fica em `src/carwash`. Ele concentra as regras do sistema:

- `models`: entidades do dominio, como `User`, `Vehicle`, `Service`, `ServiceOrder` e `Account`.
- `services`: regras de negocio, autenticacao, validacoes, relatorios e descontos.
- `repositories`: acesso ao banco de dados SQLite.
- `commands`: operacoes encapsuladas pelo padrao Command.
- `observer`, `memento`, `strategy` e `logger`: implementacoes dos padroes de projeto.

### API

A API fica em `src/carwash/api` e usa FastAPI. Ela expoe os endpoints usados pelo
frontend:

- `/auth/login`
- `/auth/register`
- `/auth/me`
- `/users`
- `/services`
- `/vehicles`
- `/orders`

### Frontend

O frontend fica em `frontend` e foi feito com React + Vite. Ele possui:

- tela de login;
- tela de criacao de conta;
- dashboard financeiro;
- sidebar e navbar;
- paginas separadas para clientes, servicos, veiculos, ordens e relatorios;
- protecao de rotas por sessao salva no navegador.
- envio de token nas chamadas para a API.
- filtros, busca, paginacao e mensagens visuais de confirmacao.

---

## Autenticacao e Permissoes

O login retorna um token de acesso. Esse token e salvo no navegador e enviado nas
requisicoes para a API usando o header:

```text
Authorization: Bearer TOKEN
```

Perfis existentes:

- `admin`
- `funcionario`

Permissoes:

- **Admin**: acessa dashboard, usuarios, servicos, veiculos e ordens. Pode criar,
  editar e excluir cadastros.
- **Funcionario**: acessa dashboard e ordens. Pode criar ordens e alterar status
  para em andamento, concluida ou cancelada, alem de marcar pagamento como pago.

As rotas tambem sao protegidas no backend. Portanto, esconder botoes no frontend
nao e a unica protecao: a API tambem bloqueia acessos sem token ou sem permissao.

---

## Banco de Dados

O projeto usa SQLite como banco principal:

```text
src/data/carwash.sqlite3
```

Na primeira execucao, se o banco SQLite estiver vazio, os dados de `src/data/db.json`
sao migrados automaticamente para o banco real.

O JSON fica apenas como base inicial/backup simples:

```text
src/data/db.json
```

Tabelas principais:

- `users`
- `vehicles`
- `services`
- `orders`
- `accounts`

Na tabela `accounts`, cada conta possui um campo `role`, usado para diferenciar
admin e funcionario.

Usuarios que possuem conta em `accounts` sao tratados como usuarios internos do
sistema. Por isso, eles nao aparecem na tela de clientes. A tela de clientes
mostra apenas os clientes do lava jato.

---

## Deploy

O projeto recebeu arquivos de apoio para deploy:

- `requirements.txt`: dependencias do backend.
- `frontend/.env.example`: exemplo da URL publica da API para o frontend.
- `DEPLOY.md`: passo a passo para subir backend, frontend e configurar variaveis.

Resumo:

```text
Backend online: Render ou Railway
Frontend online: Vercel ou Netlify
Banco: SQLite para apresentacao; PostgreSQL recomendado para producao real
```

Variaveis importantes:

```text
CARWASH_SECRET_KEY=uma-chave-secreta
CARWASH_ALLOWED_ORIGINS=https://url-do-frontend-online
VITE_API_URL=https://url-do-backend-online
```

---

## Prints do Sistema

Os prints ainda nao estao versionados no projeto. Por isso eles nao aparecem no
README neste momento: a pasta `docs/prints` existe, mas esta vazia.

Para adicionar os prints, salve as imagens na pasta `docs/prints` usando estes
nomes:

```text
docs/prints/login.png
docs/prints/dashboard.png
docs/prints/usuarios.png
docs/prints/servicos.png
docs/prints/veiculos.png
docs/prints/ordens.png
```

Enquanto os arquivos nao forem adicionados, o GitHub nao consegue exibir as
imagens. Quando os prints reais estiverem salvos com esses nomes, os links
abaixo poderao ser trocados por imagens Markdown.

| Tela | Arquivo esperado |
| --- | --- |
| Login | `docs/prints/login.png` |
| Dashboard | `docs/prints/dashboard.png` |
| Clientes | `docs/prints/usuarios.png` |
| Servicos | `docs/prints/servicos.png` |
| Veiculos | `docs/prints/veiculos.png` |
| Ordens | `docs/prints/ordens.png` |

---

## Padroes de Projeto Utilizados

- **Facade**: `CarWashService` centraliza as principais operacoes do sistema.
- **Factory**: `FactoryRepo` cria e distribui os repositorios.
- **Command**: operacoes como cadastro de usuario, veiculo, servico e ordem sao encapsuladas em comandos.
- **Memento**: permite desfazer a ultima atualizacao de dados de usuario.
- **Observer**: notifica eventos de criacao de ordens e gera resumo da sessao.
- **Strategy**: permite trocar a estrategia de desconto aplicada nas ordens.
- **Logger**: registra operacoes importantes do sistema.
- **Repository**: separa a regra de negocio do acesso ao banco de dados.

---

## Regras de Negocio

- Nao e possivel excluir usuario com veiculo ou ordem vinculada.
- Nao e possivel excluir servico usado em ordem.
- Nao e possivel excluir veiculo usado em ordem.
- Uma ordem precisa ter usuario, veiculo e pelo menos um servico.
- Ordens podem ficar com status `Aberta`, `Em andamento`, `Concluida` ou `Cancelada`.
- Ordens podem ter data/hora de agendamento.
- Ordens podem ter pagamento `Pendente` ou `Pago`.
- Ordens canceladas nao entram no total faturado do dashboard.

---

## Relatorios

A tela de relatorios permite consultar:

- faturamento por periodo;
- quantidade de ordens;
- pagamentos pagos e pendentes;
- servicos mais vendidos;
- clientes recorrentes;
- exportacao CSV das ordens.

Endpoints principais:

```text
GET /reports/summary
GET /reports/orders.csv
```

---

## Testes Automatizados

Os testes ficam na pasta `tests`.

Para executar:

```powershell
cd C:\Users\bruno\Downloads\Carwash-Project
$env:PYTHONPATH='src'
python -m unittest discover -s tests
```

---

## Regras de Login e Senha

Login:

- nao pode ser vazio;
- deve ter pelo menos 3 caracteres;
- nao pode conter numeros;
- deve conter apenas letras.

Senha:

- minimo de 10 caracteres;
- pelo menos uma letra maiuscula;
- pelo menos uma letra minuscula;
- pelo menos um numero;
- pelo menos um caractere especial;
- nao pode conter o login;
- nao pode ser uma senha muito comum.

As senhas sao armazenadas com hash PBKDF2-HMAC-SHA256 e salt.

---

## Estrutura do Projeto

```text
Carwash-Project/
  frontend/
    src/
      components/
      App.jsx
      App.css
    package.json

  src/
    carwash/
      api/
        main.py
        routes/
      commands/
      logger/
      memento/
      models/
      observer/
      repositories/
      services/
      strategy/
      ui/
    data/
      carwash.sqlite3
      db.json
      reports/
    main.py

  docs/
    prints/
```

---

## Observacoes

- O sistema pode ser executado pela interface web ou pela CLI.
- O banco principal e o SQLite.
- O frontend depende da API rodando em `http://127.0.0.1:8000`.
- A interface web fica em `http://localhost:5173`.

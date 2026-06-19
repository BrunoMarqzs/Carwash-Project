# Deploy do Projeto

Este projeto esta preparado para deploy, mas a publicacao final depende de uma
conta em uma plataforma online, como Render, Railway, Vercel ou Netlify.

## Backend online

Sugestao: Render ou Railway.

Comandos principais:

```bash
pip install -r requirements.txt
uvicorn carwash.api.main:app --host 0.0.0.0 --port $PORT --app-dir src
```

Variaveis de ambiente recomendadas:

```text
CARWASH_SECRET_KEY=uma-chave-grande-e-secreta
CARWASH_ADMIN_TOKEN=troque-o-token-inicial-1234
CARWASH_ALLOWED_ORIGINS=https://url-do-frontend-online
```

## Frontend online

Sugestao: Vercel ou Netlify.

Pasta do frontend:

```text
frontend
```

Comando de build:

```bash
npm run build
```

Pasta gerada:

```text
frontend/dist
```

Variavel de ambiente:

```text
VITE_API_URL=https://url-do-backend-online
```

## Banco online

Atualmente o sistema usa SQLite em:

```text
src/data/carwash.sqlite3
```

Para um deploy simples de apresentacao, o SQLite funciona junto com o backend.
Para producao real, o ideal e evoluir para PostgreSQL hospedado, pois ele e mais
adequado para ambiente online com multiplos acessos e persistencia gerenciada.

## Ordem recomendada

1. Subir o backend.
2. Copiar a URL publica do backend.
3. Configurar `VITE_API_URL` no frontend.
4. Subir o frontend.
5. Configurar `CARWASH_ALLOWED_ORIGINS` no backend com a URL publica do frontend.
6. Testar login, dashboard e CRUDs pelo link publico.

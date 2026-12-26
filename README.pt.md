# Toura API

API de turismo para Angola: 21 províncias e os primeiros destinos, em inglês e português, cada um com a sua fonte.
[English version](README.md)

O Toura é uma proposta independente. Não é uma plataforma oficial nem tem ligação a nenhum órgão do Estado.

## Correr

```bash
docker compose up --build
```

Abre http://localhost:8000/docs. Se a porta 8000 estiver ocupada, usa `API_PORT=8010 docker compose up --build`.

```bash
curl -H "Accept-Language: pt" "http://localhost:8000/v1/destinations?province=malanje"
```

## Testes

Um comando corre as mesmas verificações do CI: formato, lint, tipos, testes num PostgreSQL verdadeiro e migrações.

```bash
docker compose run --rm --build test
```

Os testes recriam o esquema, por isso só aceitam uma base de dados com nome terminado em `_test`.

## Três decisões

- **A base de dados garante as regras.** Cinco pedidos simultâneos com o mesmo slug criam um só destino: a restrição única decide, e os outros recebem `409`.
- **Uma lista custa sempre duas consultas**, com 1 ou 50 destinos.
- **PostgreSQL em vez de MySQL**, com o que foi rejeitado: [ADR 003](docs/adr/003-postgresql.md).

As mensagens de erro seguem `Accept-Language`: inglês por omissão, ou português. Os clientes devem usar o campo `code`.

Os endpoints, os limites e os próximos passos estão na [versão em inglês](README.md).

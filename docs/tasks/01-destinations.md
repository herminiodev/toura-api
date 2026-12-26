# Tarefa 1: destinos

**Concluída** a 26 de Dezembro de 2026, em `app/destinations/`.

## Dados

`destinations`: `id`, `slug` único, `province_id` (chave estrangeira), `category`, `latitude`, `longitude`, `created_at`.

`destination_translations`: `destination_id`, `language`, `name`, `summary`. Chave primária: `destination_id` + `language`.

Categorias, as mesmas do site: `beach`, `nature`, `culture`, `adventure`, `gastronomy`, `historic`.

## Endpoints

| Endpoint | Função | Acesso |
| --- | --- | --- |
| `GET /v1/destinations` | Lista com `province`, `category`, `q`, `limit` e `offset` | Público |
| `GET /v1/destinations/{slug}` | Um destino | Público |
| `POST /v1/destinations` | Criar um destino com as duas traduções | `X-API-Key` |

## Critérios de aceitação

- [x] A migração sobe e desce sem erros, e `alembic check` passa
- [x] A resposta segue `Accept-Language`, com inglês por omissão
- [x] Criar sem `en` ou sem `pt` devolve 422
- [x] Slug repetido devolve 409 com `destination_slug_taken`, mesmo com dois pedidos ao mesmo tempo
- [x] Província inexistente devolve 422 com `province_not_found`
- [x] Latitude fora de -90 a 90 ou longitude fora de -180 a 180 devolve 422
- [x] Sem chave ou com chave errada devolve 401, comparando com `hmac.compare_digest`
- [x] Os filtros combinam-se, e o `total` conta só o que foi filtrado
- [x] Listar 50 destinos faz um número fixo de consultas (sem N+1), com teste
- [x] Todos os códigos de erro novos existem em `en` e `pt`

## Ordem sugerida

1. Migração e modelos
2. `GET` por slug, com teste
3. Lista e filtros
4. `POST`, erros e chave
5. Teste dos dois pedidos simultâneos

## Perguntas para saberes responder

- Porque a restrição única na base de dados e não só um `if` antes de gravar?
- O que é o problema N+1 e como o teu teste o apanha?
- Porque as traduções estão noutra tabela?

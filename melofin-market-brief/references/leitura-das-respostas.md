# Leitura das respostas

Fonte: https://api.melofin.tech/openapi.json (consultado em 2026-12-18). Em divergência, o OpenAPI prevalece. Todos são `GET /api/v1/market/...`, sem parâmetros nem autenticação.

## Campos comuns
- `mode`: `live_feed` ou `demonstration` (valores fictícios, `source` nulo).
- `failure`: `rate_limited` | `source_unavailable` | `invalid_response` | nulo. Pode haver falha parcial com `mode: live_feed`.
- `notice`, `cache_seconds` (a resposta pode ser reaproveitada por esse tempo).

## Por rota
| Rota | Lista | Campos do item |
|---|---|---|
| `indicators` | `items` | `id`, `name`, `sgs_code`, `unit`, `status`, `value`, `reference_date`, `fetched_at`, `age_seconds` |
| `stocks` | `items` | `symbol`, `status`, `price`, `change_percent`, `market_time`, `fetched_at`, `age_seconds`; topo: `currency`, `token_configured` |
| `currencies` | `items` | `symbol`, `name`, `kind`, `status`, `bid`, `ask`, `change_percent`, `provider_time`, `fetched_at` |
| `quotes` | `quotes` | `symbol`, `status`, `price`, `change_percent`, `market_time`, `age_seconds`. Demonstração de quatro ações; prefira `stocks` |

`indicators`: `selic_target`, `cdi`, `ipca_month`, `ipca_12m`, `tr`.

## Status
| Valor | Como apresentar |
|---|---|
| `published` | Último valor publicado, com `reference_date` |
| `delayed` | Cotação com atraso |
| `stale` | Desatualizado: avisar e mostrar a data |
| `unavailable` | Sem dado; não preencher |
| `demo` | Fictício |

## Datas
`reference_date` é a data da série (no IPCA, o mês); `market_time` e `provider_time` são da fonte; `fetched_at` é quando a API consultou, em UTC (Brasília = UTC−3). Não troque um pelo outro. Se não houver data, diga.

## Observado em 2026-12-18
`indicators` em `live_feed` (Banco Central do Brasil, SGS, licença ODbL: cite a fonte); `stocks`, `currencies` e `quotes` em `demonstration`. O modo depende da configuração do servidor: confira sempre na resposta.

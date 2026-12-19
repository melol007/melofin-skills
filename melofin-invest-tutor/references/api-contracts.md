# Rotas usadas

Fonte: https://api.melofin.tech/openapi.json (consultado em 2026-12-18). Em divergência, o OpenAPI prevalece.

- `GET /api/v1/market/indicators`: `mode`, `failure`, `items[]` (`id` `selic_target`|`cdi`|`ipca_month`|`ipca_12m`|`tr`, `value`, `status`, `reference_date`). Só use `published`.
- `POST /api/v1/pf/metas` (JSON): `rates` obrigatório (`selic_annual_percent`, `tr_monthly_percent`, `cdi_annual_percent`, `cdb_percent_of_cdi`); `initial_amount`, `monthly_contribution`, `months`, `target_amount`. Devolve `scenarios[]` (`product`, `gross_balance`, `iof`, `income_tax`, `custody_fee`, `net_balance`), `assumptions`, `limitations`. Cenários com taxas constantes; transcreva os limites.
- `GET /api/v1/educacao/guia-pdf`: devolve o PDF. Só baixe quando a pessoa pedir.

Exemplo de pedido:

```json
{"initial_amount": "1000.00", "monthly_contribution": "0", "months": 12,
 "rates": {"selic_annual_percent": "13.75", "tr_monthly_percent": "0.14", "cdi_annual_percent": "13.65", "cdb_percent_of_cdi": "100"}}
```

Erros: `422` dado inválido (`error.details`); `429` aguarde. **Nunca simule uma resposta.**

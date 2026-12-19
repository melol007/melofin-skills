# Contratos de Pessoa Física (API v0.1.0)

Fonte: https://api.melofin.tech/openapi.json (consultado em 2026-12-18). Em divergência, o OpenAPI prevalece. Sem autenticação. Valores monetários e taxas vêm como texto decimal.

## POST /api/v1/pf/financiamento (JSON)
Obrigatórios: `asset_value`, `rate_percent` (1 = 1%), `rate_period` (`monthly`|`annual`), `term_months` (1 a 420).
Opcionais: `down_payment`, `annual_rate_type` (`effective`|`nominal`), `system` (`sac`|`price`|`both`), `extra_amortizations[]` (`month`, `amount`), `extra_strategy` (`reduce_term`|`reduce_payment`), `monthly_income`, `asset_type` (`auto`|`imovel`).
Resposta: `rules_version`, `financed_amount`, `down_payment`, `monthly_rate_percent`, `term_months`, `asset_type`, `results[]` (`system`, `summary`, `income_commitment`, `extra_effect`, `recommended_minimum_income`, `amortization_impact`, `schedule[]`), `assumptions`, `limitations`.
`summary`: `months`, `first_payment`, `last_payment`, `highest_payment`, `total_interest`, `total_extra_amortization`, `total_paid`, `total_cost`.

## POST /api/v1/pf/metas (JSON)
Obrigatório: `rates` com as taxas de ao menos um cenário: `selic_annual_percent` (Tesouro Selic), Selic + `tr_monthly_percent` (poupança), `cdi_annual_percent` + `cdb_percent_of_cdi` (CDB).
Opcionais: `initial_amount`, `monthly_contribution`, `months` (1 a 600), `target_amount` (meta líquida).
Resposta: `rules_version`, `rules_consulted_on`, `solved_for` (`balance`|`monthly_contribution`|`months`), `scenarios[]` (`product`, `monthly_rate_percent`, `target_reached`, `months`, `monthly_contribution`, `total_contributed`, `gross_balance`, `iof`, `income_tax`, `custody_fee`, `net_balance`, `net_gain`, `action_plan{shortfall, required_contribution, months_needed}`, `evolution[]`), `sources`, `assumptions`, `limitations`.

## POST /api/v1/pf/fatura (multipart)
Campo `files` (um ou mais: CSV, OFX, QFX ou PDF com texto). Opcionais: `purchase_sign` (`positive`|`negative`), `statement_date`, `monthly_budget`, `declared_total`, `monthly_income`, `date_column`, `amount_column`, `description_column`, `delimiter` (`;` `,` `|` `tab`), `decimal_format` (`br`|`en`), `date_format` (`iso`|`dmy`|`mdy`), `encoding` (`utf-8`|`cp1252`).
Resposta: `rules_version`, `files[]` (`status` `read`|`duplicate_file`), `summary` (`period_start`, `period_end`, `purchases`, `refunds`, `net_spending`, `payments`, `future_installments`, `declared_total`, `difference_to_declared`), `by_category`, `by_month`, `top_merchants`, `top_merchants_percent`, `recurring`, `atypical`, `budget`, `entries[]`, `issues[]`, `income_analysis` (se `monthly_income`), `limitations`.

## Exportações (mesma entrada)
`.../financiamento/pdf`, `.../metas/pdf`, `.../fatura/pdf`, `.../fatura/excel`. Só quando o usuário pedir o arquivo.

## GET /api/v1/market/indicators
`mode`, `source`, `cache_seconds`, `failure`, `notice`, `items[]` (`id` `selic_target`|`cdi`|`ipca_month`|`ipca_12m`|`tr`, `value`, `unit`, `status` `published`|`stale`|`unavailable`|`demo`, `reference_date`, `fetched_at`).

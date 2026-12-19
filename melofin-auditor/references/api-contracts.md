# Contratos da API MeloFin (v0.1.0)

Fonte: https://api.melofin.tech/openapi.json (consultado em 2026-12-18). Docs: https://api.melofin.tech/docs. Em caso de divergência, o OpenAPI prevalece.

Sem autenticação. Envios em `multipart/form-data`. Limites atuais: 5 MB por arquivo, 10 MB por requisição, 30 POSTs/min por cliente; ZIP com até 100 XMLs. Valores monetários vêm como texto decimal. Erros: `{"error":{"code","message","details":[{"field","code"}]}}`.

## Saúde e mercado
- `GET /healthz` → `status`, `version`, `environment`.
- `GET /api/v1/health` → `status`, `service`, `version`, `api_version`.
- `GET /api/v1/market/{quotes,stocks,currencies,indicators}`: dados informativos, fora do escopo desta skill. Cada resposta traz `mode` (`live_feed`|`demonstration`) e `source`; **nunca** usar como evidência no workpaper, e valores com `mode: demonstration` são fictícios.

## POST /api/v1/fiscal/nfe/analyze
Campo: `file` (XML 4.00 ou ZIP só de XMLs).
Resposta: `rules_version`; `summary` (`received`, `parsed`, `rejected`, `issues`, `findings`); `documents[]` (`index`, a partir de 0; `sha256`, `status` `parsed`|`rejected`, `error_code`, `model`, `series`, `number`, `masked_access_key`, `issued_at`, `environment`, `has_protocol`, `item_count`, `invoice_total`, `issues[]{code,path}`, `findings[]{code,path,severity,expected,found,documents}`, `truncated`); `batch_findings[]`; `xsd_validation` e `signature_validation` = `not_performed`; `sefaz_authorization` = `not_checked`; `limitations[]`.
`has_protocol` não comprova autorização.

## POST /api/v1/rtc/check
Campos: `file` (um XML), `reference_date` (opcional, `AAAA-MM-DD`; padrão: emissão).
Resposta: `catalog_version`, `reference_date`, `reference_date_source` (`informed`|`issue_date`), `model`, `context`, `item_count`, `status` (`no_applicable_rules`|`alerts`|`no_alerts_from_applied_rules`), `applied_rules[]` (`rule_id`, `revision`, `effective_from`, `effective_to`, `taxes`, `scope`, `source{url,act,provision,consulted_on}`), `alerts[]` (`code` `required_field_missing`|`scope_undetermined`|`items_not_available`, `severity` `human_review_required`, `items`, `message`, `rule`), `limitations[]`.
Não calcula IBS, CBS ou IS.

A regra aplicada depende de `reference_date`: a mesma `rule_id` pode vir com outra `revision` e vigência (em 2027 há revisão própria no catálogo). Leia `catalog_version` e `applied_rules[]` de cada resposta; não presuma revisões. `effective_to` é o fim do alcance daquela revisão no catálogo e pode não ser prazo legal (leia `scope`). Data sem regra no catálogo retorna `no_applicable_rules`, o que **não** significa conformidade.

## POST /api/v1/reconciliation/ofx-csv
Campos: `ofx_file`, `csv_file`; opcionais `date_column`, `amount_column`, `description_column`, `document_column`, `counterparty_column`, `delimiter` (`;` `,` `|` `tab`), `decimal_format` (`br`|`en`), `date_format` (`iso`|`dmy`|`mdy`), `encoding` (`utf-8`|`cp1252`), `window_days` (0–30, padrão 3), `ledger_sign` (`same`|`inverted`).
Resposta: `rules_version`, `summary` (`bank_transactions`, `ledger_rows`, `matches`, `ambiguous`, `unmatched_bank`, `unmatched_ledger`, `rejected_bank`, `rejected_ledger`), `interpretation`, `bank[]`, `ledger[]`, `matches[]` (`kind` `one_to_one`|`grouped`|`partial`|`amount_divergence`|`date_divergence`; `basis` `reference`|`same_day`|`date_window`; `bank`, `ledger`, `difference`), `ambiguous[]`, `unmatched_bank`, `unmatched_ledger`, `duplicate_bank`, `duplicate_ledger`, `bank_issues`, `ledger_issues`, `limitations`.

## POST /api/v1/audit/journal-anomalies
Campos: `file` (CSV); opcionais `date_column`, `amount_column`, `description_column`, `document_column`, `counterparty_column`, `account_column`, `delimiter`, `decimal_format`, `date_format`, `encoding`, `seed` (padrão 0), `sample_size` (0–500, padrão 25), `outlier_threshold` (3.5), `round_multiple` (1000), `concentration_threshold` (0.20).
Resposta: `rules_version`, `file_sha256`, `rows_analyzed`, `rows_rejected`, `total_absolute`, `delimiter`, `decimal_format`, `date_format`, `parameters`, `findings[]{code,lines,line_count,metric}`, `finding_count`, `not_evaluated[]`, `benford{status: exploratory_signal|insufficient_data, rows, observed, expected, mean_absolute_deviation, note}`, `sample[]{line,date,amount}`, `row_issues[]`, `limitations[]`.
Guarde `file_sha256` + `seed` para reproduzir a amostra.

## POST /api/v1/ap/three-way-match
Campos (ao menos dois arquivos): `xml_file` (XML ou ZIP), `csv_file` (contas a pagar), `ofx_file`; opcionais de CSV (`date_column`, `amount_column`, `description_column`, `document_column`, `counterparty_column`, `due_date_column`, `tax_id_column`, `delimiter`, `decimal_format`, `date_format`, `encoding`, `window_days`).
Resposta: `rules_version`, `matching_rules_version`, `sources`, `documents[]` (`index` a partir de 0, `sha256`, `error_code`, `number`, `masked_access_key`, `total`, `parse_issues`), `invoices[]` (`index`, o mesmo de `documents`; `duplicate_of`, `payable_lines`; `supplier`, `document`, `amount`, `due_date`: `ok`|`divergent`|`unverified`|`not_found`|`not_checked`; `settlement`: `paid`|`paid_off_date`|`partial`|`amount_divergence`|`ambiguous`|`not_found`|`not_checked`; `amount_difference`, `payments`, `notices`), `payables[]`, `payables_without_invoice`, `credit_lines`, `ambiguous_payables`, `duplicate_payables`, `unmatched_payments`, `row_issues`, `incomplete`, `limitations`.

### `invoices[].notices`
| Valor | O que dizer ao usuário |
|---|---|
| `homologation_environment` | O XML é do ambiente de homologação (teste). Sinalize: não tratar como documento de produção sem confirmar. |
| `not_a_purchase` | Nota não relacionada como compra (ajuste, devolução, crédito ou débito). `not_checked` aqui não é erro nem aprovação; tratar à parte. |

### `credit_lines`
Linhas do CSV (cabeçalho = linha 1) com sinal oposto ao do saldo, tratadas como estorno. Liste-as para conferência. O estorno só é abatido na liquidação quando há um único título com o mesmo documento; `amount_difference` é a soma dos títulos menos o valor da nota e pode refletir o estorno.

Se `incomplete` = `true`, declare no workpaper que parte dos dados ficou de fora.

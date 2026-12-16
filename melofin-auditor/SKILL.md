---
name: melofin-auditor
description: Orquestra triagens contábeis e fiscais na API MeloFin (NF-e/NFC-e, IBS/CBS, conciliação OFX x CSV, anomalias em lançamentos e three-way match) e gera um workpaper de revisão. Use quando o usuário pedir para analisar XML de nota, extrato OFX, razão ou contas a pagar em CSV.
---

# MeloFin Auditor

Revisão preliminar de arquivos contábeis e fiscais com a API `https://api.melofin.tech`. A API faz triagem: não consulta a SEFAZ, não valida XSD nem assinatura e não emite parecer.

## Fluxo obrigatório

1. **Entenda o escopo**: quais arquivos, qual período, qual pergunta de auditoria.
2. **Privacidade**: leia `references/privacy-and-security.md`. Antes de qualquer envio, liste os arquivos (nome e tamanho), informe o destino (`api.melofin.tech`) e **peça autorização explícita**.
3. **Aqueça a API** (Render Free hiberna): `python scripts/melofin_client.py health`. A primeira resposta pode levar cerca de 1 minuto; o cliente repete sozinho.
4. **Escolha o endpoint** (tabela abaixo) e execute. Contratos completos em `references/api-contracts.md`.
5. **Registre** o resultado no modelo `references/workpaper-template.md`.

## Roteamento

| Necessidade | Comando | Endpoint |
|---|---|---|
| Estrutura e aritmética de NF-e/NFC-e 4.00 (XML ou ZIP) | `nfe nota.xml` | `POST /api/v1/fiscal/nfe/analyze` |
| Regras versionadas de IBS/CBS (um XML) | `rtc nota.xml [--field reference_date=2026-09-01]` | `POST /api/v1/rtc/check` |
| Extrato OFX/QFX x razão CSV | `reconcile extrato.ofx razao.csv` | `POST /api/v1/reconciliation/ofx-csv` |
| Exceções em lançamentos, Benford e amostra | `journal razao.csv --field seed=42` | `POST /api/v1/audit/journal-anomalies` |
| Compra x contas a pagar x extrato (ao menos 2) | `threeway --xml nf.xml --csv ap.csv --ofx extrato.ofx` | `POST /api/v1/ap/three-way-match` |

Todos os comandos são `python scripts/melofin_client.py <comando>`, executados a partir da pasta desta skill. Opções de formulário entram com `--field nome=valor`; `--out resultado.json` salva a resposta.

### Alternativa com curl

```bash
curl --max-time 120 -F "file=@nota.xml" https://api.melofin.tech/api/v1/fiscal/nfe/analyze
```

## Erros

- Corpo de erro: `{"error": {"code", "message", "details"}}`.
- `413` arquivo acima do limite; `415` tipo não aceito; `422` conteúdo ou parâmetro inválido (corrija, não repita igual); `429` aguarde o `Retry-After`.
- Falha persistente: informe o usuário. **Nunca simule uma resposta da API.**

## Como interpretar

- Reporte apenas campos que vieram na resposta. Sempre transcreva `limitations`.
- `no_alerts_from_applied_rules` significa só que as regras listadas em `applied_rules` não dispararam, não que a nota está conforme.
- Conciliação e three-way match são **sugestões**; nada é dado como conciliado ou pago.
- Benford e anomalias são sinais para revisão, **nunca prova de fraude**.
- Materialidade só é usada se o usuário informar; caso contrário registre "não definida".
- Índices: `documents[].index` é a posição do arquivo; `line` é a linha do CSV; `position` é a posição no OFX.

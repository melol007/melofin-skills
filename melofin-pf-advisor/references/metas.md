# Metas e reserva

1. Colete: valor inicial, aporte mensal, prazo e meta líquida (a API resolve o que faltar, ver `solved_for`), e o percentual do CDI do CDB oferecido.
2. Taxas: a API exige que sejam informadas.

```bash
python scripts/melofin_pf.py indicadores
```

| Indicador | Campo em `rates` |
|---|---|
| `selic_target` | `selic_annual_percent` |
| `cdi` | `cdi_annual_percent` |
| `tr` | `tr_monthly_percent` (é a TR do período iniciado na data: diga que a usou como mensal) |

Confira **cada item**: só use `published`; `stale` apenas avisando a data; `unavailable`, `demo` ou `mode: demonstration` não usar. Falhas parciais acontecem (`failure`): peça a taxa ao usuário ou omita o cenário, e diga qual ficou de fora. Informe fonte e `reference_date`.

3. Envie (exemplo em `tests/fixtures/metas.json`):

```bash
python scripts/melofin_pf.py metas pedido.json --resumo
```

4. Tabela por produto: saldo bruto, IOF, IR, custódia, **líquido**, e `action_plan` quando a meta não é alcançada.

## Como interpretar
- São cenários com taxas constantes, não promessa de rendimento nem recomendação. Não declare um "melhor investimento": mostre a diferença e os fatores que o cálculo não cobre (liquidez, FGC, risco do emissor, marcação a mercado, inflação).
- Ganho real: compare com o IPCA apenas como contexto; a API não desconta inflação.

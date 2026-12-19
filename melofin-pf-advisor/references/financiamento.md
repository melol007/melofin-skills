# Financiamento SAC x Price

1. Colete: valor do bem, entrada, taxa (**mensal ou anual, efetiva ou nominal**), prazo em meses; opcionais: renda, amortizações extras e se prefere reduzir prazo ou parcela. Sem taxa, peça a do contrato ou da proposta; não presuma.
2. Crie o JSON (exemplo em `tests/fixtures/financiamento.json`) e envie:

```bash
python scripts/melofin_pf.py financiamento pedido.json --resumo
```

Sem `--resumo` vem o cronograma completo; use só se o usuário quiser a tabela.

3. Compare em uma tabela: primeira e última parcela, maior parcela, juros totais, custo total, meses.

## Como interpretar
- SAC começa mais caro e, em geral, paga menos juros; Price começa mais baixa. Qual serve depende do orçamento: não escolha pelo usuário.
- Amortização: compare `extra_effect` (juros e meses poupados) e `amortization_impact`.
- `income_commitment` e `recommended_minimum_income` usam a referência de 30% da renda; não é aprovação de crédito.
- Não é o CET: faltam seguros, tarifas, IOF e correção (TR, IPCA). Peça o CET à instituição para comparar propostas.

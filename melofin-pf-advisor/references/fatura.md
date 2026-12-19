# Fatura de cartão

1. Peça o arquivo (CSV ou OFX de preferência; PDF precisa ter texto, não há OCR). Opcionais: renda líquida mensal, orçamento, total impresso na fatura.
2. Autorização e redação: `privacidade.md`.
3. Envie:

```bash
python scripts/melofin_pf.py fatura fatura.csv --field monthly_income=5000 --field declared_total=429.80
```

4. Apresente, nesta ordem: período; `net_spending` (compras menos estornos, sem pagamentos); categorias; maiores estabelecimentos; recorrentes; `future_installments`; renda, se informada.

## Como interpretar
- Categorias são sugeridas por termos: cite as de `category_confidence: low` e a categoria `outros` para o usuário conferir.
- `duplicate_status: confirmed` sai das somas; `possible` continua somado. Arquivo repetido vem como `duplicate_file`.
- `difference_to_declared` diferente de zero ou `issues` não vazio: avise que pode haver linhas não lidas.
- Recorrentes, atípicos e parcelas futuras são indícios, não confirmação.
- `income_analysis` usa a referência 50/30/20 e só enxerga a fatura: não conclua que o resto da renda está poupado, mesmo que `poupanca` apareça `equilibrada`.
- Sinal das compras invertido: repita com `--field purchase_sign=negative` (ou `positive`). PDF: informe `statement_date`.
- Sem julgamento sobre hábitos; sugira ações e deixe a decisão com o usuário.

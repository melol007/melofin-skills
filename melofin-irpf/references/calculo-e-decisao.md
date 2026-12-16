# Cálculo e decisão

Valores e fontes em `valores-e-fontes.json`.

## 1. Vou pagar ou receber?

Perguntas, nesta ordem:
1. Quanto recebeu de salário, pró-labore, aposentadoria ou aluguel no ano, **somando todas as fontes** (sem 13º e PLR)?
2. Quanto de IR foi retido (informe de rendimentos) ou pago no carnê-leão?
3. Quanto pagou de INSS, saúde, educação, PGBL e pensão judicial?
4. Tem dependentes?

Conta:
1. **Base** = rendimentos tributáveis − deduções (ou desconto simplificado).
2. **Imposto** = base × alíquota − parcela a deduzir (tabela anual).
3. **Redução** (Lei 15.270/2025), pelos rendimentos tributáveis: até R$ 60.000, zera o imposto (até R$ 2.694,15); de R$ 60.000,01 a R$ 88.200, redução = 8.429,73 − 0,095575 × rendimentos; acima, não há.
4. **Saldo** = imposto − IR retido − carnê-leão. Positivo: pagar. Negativo: receber.

Com salário mensal, lembre que a isenção até R$ 5.000 por mês vale para a retenção; no ajuste anual, o que conta é a soma do ano.

## 2. Preciso declarar?

**Declaração 2027 (ano-base 2026): critérios a confirmar.** Os abaixo são os de 2026 (ano-base 2025), só como referência e com status `conferir`. Basta um "sim":

1. Rendimentos tributáveis acima de R$ 35.584,00?
2. Isentos ou tributados só na fonte acima de R$ 200.000,00?
3. Bens acima de R$ 800.000,00 em 31/12?
4. Receita rural acima de R$ 177.920,00, ou quer compensar prejuízo rural?
5. Vendas em bolsa acima de R$ 40.000,00, ou ganho sujeito a imposto?
6. Ganho de capital na venda de bens, ou usou a isenção de reinvestimento em imóvel em 180 dias?
7. Passou a morar no Brasil no ano, tem aplicações, dividendos ou trust no exterior?

Há outros casos (saída definitiva, espólio): conferir a página oficial. Mesmo sem obrigação, quem teve IR retido pode declarar para restituir.

## 3. Simplificada ou completa?

- **Simplificada:** desconto de 20% dos rendimentos tributáveis, sem comprovantes, até R$ 17.640,00 (ano-base 2026).
- **Completa:** soma das deduções reais.
- Regra prática: se as deduções reais passam do desconto simplificado, a completa tende a ganhar. Compare sempre pelo **saldo final** (o script faz os dois).
- Depois do fim do prazo não se troca de modelo (`conferir`).

## 4. Roteiro da primeira declaração

1. Verifique a obrigatoriedade (§2).
2. Crie ou acesse sua conta gov.br você mesmo, somente no site oficial.
3. Junte os documentos (checklist em `declaracao-pratica.md`).
4. Abra o **Meu Imposto de Renda** (online ou app) ou o programa da Receita. Se disponível, use a pré-preenchida e **confira cada linha** com os informes.
5. Preencha: identificação → dependentes → rendimentos tributáveis → isentos e exclusivos → pagamentos e deduções → bens e dívidas.
6. Compare simplificada x completa no resumo do programa.
7. Resolva as pendências, envie e **guarde o recibo**.
8. Pague o DARF, se houver, ou acompanhe a restituição.
9. Consulte o processamento depois de alguns dias para ver se há pendência.

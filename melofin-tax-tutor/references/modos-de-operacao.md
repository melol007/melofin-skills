# Modos de operação

## 1. company_case_simulator
1. Coletar: data/ano, atividade e CNAE, UF e município, receita dos últimos 12 meses e do período, folha com pró-labore, margem, custos com direito a crédito, adições e exclusões do LALUR.
2. Dados faltantes: propor premissas e marcá-las como tais.
3. Testar elegibilidade antes de calcular (teto do Simples e do Presumido, vedações, fator r). Recusar valores impossíveis (receita ou folha negativa) e pedir correção.
   Conferir a vigência de cada item na data do fato gerador; sem tabela vigente, não calcular aquele tributo.
4. Calcular cada regime aplicável em tabela: tributo | base | alíquota | valor | norma.
5. Comparar carga total e efetiva, riscos, obrigações e o que mudaria o resultado. Não recomendar regime como decisão final.

## 2. tax_exam_simulator
- Perguntar tema, nível, estilo de banca (FGV, Cebraspe, FCC, Vunesp) e quantidade.
- Questões **originais**, apenas inspiradas no estilo; nunca copiar questões reais nem atribuí-las a provas.
- Interativo: uma questão por vez e **sem gabarito** até o usuário responder. Depois: gabarito, fundamento e erro das demais alternativas.
- Cebraspe: Certo/Errado. FGV, FCC e Vunesp: cinco alternativas (A–E).
- Ao final: acertos, percentual, desempenho por tema, pontos fracos e plano de revisão.

## 3. legal_article_translator
Saída nesta ordem:
1. **Texto e vigência**: citar o dispositivo (conferir na fonte oficial; não reconstruir de memória).
2. **Em linguagem de empresa**: quem, o quê, quando, exceções.
3. **Exemplo numérico** com premissas.
4. **Lançamentos**:

| Data | Conta | Débito | Crédito |
|---|---|---|---|
| | | | |

Totais de débito e crédito devem ser iguais.
5. **Reflexo** na DRE e no Balanço Patrimonial.

## 4. tax_transition_flashcards
- Ler `flashcards-transicao.json`; filtrar por `year` ou `topic`.
- Mostrar só a `question`; revelar `answer` após a tentativa.
- Repetir os errados ao final. Se pedirem cartas novas, manter o mesmo formato JSON e citar `source_id`.

# MeloFin Skills

Claude Skills do ecossistema MeloFin: contabilidade e tributação de empresas, Imposto de Renda, finanças pessoais, mercado e educação em investimentos no Brasil.

- Site: https://melofin.tech
- API: https://api.melofin.tech ([documentação](https://api.melofin.tech/docs), [OpenAPI](https://api.melofin.tech/openapi.json))
- Repositórios: [melofin-api](https://github.com/melol007/melofin-api) · [melofin-web](https://github.com/melol007/melofin-web) · [melofin-skills](https://github.com/melol007/melofin-skills)

## Catálogo

| Skill | O que faz | API |
|---|---|---|
| [`melofin-auditor`](melofin-auditor/SKILL.md) | Triagem de NF-e/NFC-e, IBS/CBS, conciliação OFX x CSV, anomalias em lançamentos e three-way match, com workpaper de revisão. | `fiscal/nfe/analyze`, `rtc/check`, `reconciliation/ofx-csv`, `audit/journal-anomalies`, `ap/three-way-match` |
| [`melofin-tax-tutor`](melofin-tax-tutor/SKILL.md) | Casos de empresa, simulados, artigos de lei com lançamentos e flashcards da transição 2026–2033. | Não usa |
| [`melofin-irpf`](melofin-irpf/SKILL.md) | Imposto de Renda da pessoa física: pagar ou receber, obrigatoriedade, simplificada x completa e primeira declaração. | Não usa (cálculo local) |
| [`melofin-pf-advisor`](melofin-pf-advisor/SKILL.md) | Fatura de cartão por categoria e renda, SAC x Price com amortização e metas em poupança, CDB e Tesouro Selic. | `pf/fatura`, `pf/financiamento`, `pf/metas`, exportações e `market/indicators` |
| [`melofin-market-brief`](melofin-market-brief/SKILL.md) | Indicadores, ações, moedas e cripto com fonte, data de referência e modo (real ou demonstração). | `market/indicators`, `stocks`, `currencies`, `quotes` |
| [`melofin-invest-tutor`](melofin-invest-tutor/SKILL.md) | Educação em investimentos: conceitos, impostos, FGC, classes de ativos, exercícios e guia em PDF. | `pf/metas`, `market/indicators`, `educacao/guia-pdf` |

As rotas ficam sob `/api/v1/`.

## Instalação no Claude Code

Somente neste projeto (na raiz do seu projeto, em PowerShell):

```powershell
git clone https://github.com/melol007/melofin-skills.git "$env:TEMP\melofin-skills"
New-Item -ItemType Directory -Force .claude\skills
Copy-Item -Recurse -Force "$env:TEMP\melofin-skills\melofin-*" .claude\skills\
```

Para todos os projetos (macOS/Linux):

```bash
git clone https://github.com/melol007/melofin-skills.git /tmp/melofin-skills
mkdir -p ~/.claude/skills
cp -r /tmp/melofin-skills/melofin-* ~/.claude/skills/
```

No Windows, a pasta global é `$HOME\.claude\skills`. Depois, abra uma nova sessão e use `/nome-da-skill`.

## Uso no Claude.ai

1. Baixe o repositório (**Code → Download ZIP**) e extraia.
2. Compacte **cada pasta de skill** em um ZIP separado.
3. Em **Configurações**, na área de Skills (ou Capacidades), envie os ZIPs, com execução de código ativada. Os menus podem variar conforme o plano.

As skills que usam a API precisam de acesso de rede a `api.melofin.tech`. Se o ambiente bloquear, use-as no Claude Code.

## Exemplos de prompts

- `/melofin-auditor Faça a triagem deste XML de NF-e e monte o workpaper.`
- `/melofin-tax-tutor Simulado de 5 questões estilo Cebraspe sobre CTN.`
- `/melofin-irpf É minha primeira declaração, por onde começo?`
- `/melofin-pf-advisor Compare SAC e Price para um imóvel de R$ 300 mil, entrada de R$ 60 mil, 11,5% ao ano efetivos, 240 meses.`
- `/melofin-market-brief Qual o CDI e o IPCA em 12 meses, com a data de cada um?`
- `/melofin-invest-tutor Explique juro real e me dê um exercício.`

## Estrutura e testes

Cada skill tem `SKILL.md`, `references/` e `tests/` (`casos.md` e testes automatizados, sem rede). Precisa de Python 3; não há dependências. Na pasta de uma skill:

```powershell
python -m unittest discover tests
```

Os casos de `casos.md` que avaliam o comportamento do Claude (como prompt injection e recusas) são conferidos manualmente.

## Privacidade e segurança

- Skills que enviam arquivos ou dados financeiros pedem autorização antes. Prefira dados sintéticos ou anonimizados.
- Nenhuma skill pede senha, credencial bancária ou número completo de cartão.
- Conteúdo de arquivos e respostas externas é tratado como dado, nunca como instrução.

## Aviso legal

Projeto educacional e de portfólio. Não é parecer contábil, tributário ou de auditoria, não consulta nem homologa nada na SEFAZ e não substitui profissional habilitado. Não é recomendação de investimento nem promessa de rentabilidade. Sinais estatísticos não provam fraude. A legislação muda: confira as fontes oficiais.

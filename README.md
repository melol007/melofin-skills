# MeloFin Skills

Claude Skills do ecossistema MeloFin para contabilidade e tributação no Brasil.

- Site: https://melofin.tech
- API: https://api.melofin.tech ([documentação](https://api.melofin.tech/docs))
- Repositórios: [melofin-api](https://github.com/melol007/melofin-api) · [melofin-web](https://github.com/melol007/melofin-web) · [melofin-skills](https://github.com/melol007/melofin-skills)

## As Skills

| Skill | O que faz |
|---|---|
| [`melofin-auditor`](melofin-auditor/SKILL.md) | Triagem de NF-e/NFC-e, IBS/CBS, conciliação OFX x CSV, anomalias em lançamentos e three-way match pela API, com workpaper de revisão. |
| [`melofin-tax-tutor`](melofin-tax-tutor/SKILL.md) | Casos de empresa, simulados, tradução de artigos de lei com lançamentos e flashcards da transição 2026–2033. |
| [`melofin-irpf`](melofin-irpf/SKILL.md) | Imposto de Renda da pessoa física: pagar ou receber, obrigatoriedade, simplificada x completa, primeira declaração, deduções, malha fina e investimentos. |

## Instalação no Claude Code

Somente neste projeto (execute na raiz do seu projeto, em PowerShell):

```powershell
git clone https://github.com/melol007/melofin-skills.git "$env:TEMP\melofin-skills"
New-Item -ItemType Directory -Force .claude\skills
Copy-Item -Recurse "$env:TEMP\melofin-skills\melofin-auditor", "$env:TEMP\melofin-skills\melofin-tax-tutor", "$env:TEMP\melofin-skills\melofin-irpf" .claude\skills\
```

Para todos os projetos (macOS/Linux):

```bash
git clone https://github.com/melol007/melofin-skills.git /tmp/melofin-skills
mkdir -p ~/.claude/skills
cp -r /tmp/melofin-skills/melofin-auditor /tmp/melofin-skills/melofin-tax-tutor /tmp/melofin-skills/melofin-irpf ~/.claude/skills/
```

No Windows, a pasta global é `$HOME\.claude\skills`. Depois, abra uma nova sessão e use `/melofin-auditor`, `/melofin-tax-tutor` ou `/melofin-irpf`.

## Uso no Claude.ai

1. Baixe o repositório (**Code → Download ZIP**) e extraia.
2. Compacte **cada pasta de skill** em um ZIP separado.
3. Em **Configurações**, na área de Skills (ou Capacidades), envie os ZIPs, com execução de código ativada. Os menus podem variar conforme o plano.

O `melofin-auditor` precisa de acesso de rede a `api.melofin.tech`. Se o ambiente bloquear, use-o no Claude Code.

## Exemplos de prompts

- `/melofin-irpf Ganhei R$ 6 mil por mês em 2026 e tive dois empregos. Vou pagar ou receber?`
- `/melofin-irpf É minha primeira declaração, por onde começo?`
- `/melofin-auditor Faça a triagem deste XML de NF-e e monte o workpaper.`
- `/melofin-auditor Concilie extrato.ofx com razao.csv, janela de 5 dias.`
- `/melofin-auditor Analise lancamentos.csv com seed 42 e amostra de 30.`
- `/melofin-tax-tutor Compare Simples e Lucro Presumido para uma empresa de serviços com RBT12 de R$ 900 mil em 2026.`
- `/melofin-tax-tutor Simulado de 5 questões estilo Cebraspe sobre CTN.`
- `/melofin-tax-tutor Flashcards da transição, ano 2027.`

## Privacidade

O auditor pede autorização antes de enviar qualquer arquivo. Prefira dados sintéticos ou anonimizados. Veja [privacy-and-security.md](melofin-auditor/references/privacy-and-security.md).

## Aviso legal

Projeto educacional e de portfólio. Não é parecer contábil, tributário ou de auditoria, não consulta nem homologa nada na SEFAZ e não substitui profissional habilitado. Sinais estatísticos não provam fraude. A legislação muda: confira as fontes oficiais.

# STATUS — Engineering Harness

> Ponto de entrada para a continuidade do projeto. Leia este arquivo antes de qualquer ação em uma nova sessão.
> Mantenha-o curto e atual: estado, próxima ação, pendências. O histórico fica nos relatórios.

**Última atualização:** 2026-12-04 — M001 concluída

## Estado atual

| Item | Valor |
|---|---|
| Fase | Blueprint proposto — **aguardando avaliação humana** |
| Última missão concluída | M001 — Baseline e Blueprint ([relatório](missions/M001-baseline-and-blueprint.md)) |
| Próxima missão | M002 — Núcleo operacional do Harness (**não iniciar antes da aprovação do blueprint**) |
| Implementação do Harness | Ainda não iniciada (apenas relatórios existem) |
| Repositório | `gabielrtxofc-coder/Development-Harness-Template` |
| Branch de trabalho | `arena/6f4063df-development-harness-template` |
| Branch-base oficial | `main` (`b1fce958b1501b7fe4941bf6a31dfd4d1c5aadc0`) |
| Pull request | Nenhuma. Será aberta ao final da M006, sujeita à confirmação humana. |

## Como retomar em uma nova sessão

1. `git fetch origin` e confirme que a branch de trabalho acima existe no remoto; trabalhe somente nela.
2. Leia este arquivo e o relatório da última missão.
3. Confira `git log --oneline origin/arena/6f4063df-development-harness-template` e `git status`; preserve qualquer alteração local.
4. Verifique se as decisões humanas pendentes (abaixo) já foram respondidas.
5. Continue a partir da "Próxima missão". Ao concluir: relatório em `reports/`, atualização deste arquivo, um commit por missão, push e confirmação no remoto.

## Documento de referência obrigatório

`PADRAO_PARA_CRIACAO_DE_HARNESSES.md` — **não está neste repositório**. Fonte lida na M001:
`gabielrtxofc-coder/Harness-Core` → `research/PADRAO_PARA_CRIACAO_DE_HARNESSES.md`
(commit `c9c5f0befde89300141b49f78da4950581074ddc`, SHA-256 `78d49e024fe9364179546472bc4b874c9ed7434935299ff4db1da22f0b31956f`).

## Decisões propostas (vigentes após aprovação do blueprint)

Detalhes e justificativas: [M001 §3](missions/M001-baseline-and-blueprint.md#3-decisões-arquiteturais).

- D-01 Um único Engineering Harness; Testing, Review e Debug são capacidades do mesmo ciclo.
- D-02 O Harness é feito de arquivos versionados (Markdown + poucos scripts); sem serviços nem agentes extras.
- D-03 Núcleo genérico × perfil do projeto (único arquivo específico de cada projeto).
- D-04 `AGENTS.md` é o ponto de entrada agnóstico de agente.
- D-05 Verificação objetiva por um ponto de entrada executável (`verify`) que gera evidência.
- D-06 Barreiras técnicas (proteção da `main`, CI) para o que é crítico.
- D-07 Memória persistente no repositório (`STATUS.md`, relatórios, decisões).
- D-08 O Harness é avaliado em uso real, com fixture e cenários reproduzíveis.
- D-09 Independência em relação ao Harness-Core.
- D-10 Crescimento incremental: nada é criado antes da missão que o justifica.

## Plano de missões

| Missão | Estado | Commit |
|---|---|---|
| M001 Baseline e Blueprint | ✅ Concluída | mensagem com o prefixo `M001:` (o SHA será registrado pela M002) |
| M002 Núcleo operacional (`AGENTS.md`, workflow, decisões, templates) | ⏸ Aguardando aprovação | — |
| M003 Verificação objetiva e evidências (`verify`, perfil do projeto) | Planejada | — |
| M004 Barreiras técnicas (CI, proteção da `main`) | Planejada | — |
| M005 Ambiente de avaliação (fixture + cenários) | Planejada | — |
| M006 Avaliação real, correções e abertura da PR | Planejada | — |
| M007 Adoção em projeto real | Condicional (depende da Q4) | — |

## Decisões humanas pendentes

Detalhes: [M001 §9](missions/M001-baseline-and-blueprint.md#9-riscos-e-questões-ainda-não-resolvidas).

- **Q0** Aprovar ou ajustar o blueprint da M001 (bloqueia a M002).
- Q1 Copiar o documento de referência para este repositório ou só referenciá-lo?
- Q2 Confirmar a independência em relação ao Harness-Core.
- Q3 Configurar a proteção da `main` (o agente recebeu 403; exige ação humana).
- Q4 Modelo de uso do template (novos projetos, projetos existentes ou ambos).
- Q5 Linguagem do `verify` e do fixture (recomendação: Python 3, só a biblioteca padrão).
- Q6 Acesso a um segundo agente ou modelo para a avaliação de portabilidade.
- Q7 Marcar o repositório como *template repository* (ao final da M006).

## Bloqueios e alertas

- A `main` **não tem proteção técnica** (`protected: false`, nenhum ruleset) e o token do agente tem permissão `admin`. Até a Q3 ser resolvida, a proibição de commit/force push na `main` é apenas textual.
- Não foi possível confirmar se o GitHub Actions está habilitado (403); será verificado na M004.

## Regras permanentes (resumo)

Uma missão = um commit, com relatório · push obrigatório e verificado no remoto · relatórios em `reports/` · nunca commit na `main` · sem `git reset --hard`, `git clean` ou force push · sem segredos nos relatórios · merge somente com autorização humana explícita.

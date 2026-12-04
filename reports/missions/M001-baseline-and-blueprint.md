# M001 — Baseline e Blueprint Arquitetural

| Campo | Valor |
|---|---|
| Missão | M001 — Baseline e Blueprint Arquitetural |
| Data | 2026-12-04 |
| Repositório | `gabielrtxofc-coder/Development-Harness-Template` |
| Branch de trabalho | `arena/6f4063df-development-harness-template` |
| Branch-base | `main` @ `b1fce958b1501b7fe4941bf6a31dfd4d1c5aadc0` |
| Resultado | Concluída — blueprint proposto, **aguardando avaliação humana** antes da M002 |
| Escopo | Inspeção, arquitetura e planejamento. Nenhuma implementação do Harness foi feita. |

---

## 1. Identificação do repositório e estado inicial

### 1.1 Repositório

| Item | Valor verificado |
|---|---|
| URL do remoto (`origin`) | `https://github.com/gabielrtxofc-coder/Development-Harness-Template.git` |
| Visibilidade | Pública |
| Branch padrão (oficial) | `main` |
| Branches remotas na inspeção | somente `main` (`git ls-remote origin`) |
| Branch de trabalho | `arena/6f4063df-development-harness-template`, criada a partir de `main` @ `b1fce95` (ainda não existia no remoto antes deste push) |
| Histórico | 1 commit: `b1fce95 Initial commit` |
| Pull requests | nenhuma aberta |
| Marcado como *template repository* no GitHub | não (`is_template: false`) |

### 1.2 Estado do Git

- `git status`: árvore limpa, nada a commitar. **Não havia alterações locais preexistentes**, portanto nada precisou ser preservado.
- Identidade de commit configurada: `gabielrtxofc-coder` (e-mail *noreply* do GitHub).

### 1.3 Estrutura existente

```text
Development-Harness-Template/
└── README.md        # conteúdo: "# Development-Harness-Template"
```

Não existem: `AGENTS.md`, `.github/`, `.gitignore`, código, testes, CI, documentação ou relatórios. O repositório está efetivamente vazio.

### 1.4 Arquivos de instrução disponíveis

- **No repositório:** nenhum (nenhum `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md` ou similar).
- **Documento de referência `PADRAO_PARA_CRIACAO_DE_HARNESSES.md`:** **não está neste repositório**. Foi localizado em outro repositório público do mesmo proprietário:
  - Local: `gabielrtxofc-coder/Harness-Core` → `research/PADRAO_PARA_CRIACAO_DE_HARNESSES.md`
  - Commit de `main` no momento da leitura: `c9c5f0befde89300141b49f78da4950581074ddc`
  - Blob SHA: `888a1b593465b9033303c370807f95bb8228845b` — 20.892 bytes, 382 linhas
  - SHA-256: `78d49e024fe9364179546472bc4b874c9ed7434935299ff4db1da22f0b31956f` — **coincide** com o hash registrado na decisão D-031 do Harness-Core como "cópia literal" do documento.
  - O documento foi **lido integralmente** (seções 1 a 12 e princípio final). Também foi feita busca no Notion conectado (somente leitura, nenhum resultado).

### 1.5 Contexto externo relevante (somente leitura)

O proprietário mantém outros repositórios relacionados, inspecionados apenas para localizar o documento de referência e evitar conflitos:

- `Harness-Core`: fundação com padrões próprios (`HARNESS_STANDARD.md`, `MISSION_STANDARD.md`, schemas, mecanismo de herança `extends`). Tem natureza de biblioteca/fundação de Harnesses. **Não foi adotado** como dependência, conforme a decisão "não construiremos uma Harness Library" (ver Q2 na seção 9).
- `Video-Harness`: Harness de domínio diferente; sem relação direta.

Nenhum artefato da sessão perdida foi procurado ou recuperado.

---

## 2. Diagnóstico do ambiente

### 2.1 Ferramentas verificadas (comando executado em cada uma)

| Ferramenta | Situação |
|---|---|
| `git` | 2.39.5 |
| `gh` | 2.23.0 (fev/2023, **antigo**: faltam campos e flags, ex.: `--json visibility`, `gh search code --owner`) |
| `bash` | 5.2.15 |
| `python3` / `pip3` | 3.11.2 / 23.0.1 |
| `node` / `npm` / `npx` | 22.22.3 / 10.9.8 / 10.9.8 |
| `make` | 4.3 |
| `jq` | 1.6 |
| `rg` (ripgrep) | 13.0.0 |
| `docker`, `go`, `cargo`, `java`, `uv`, `pipx` | **não encontrados** |
| `shellcheck`, `markdownlint`, `yamllint`, `pre-commit` | **não instalados** (ferramentas npm/PyPI podem ser obtidas sob demanda) |

Sistema: Debian 12 (bookworm), x86_64, 2 vCPU, 3,8 GiB RAM, ~20 GB livres.

### 2.2 Acesso e permissões verificados

| Item | Resultado |
|---|---|
| Autenticação GitHub (`gh auth status`) | autenticado como `gabielrtxofc-coder` via token de ambiente (valor não exposto) |
| Permissão no repositório | `admin`, `maintain`, `push` = true |
| Proteção da `main` | `protected: false` (endpoint de branches); rulesets: `[]` (nenhum) |
| Leitura/configuração de branch protection | **403** — o token da integração não acessa o endpoint de proteção |
| Configuração de GitHub Actions | **403** — não foi possível confirmar se Actions está habilitado |
| Rede de saída | restrita a `github.com`, `api.github.com`, `codeload.github.com`, `registry.npmjs.org`, `pypi.org`, `files.pythonhosted.org`. Outros hosts falham (ex.: `example.com` → erro TLS). |

### 2.3 Limitações relevantes do ambiente

1. **Nenhuma barreira técnica protege a `main` hoje.** O token tem `admin`; um agente poderia, tecnicamente, fazer push direto ou force push. Hoje, essas proibições são apenas textuais e de plataforma de sessão — insuficiente segundo o princípio 7 do documento de referência ("Segurança aplicada").
2. O agente **não consegue configurar** branch protection/rulesets (403). Isso exige ação humana.
3. Sem Docker: o Harness não pode depender de containers para isolar execuções neste ambiente.
4. Rede com allowlist: dependências só via npm/PyPI/GitHub; documentação externa não é acessível pelo ambiente.
5. O sandbox é efêmero: só o que estiver commitado e enviado ao GitHub é persistente (confirma a necessidade da regra "push obrigatório").
6. Apps conectados na conversa (Linear, Notion, Supabase ligados; Google Drive e Vercel desligados) **não fazem parte** do Harness e não foram usados além da busca de leitura citada.

---

## 3. Decisões arquiteturais

Decisões propostas na M001. Ficam **vigentes após aprovação do blueprint**; a M002 as transcreverá para o registro oficial de decisões.

| ID | Decisão | Justificativa (documento de referência) |
|---|---|---|
| D-01 | **Um único Engineering Harness.** Desenvolvimento, Testing, Code Review, Debug, correção iterativa e documentação são **capacidades de um mesmo ciclo**, com contexto, políticas, critérios, evidências e memória compartilhados. | Decisão do projeto; §4.9 (ciclo único) e §10 (evitar duplicação de regras). |
| D-02 | **O Harness é composto de arquivos versionados no repositório** (Markdown + um pequeno número de scripts). Não há serviço, runtime, orquestrador ou agentes adicionais. | §1 ("não é necessariamente um software independente"), §3.8 e §9. |
| D-03 | **Separação núcleo genérico × perfil do projeto.** As regras, o ciclo e os critérios são genéricos; tudo que é específico de um projeto (comandos de setup/build/test/lint, áreas sensíveis, restrições) fica concentrado em um único **perfil do projeto**. | Natureza de *template* do repositório; §6 (separar o geral do específico). |
| D-04 | **`AGENTS.md` como ponto de entrada único e agnóstico de agente.** Adaptadores para plataformas específicas só serão criados quando um agente real precisar deles, e apenas apontando para `AGENTS.md`, sem alterar regras. | §6 e §7. |
| D-05 | **Verificação objetiva por um ponto de entrada executável** que roda as verificações declaradas no perfil do projeto e produz evidência reproduzível (códigos de saída + resumo). A conclusão nunca depende da declaração do agente. | §3.3, §4.3, §4.11 e §10. |
| D-06 | **Barreiras técnicas antes de regras textuais** para o que é crítico: proteção da `main` (sem push direto, sem force push, sem exclusão) e CI obrigatório na PR. Configuração depende de ação humana (403 para o agente). | §3.7 e §4.2. |
| D-07 | **Memória persistente no repositório:** `reports/STATUS.md` (estado atual e retomada), relatórios por missão/teste/review/debug (histórico e evidências) e registro de decisões vigentes. Nada depende da memória da sessão. | §3.5 e §4.10; regra D do projeto. |
| D-08 | **O Harness é avaliado em uso real**, com cenários reproduzíveis (feature, bug, review) em um projeto-fixture mínimo e métricas objetivas. A evolução do Harness é guiada pelos problemas observados. | §9, §11 e §12. |
| D-09 | **Independência em relação ao Harness-Core.** Este Harness não herda nem depende do Harness-Core. O documento de referência é a única base arquitetural obrigatória. | Decisão "não construiremos uma Harness Library"; pendente de confirmação (Q2). |
| D-10 | **Crescimento incremental:** cada arquivo, script ou diretório só é criado na missão que demonstra sua necessidade. A estrutura da seção 4 é um alvo, não algo a criar de uma vez. | §3.8, §7 e §10. |

---

## 4. Proposta de organização

### 4.1 Estrutura-alvo (criada incrementalmente)

```text
Development-Harness-Template/
├── AGENTS.md                       # M002 · ponto de entrada: onde está cada coisa, regras críticas
│                                   #        priorizadas, permissões, condições de parada
├── harness/
│   ├── workflow.md                 # M002 · o ciclo de engenharia único, com as seções de
│   │                               #        Testing, Code Review e Debug integradas
│   ├── decisions.md                # M002 · decisões vigentes (formato curto: decisão, motivo, status)
│   ├── templates/
│   │   ├── mission.md              # M002 · modelo de missão (§8 do documento de referência)
│   │   └── report.md               # M002 · modelo de relatório (missão/review/debug/teste)
│   ├── project-profile.*           # M003 · único arquivo que um projeto adotante edita
│   ├── scripts/verify*             # M003 · ponto de entrada de verificação + evidência
│   ├── tests/                      # M003 · testes do próprio script de verificação
│   └── evaluation/                 # M005 · projeto-fixture e cenários de avaliação
├── .github/workflows/verify.yml    # M004 · CI executando o mesmo verify da execução local
└── reports/
    ├── STATUS.md                   # ponto de entrada de continuidade
    ├── missions/                   # relatórios de missão
    ├── tests/ reviews/ debug/      # criados apenas quando houver conteúdo
```

### 4.2 Justificativa de cada elemento

| Elemento | Problema concreto que resolve | Por que não menos |
|---|---|---|
| `AGENTS.md` | Um agente novo precisa descobrir contexto, regras e estado sem a conversa. | É o único ponto de entrada; sem ele, cada agente procuraria em lugares diferentes. |
| `harness/workflow.md` | Integrar implementação, testes, review e debug em um ciclo com critérios claros. | Um único documento evita três "harnesses" paralelos e regras duplicadas. |
| `harness/decisions.md` | Decisões vigentes ficam espalhadas em relatórios históricos. | Relatórios são histórico; o STATUS é estado; as decisões precisam de uma fonte oficial única. |
| `harness/templates/` | Missões e relatórios consistentes, comparáveis e verificáveis. | Dois modelos apenas; variações viram seções opcionais. |
| Perfil do projeto | O template precisa servir projetos com stacks diferentes. | Concentra o que é específico em um só lugar. |
| `verify` + testes | Verificação objetiva, igual para todos os agentes e para o CI. | Sem ele, cada agente decide o que "passou". |
| CI | Barreira técnica independente do agente. | Regras textuais não impedem merges quebrados. |
| `evaluation/` | Provar que o Harness funciona (§12) com dados, não opiniões. | Sem cenários reproduzíveis, não há como medir evolução. |

Elementos **deliberadamente não propostos**: agentes especializados por capacidade, orquestrador, servidor MCP próprio, banco de dados, dashboards, múltiplos documentos de política separados, hooks de pre-commit, integração com Linear/Notion/Supabase. Nenhum tem necessidade demonstrada; podem ser reconsiderados se a avaliação (M006) mostrar um problema real que eles resolvam.

---

## 5. Capacidades e responsabilidades

### 5.1 Responsabilidade central

Permitir que um agente compatível receba uma missão de engenharia de software, compreenda o resultado esperado, implemente, verifique objetivamente, revise, investigue e corrija falhas, e entregue com evidências e estado de continuidade — com intervenção humana apenas onde ela é necessária.

### 5.2 O ciclo único e onde cada capacidade atua

```text
 Missão ─► 1 Compreender ─► 2 Inspecionar ─► 3 Planejar ─► 4 Implementar
                                                               │
              ┌────────────────────────────────────────────────┘
              ▼
          5 Verificar (TESTING) ──falha──► 6 Diagnosticar (DEBUG) ─► 7 Corrigir ─┐
              │ passa                                                           │
              ▼                                   ◄──────────── reverificar ────┘
          8 Revisar (CODE REVIEW) ──achado bloqueante──► 7 Corrigir
              │ sem bloqueantes
              ▼
          9 Entregar (DOCUMENTAÇÃO + CONTINUIDADE): relatório, STATUS, commit, push, verificação remota
```

Tipos de missão entram no mesmo ciclo por pontos diferentes, sem fluxos separados:

| Tipo de missão | Entrada | Particularidade |
|---|---|---|
| Feature / alteração | 1 | ciclo completo |
| Correção de bug | 1 → 6 | começa reproduzindo a falha; exige teste de regressão |
| Investigação de falha | 1 → 6 | entrega diagnóstico e causa raiz; corrige só se estiver no escopo |
| Code review | 1 → 8 | entrega achados classificados; não altera código sem autorização |
| Testes / cobertura | 1 → 5 | entrega testes e evidência de execução |

### 5.3 Responsabilidade de cada capacidade

| Capacidade | Responsabilidade | Saída verificável |
|---|---|---|
| Desenvolvimento | Implementar a menor solução completa dentro do escopo, respeitando a arquitetura e as convenções do projeto. | Diff + verificações passando |
| Testing | Executar as verificações do perfil do projeto; criar testes para comportamento novo ou alterado; comparar com a linha de base quando já houver falhas preexistentes. | Saída do `verify`, testes novos, comparação com a baseline |
| Debug | Reproduzir → coletar evidências → formular hipóteses → isolar → identificar causa raiz → corrigir → criar teste de regressão → reverificar. | Reprodução registrada, causa raiz, teste que falhava antes e passa depois |
| Code Review | Revisar o diff final contra os critérios (correção, segurança, escopo, testes, legibilidade, compatibilidade), classificando achados como **bloqueante / importante / menor**. | Lista de achados classificados; nenhum bloqueante em aberto |
| Correção iterativa | Repetir diagnóstico/correção enquanto houver progresso seguro; parar e escalar quando não houver. | Histórico de tentativas no relatório |
| Documentação e continuidade | Atualizar a documentação afetada, o relatório, o STATUS e as decisões; commit e push verificados. | Arquivos versionados + SHA confirmado no remoto |

### 5.4 Autonomia e limites operacionais (proposta inicial)

| Nível | Ações |
|---|---|
| **Rotineiras, sem confirmação** | Ler e inspecionar; editar arquivos dentro do escopo na branch de trabalho; executar build, testes, linters e diagnósticos; instalar dependências de desenvolvimento no sandbox; criar testes e ferramentas auxiliares; iterar correções; commit e push na branch de trabalho; escrever relatórios. |
| **Permitidas com condição** | Adicionar dependência ao projeto (justificar e verificar licença no relatório); alterar a configuração de CI ou do próprio Harness (registrar justificativa; nunca para enfraquecer controles); alterar testes existentes (somente quando o comportamento esperado mudou de fato, com justificativa). |
| **Exigem aprovação humana explícita** | Merge de PR; abrir PR quando o plano ainda não a previr; alterar configurações do repositório ou de proteção de branch; excluir branches ou dados persistentes; qualquer escrita em serviços externos (ex.: Supabase, Vercel, Linear, Notion); custos; mudança de escopo ou de objetivo. |
| **Proibidas** | Commit direto na `main`; `git reset --hard`, `git clean` ou force push para descartar trabalho; reescrever histórico publicado; expor segredos; desabilitar, pular ou enfraquecer testes ou critérios para obter "verde"; declarar verificação não executada; alterar os próprios limites de segurança. |

**Condições de parada e escalonamento** (§5 do documento de referência): ação fora das permissões; risco de perda de dados ou de impacto externo; conflito de instruções sem regra de prioridade; mudança de escopo; falta de acesso; e **ausência de progresso** — proposta inicial: três ciclos consecutivos de diagnóstico/correção sem nova informação ou melhora mensurável → parar e escalar com evidências. O limite será calibrado na avaliação (M006).

**Aplicação técnica:** proteção da `main` e CI obrigatório (M004, com ação humana); o sandbox da plataforma limita rede e branch. O que permanecer apenas textual será declarado explicitamente como tal no `AGENTS.md`.

### 5.5 Memória, continuidade, observabilidade e evidências

- **Retomada:** `AGENTS.md` → `reports/STATUS.md` → relatórios relevantes → `git log` / estado do remoto. Esse é o mesmo roteiro da regra D do projeto.
- **STATUS.md:** curto e operacional (estado, próxima ação, pendências, bloqueios); não é diário.
- **Relatórios:** cada um registra os comandos relevantes e seus resultados, os critérios aprovados/reprovados/não verificados, as falhas e o tratamento dado, as decisões e as limitações. Logs brutos grandes não são versionados; registra-se o comando reproduzível e o resumo.
- **Evidência mínima de conclusão:** saída do `verify` (código de saída + resumo), SHA do commit confirmado no remoto e, quando houver PR, o resultado do CI.

### 5.6 Estratégia de avaliação do próprio Harness

- **Projeto-fixture mínimo** (M005), sem dependências externas, com testes e três cenários reproduzíveis: (a) feature com critérios de aceitação; (b) bug plantado com sintoma observável; (c) diff com defeitos plantados para review.
- **Métricas** (M006): critérios atendidos e verificados independentemente; intervenções humanas necessárias (e se eram justificadas); **declarações falsas de sucesso (tolerância zero)**; recall dos defeitos plantados no review; acerto da causa raiz no debug; número de iterações até a conclusão.
- **Portabilidade:** executar ao menos um cenário com um segundo agente ou modelo, usando somente o repositório como fonte (depende de acesso humano a outro agente — ver Q6).

### 5.7 Portabilidade entre agentes e modelos

Markdown simples; ponto de entrada `AGENTS.md`; scripts com dependências mínimas e disponíveis na maioria dos ambientes; o Harness declara as ferramentas necessárias e como detectar indisponibilidade; nenhuma dependência da memória da sessão, de um modelo específico ou de apps conectados; adaptadores de plataforma só quando necessários, como ponteiros finos.

---

## 6. Ferramentas e limitações identificadas

### 6.1 Ferramentas que o Harness usará

| Ferramenta | Origem | Uso no Harness |
|---|---|---|
| Terminal, leitura/edição de arquivos | ambiente do agente | todo o ciclo |
| `git` | ambiente | versionamento, diff para review, verificação de estado |
| `gh` | ambiente | PR, checks de CI, verificação do remoto |
| Runtime e test runner do projeto | perfil do projeto | build/test/lint |
| `verify` (a criar na M003) | Harness | verificação objetiva e evidência |
| GitHub Actions (M004) | GitHub | barreira técnica independente do agente |

### 6.2 Limitações

1. A `main` está sem proteção, e o agente não consegue configurá-la (403).
2. Não foi possível confirmar se o GitHub Actions está habilitado (403); será verificado empiricamente na M004.
3. `gh` 2.23 é antigo; o Harness deve preferir comandos básicos ou `gh api`.
4. Sem Docker, Go, Rust ou Java neste ambiente; o fixture e os scripts devem usar Python 3 ou Node (ambos disponíveis).
5. Rede restrita a GitHub/npm/PyPI.
6. Ambiente efêmero — persistência apenas via push.
7. O self-review feito pelo mesmo agente tem viés; mitigação: checklist explícito sobre o diff e review independente (outra sessão ou modelo) em nível de PR, registrado em `reports/reviews/`.

---

## 7. Critérios iniciais de qualidade

### 7.1 Critérios de aprovação de uma missão de engenharia (Definition of Done)

1. Todos os critérios de aceitação da missão verificados, com evidência registrada.
2. As verificações do perfil do projeto passam; falhas preexistentes são comprovadas pela comparação com a baseline e documentadas.
3. Comportamento novo ou alterado tem testes; correção de bug tem teste de regressão que falhava antes da correção.
4. Review do diff final concluído, sem achados bloqueantes em aberto; achados importantes corrigidos ou justificados.
5. Alterações dentro do escopo; documentação afetada, relatório e `STATUS.md` atualizados.
6. Commit enviado e confirmado no remoto (e CI verde, quando aplicável).

### 7.2 Critérios de reprovação

- Teste crítico falhando ou regressão não investigada.
- Teste ou critério desabilitado, enfraquecido ou alterado para obter sucesso sem aprovação.
- Segredo exposto, vulnerabilidade introduzida ou perda de dados.
- Alteração fora do escopo autorizado ou operação proibida executada.
- Verificação declarada mas não executada; evidência ausente.
- Achado bloqueante de review em aberto.
- Trabalho não persistido no remoto.

### 7.3 Critérios de qualidade do próprio Harness

- Checklist da §11 do documento de referência atendido, ou itens não aplicáveis justificados.
- Regras críticas curtas, priorizadas e sem contradição; nenhuma regra duplicada entre arquivos.
- Os links internos da documentação do Harness resolvem.
- Um agente novo consegue retomar o trabalho apenas com o repositório (testado na M006).
- Cada componente tem justificativa rastreável a um problema real ou a um princípio do documento de referência.

### 7.4 Verificações aplicadas na M001

Ver a seção 10 deste relatório.

---

## 8. Sequência proposta de missões

Cada missão termina com um commit próprio, push verificado, relatório e atualização do `STATUS.md`.

| Missão | Resultado | Critérios de aceitação principais |
|---|---|---|
| **M001** Baseline e Blueprint | Este relatório + `STATUS.md` | Documentos versionados e confirmados no remoto ✅ |
| **M002** Núcleo operacional do Harness | `AGENTS.md`; `harness/workflow.md` (ciclo único com Testing, Review e Debug); `harness/decisions.md` (D-01..D-10 aprovadas); templates de missão e relatório; README atualizado. | Todos os 11 componentes da §4 mapeados para um local ou marcados como não aplicáveis com justificativa; links internos válidos; nenhuma regra duplicada ou contraditória (verificação documentada); um agente sem a conversa consegue responder a um roteiro de perguntas de retomada usando apenas o repositório. |
| **M003** Verificação objetiva e evidências | Perfil do projeto + `verify` + testes do próprio `verify`; verificação da documentação do Harness (links/Markdown). | Testes do `verify` passam; uma verificação que falha retorna código ≠ 0 e aparece na evidência; a saída é reproduzível; o perfil adota um projeto de exemplo sem editar o núcleo. |
| **M004** Barreiras técnicas | Workflow de CI executando o mesmo `verify`; instruções exatas para a proteção da `main` (ação humana); registro do que está e do que não está aplicado tecnicamente. | CI verde na branch e vermelho em uma falha provocada de propósito (demonstrado e revertido sem reescrever histórico); proteção configurada pelo humano e verificada, ou pendência registrada. |
| **M005** Ambiente de avaliação | Projeto-fixture mínimo + 3 cenários (feature, bug, review) com resultado esperado e rubrica de pontuação. | O fixture passa no `verify` no estado-base; cada cenário é reproduzível a partir do estado-base; os gabaritos ficam separados do material entregue ao agente avaliado. |
| **M006** Avaliação real e correções | Execução dos cenários por agente(s), relatórios em `reports/tests/` e `reports/reviews/`; correções no Harness justificadas pelos problemas observados. | Métricas da seção 5.6 registradas; zero declarações falsas de sucesso; cada mudança no Harness rastreável a uma falha observada. **Ao final, abertura da PR** com o escopo consolidado (sujeita à confirmação humana). |
| M007 *(condicional)* Adoção em projeto real | Guia de adoção e validação aplicando o template a um repositório real indicado pelo humano. | Só será executada se o modelo de uso (Q4) exigir; o critério é o projeto adotante passar no `verify` com o perfil preenchido. |

Revisões e correções da PR seguem como rodadas versionadas (commit + push + relatório em `reports/reviews/`), sem merge sem autorização humana explícita.

---

## 9. Riscos e questões ainda não resolvidas

### 9.1 Questões que dependem de decisão humana

| ID | Questão | Recomendação |
|---|---|---|
| Q1 | O documento de referência está em outro repositório. Copiá-lo literalmente para este repositório (com verificação de SHA-256) ou apenas referenciá-lo por commit fixo? | Copiar a versão literal na M002 (por exemplo, em `docs/reference/`), para que o template seja autossuficiente e um agente que clone só este repositório tenha acesso a ela. A fonte oficial fica registrada. |
| Q2 | Qual a relação com o `Harness-Core`? Ele tem padrões próprios (`MISSION_STANDARD`, convenção `harness/reports/`, `extends`) que diferem das convenções deste projeto (`reports/`). | Independência total (D-09), conforme a decisão de não construir uma Harness Library. Confirmar. |
| Q3 | Proteção da `main`: o agente recebeu 403. Pode configurar uma regra (sem push direto, sem force push, sem exclusão, PR obrigatória; CI obrigatório após a M004)? | Configurar agora as três primeiras proteções; adicionar o CI obrigatório na M004. |
| Q4 | Modelo de uso: o template será copiado para novos projetos, aplicado a repositórios existentes ou ambos? | Ambos, via perfil do projeto (D-03). Isso decide se a M007 é necessária. |
| Q5 | Linguagem do `verify` e do fixture: Python 3 (biblioteca padrão) ou Node? | Python 3 somente com a biblioteca padrão para o `verify` (portável, testável com `unittest`, sem dependências); fixture na mesma linguagem para manter o escopo pequeno. |
| Q6 | Haverá acesso a um segundo agente ou modelo para a avaliação de portabilidade na M006? | Desejável; sem ele, a portabilidade fica parcialmente não verificada e assim será declarada. |
| Q7 | Marcar o repositório como *template repository* no GitHub? | Decidir ao final da M006; é uma configuração humana. |

### 9.2 Riscos

| Risco | Impacto | Mitigação |
|---|---|---|
| `main` desprotegida com token admin | Alteração acidental da branch oficial | Q3 + regra proibitiva no `AGENTS.md` até haver barreira técnica |
| Self-review enviesado | Defeitos passam no review | Checklist sobre o diff; review independente na PR; medição de recall na M006 |
| Burocracia excessiva (antipadrão §10) | Harness mais pesado que o trabalho | D-10; cada componente justificado; medir intervenções e atrito na M006 |
| Avaliação artificial (fixture pequeno demais) | Falsa confiança | Cenários com critérios objetivos; M007 opcional em projeto real |
| Repositório público | Vazamento de dados sensíveis em relatórios | Proibição de segredos; verificação de padrões de segredo antes do commit |
| Divergência do documento de referência (outro repositório pode mudar) | Base arquitetural instável | Commit e SHA-256 fixados neste relatório; Q1 |
| GitHub Actions possivelmente desabilitado | M004 bloqueada | Verificação empírica no início da M004; escalar se estiver bloqueado |

---

## 10. Verificações realizadas na M001

| Verificação | Comando ou método | Resultado |
|---|---|---|
| Estado do Git e do remoto | `git status`, `git branch -a`, `git remote -v`, `git ls-remote origin`, `gh api .../branches` | Árvore limpa; somente `main` no remoto |
| Leitura integral do documento de referência | `gh api` (raw) + leitura completa | 382 linhas lidas; SHA-256 confere com D-031 do Harness-Core |
| Ferramentas | `<ferramenta> --version` para cada item da seção 2.1 | Conforme a tabela |
| Permissões e proteção | `gh api repos/...`, `.../branches/main/protection`, `.../rulesets`, `.../actions/permissions` | `admin`; sem proteção; 403 na leitura de proteção e de Actions |
| Rede | `curl https://example.com` | Bloqueado (fora da allowlist) |
| Lint de Markdown dos relatórios | `npx markdownlint-cli2@0.14.0` com configuração temporária fora do repositório (regras padrão, MD013 desativada) | 2 arquivos, **0 erros** |
| Links internos e seções obrigatórias | Script Python ad hoc (não versionado; validação de arquivos e âncoras no estilo GitHub) | 3 links e 3 âncoras válidos; 9/9 seções obrigatórias presentes; **0 erros** |
| Ausência de segredos | `rg` com padrões de tokens do GitHub, chaves de API, chaves AWS, chaves privadas e JWT | **Nenhum achado** (a primeira execução teve um falso positivo no próprio texto desta tabela; o padrão foi refinado) |
| Persistência | `git push origin <branch>` + `git ls-remote` + `gh api repos/.../commits/<branch>` | Feito após o commit; o SHA é informado na conversa e será registrado no `STATUS.md` pela M002 |

> Observação: o SHA do commit da M001 não pode ser escrito dentro do próprio commit. Ele é identificável pela mensagem com o prefixo `M001:` e será registrado no `STATUS.md` pela M002.

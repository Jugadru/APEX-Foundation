# APEX — Roadmap Geral do Ecossistema / proposta de coordenação 1.0

Inventário documental de 28/11/2026. Não substitui roadmaps individuais, AGENTS, critérios de homologação, versões históricas, registry ou pins. Não é release. Todos os oito repositórios visíveis ao acesso GitHub do proprietário foram consultados (árvore main, README, roadmap ou changelog, PRs abertas e documentos relevantes). Revisões abaixo são snapshots observados, não novos pins aprovados. A descoberta não garante acesso a repositórios não conectados. Nenhum código ou binário executado nesta auditoria; as conclusões sobre testes são metadados CI e relatórios existentes, não novas homologações.

## 1. Inventário e autoridade

| Repositório | HEAD main observado | Autoridade e situação |
|---|---|---|
| [APEX-Simulation](https://github.com/Jugadru/APEX-Simulation) | `9c7df064788960b56684433f74624feaebb618d2` | Jogo oficial, estado esportivo Core 2, saves/replay, carreira/UI. PR #206 integrada: 047 default (v0.7.3.1), pós-merge FAST 46202405024 citado na PR #207. A identidade project.godot ainda é 0.6.8; #205 aberta propõe 0.7.3, portanto também requer revisão de atualidade antes de merge. #207 candidata 048 (0.7.4). |
| [APEX-Hyper-Engine](https://github.com/Jugadru/APEX-Hyper-Engine) | `e942b33fced3415ab07f56bd0e31b6aee1eda1b5` | Motor experimental independente. Main merge #22, auditoria residual 3.0.6.5; #24 REV4 em rascunho. A identidade legada game/project.godot e README/ROADMAP não demonstram a versão do motor efetivamente validada; MIGRATION ainda registra recuperação Alpha 2 incompleta. Não confundir versão experimental com release jogável ou paridade Core 2. |
| [APEX-Engineering-Lab](https://github.com/Jugadru/APEX-Engineering-Lab) | `6add7d5758481b286d785045054c9b8533280a41` | Pesquisa e experimentação científica, sem autoridade esportiva. #75 encerrou série 0.9.13; #76 0.10.0 integrada, contrato de cenário e plano imutável, zero ticks executados pelo novo laboratório. README ainda usa candidate. |
| [APEX-Foundation](https://github.com/Jugadru/APEX-Foundation) | `5cdca312448b74f190ae2591aec883fac818e616` | 0.8.0 integrada #18: metadados, contratos, referências, evidência, persistência/configuração em escopo limitado. #19 0.8.1 e #20 handoff em rascunho; adoção nativa generalizada e promoção de assets bloqueadas. |
| [APEX Lab Hub](https://github.com/Jugadru/Jugadru-APEX-Lab-Hub) | `b68deda9ddc2bb12f11dc303f49c35c0501d08d1` | Orquestração supervisionada 3.1.9. #35 candidata 3.2.0–3.2.5; não comprova hardware real, não autoriza execução remota, auto-merge ou gasto. |
| [APEX Asset Factory](https://github.com/Jugadru/apex-asset-factory) | `bfcbe2f6231007ec29a4ace89dd0d98fffb43b9a` | Produção e staging de assets, 0.1.5 na main (infraestrutura candidata). #6, #11–17 abertas; cadeia 0.2.x/0.3.x ainda não integrada; #17 UV2 candidata, contratos PASS e CI nativo FAIL antes de importação. |
| [APEX Godot Simulation Architect](https://github.com/Jugadru/apex-godot-simulation-architect) | `e3494473d7fc642a0209980802367f4f72dc4a1e` | Diagnóstico read-only, Development Lab. README do skill 0.2.0; main merge Lab 1.1d: analisador 0.2.1 pinado, 161/161 scripts, quatro workflows históricos PASS; recibo de comando ao vivo pendente. #2 e #23 (contrato 1.6) abertas; não confundir com Engineering Lab independente. |
| [Advanced-3D-Modeling](https://github.com/Jugadru/Advanced-3D-Modeling) | `d6a11485d10010ac632903a17f33fb92c8bfb206` | Pesquisa visual e procedural complementar. Main somente README; #1 v0.1.0 roda experimental, 173.600 triângulos segundo relatório, testes Blender/Python e GLB registrados. Sem LOD/UV de produção, QA Godot ou licença global escolhida. Não é biblioteca de assets pronta para o jogo. |

A autoridade do estado esportivo permanece no motor consumidor. Cada jogo mantém revisão esportiva, histórico, RNG, regras e persistência próprios. Foundation é catálogo e contratos, não motor. Engineering Lab produz hipóteses, modelos e evidências; Architect analisa código e risco; Lab Hub coordena tarefas sob autorização. Asset Factory produz candidatos de arte; Advanced-3D-Modeling pesquisa técnicas e modelos de origem. Não criar um terceiro motor, segundo Hub, catálogo concorrente, outro sistema de saves ou autoridade de CI paralela. Manter a ponte local #141 do jogo em sua função original.

## 2. Pendências verificadas e prioridade operacional

| Prioridade proposta | Destino | Pendência / evidência atual | Critério de saída |
|---|---|---|---|
| P0 — jogo | Core 2 [#207](https://github.com/Jugadru/APEX-Simulation/pull/207) | 048 Side-by-Side Dynamics, HEAD 58ae4f9658150e87feb47d5a3ab850d5d1db3505. FAST 46204274902 e validação 46204275120 estavam queued. PR declara que comprimento interno/externo, switchbacks e passagem externa por curvas consecutivas ainda não certificados. 047 continua default. | FAST exato + testes de 24 carros, espaço físico, trajetória, wet V21, replay, regressões e benchmarks direcionados previstos na PR; não promover 048 sem evidência essencial. |
| P0 — Hyper | Hyper [#24](https://github.com/Jugadru/APEX-Hyper-Engine/pull/24) | REV4 HEAD 47903bc06b3563ed43181c58e1598dd5bfd5796a. Relato REV3G: 15/16, oito corridas completas, 402 pits, crossings 30→12; Espanha 8→8 falhou redução estrita. REV4 10/10 checks isolados relatados, CI nativo 46200554624 e demais queued. Crossings são proxy, não colisões provadas. | Preservar rede independente de boxes, serviço, unsafe release e merge físico; reproduzir e corrigir Espanha, respeitar espaço e evitar paradas indevidas; todos os gates originais no SHA exato, sem afrouxar métricas. |
| P0 — assets | Factory [#17](https://github.com/Jugadru/apex-asset-factory/pull/17) | HEAD 67ec6595fcb4ca8b6522cd683d2d8a9ccda0f2bf. [Contracts PASS 46198674907](https://github.com/Jugadru/apex-asset-factory/actions/runs/46198674907); [native FAIL 46198674896](https://github.com/Jugadru/apex-asset-factory/actions/runs/46198674896), GT/endurance/2012 falharam na etapa Verify exact official runtime archives. Isso não prova falha geométrica nem sucesso do atlas. Regressões de LOD, tangentes, precisão UV2, overlap, eficiência e equivalência são critérios a investigar. | Restabelecer executáveis confiáveis Blender 5.3/Godot 4.7.2, verificar os seis modelos originais, repetir auditoria geométrica/visual/nativa preservando critérios e funcionalidades. Não liberar 0.3.0.3.1 ou promover assets sem homologação. |
| P0 — adoção | Foundation [#19](https://github.com/Jugadru/APEX-Foundation/pull/19), [#20](https://github.com/Jugadru/APEX-Foundation/pull/20) | 0.8.1 interoperabilidade e staging de seis carros. #19 exclui UV2 #17; #20 registra ZIP separado, 58.000 triângulos e 520 LODs segundo o relatório, sem promoção, CI não homologado. | Verificar linhagem, licença, SHA do pacote e GLBs, consumo real e QA visual do consumidor; resolver inconsistências sem substituir arquivos ou alterar pins automaticamente. |
| P1 — pesquisa | Engineering Lab #76 | 0.10.0 integrada, plano de cenário, execução NOT_RUN. | 0.10.1 Scenario Builder e sequência 0.10.2–0.10.10 como roadmap próprio; não tratar plano como simulação executada. |
| P1 — performance | Hub [#35](https://github.com/Jugadru/Jugadru-APEX-Lab-Hub/pull/35) | HEAD 2c416b79d09fde3bb3a79dfcb8f090cf20b64773; CI 46204754219 queued; hardware físico e GGUF não executados conforme PR. | Evidência CPU/GPU atribuível, Blender/Godot e modelos reais somente com autorização e ambiente disponível; recibos verificáveis e falhas explícitas. |
| P1 — diagnóstico | Architect [#23](https://github.com/Jugadru/apex-godot-simulation-architect/pull/23), #2 | Scientific Evidence Contract 1.6 e Legacy Reliability em rascunho. | Revisar contratos e cobertura, validar em contexto exato; manter análise heurística distinta de teste esportivo. |
| P2 — modelagem | Advanced-3D [#1](https://github.com/Jugadru/Advanced-3D-Modeling/pull/1) | Modelo visual de alta densidade, sem validação de produção. | Preservar origem e qualidade; estudar geometria, retopologia/LOD e UV; encaminhar candidato original à Factory, não ao runtime. |
| P1 — documentação | Core 2 #168/#192/#205, roadmaps Hyper e Foundation | Roadmap #192 contém 45 versões antigas, 120 IDEA, 198 REF; main posterior mudou a numeração 0.7.3–0.7.7 e concluiu pesquisa C++ sem ativação. | Reconciliar por identidade funcional, nunca mesclar tabelas antigas cegamente. Não fechar/mesclar PRs históricas sem revisão. Atualizar identidade exibida somente após confirmar estado esportivo. |

P0 aqui significa prioridade de trabalho no respectivo domínio, não bloqueio global de todos os repositórios. Trabalhos independentes podem avançar em paralelo se não dependem da evidência pendente. Não iniciar todas as tarefas ao mesmo tempo em hardware limitado.

## 3. Roadmap de coordenação por marcos (proposta; números locais não mudam)

| Marco | Core 2 | Hyper | Engineering Lab / Architect | Foundation / Hub | Factory / Advanced-3D |
|---|---|---|---|---|---|
| A — Fechar regressões abertas | 0.7.4 #207; 047 default até aprovação | 3.0.6.5 REV4 #24 | Revisar causas, experimentos pequenos e evidência rastreável | 0.8.1 staging bloqueado até evidências; Hub 3.2.x sem claims físicos | Sinal Verde #17; preservar seis modelos, UV2/LOD/tangentes |
| B — Racecraft e dinâmica consolidada | 0.7.4.1 defesa, 0.7.5 erros/recuperação, 0.7.6 térmica, 0.7.7 qualidade | Estabilizar a linha experimental e atualizar a situação de migração/identidade; sequência local não renumerada | 0.10.1–0.10.4 cenários, determinismo, agentes, eventos; reutilizar séries 0.7/0.8 | Contratos read-only, recibos e perfis de desempenho | Após aprovação do atlas, etapas locais de materiais e clima; sem alterar física por visual |
| C — Mecânica, controle e estratégia | 0.8.0 danos, 0.8.1 direção de prova, 0.8.2 regulamentos 2012 | Linha experimental de incidentes/controle/estratégia conforme roadmap próprio e gates | 0.9.13 pesquisa estratégica já encerrada; 0.10.5–0.10.10 competição, Monte Carlo, histórico, sensibilidade e gate | Revalidação de dados históricos, contrato de eventos e evidência; sem novo bus esportivo | Animações e danos visuais condicionados ao estado aprovado do consumidor |
| D — Engenharia e fábrica | 0.8.3 evolução da fábrica; 0.8.4 componentes; 0.8.5 produção; 0.8.6 protótipos; 0.8.7 testes; 0.8.8 correlação; 0.8.9 qualidade; 0.9.0 staff técnico | Blocos próprios de Living Factory, engenharia, staff, mercado e finanças; manter independência | Experimentos de sensibilidade, engenharia e qualidade; 0.11 performance, 0.12 regressão quando etapas próprias concluídas | Identidades de componentes, proveniência, licenças, contratos e configuração/persistência opt-in | Circuitos, ambiente/fábrica e componentes; metadados por peça e revisão, sem bônus esportivo inventado |
| E — Carreira e universo | Futuro: estratégia avançada, Soul Driver/Staff, mercado, academia, fornecedores, finanças, patrocínio, rivais, Career Desk, Simulation Mode, Hall da Fama | Blocos locais 4.x/5.x como escopo original; não usar número como paridade | Cenários multitemporada e análise de custo/risco; laboratório 1.0 somente com contratos comprovados | 0.9.0 modding data-only; 0.9.1 contratos; 1.0.0 integração estável apenas se aprovada | Personagens, staff, som e apresentação; QA visual, direitos e integração separados |
| F — Integração e distribuição | Validação específica de versão, builds reais, rollback e revisão do responsável | Distribuição independente apenas com baseline e QA comprovados | Evidência científica/diagnóstica com proveniência, não substitui FAST | Hub/registry estáveis e segurança; sem promessa de autonomia ilimitada | 0.8–1.0 integração/produção conforme roadmap local, sem publicação automática |

Não atribuir novos números às reservas Core 2 0.7.8/0.7.9. Elas continuam sem escopo aprovado. Fases E/F não são novos números de versão. Cronograma baseado em dependências, não em datas ou porcentagens inventadas. O ciclo Native Core 0.7.2.1–0.7.2.4 foi pesquisado e integrado como experimento; [roadmap Core 2](https://github.com/Jugadru/APEX-Simulation/blob/9c7df064788960b56684433f74624feaebb618d2/docs/APEX_ROADMAP_UNIFICADO_3_0.md) registra ganho macro abaixo da meta de 10%, alguns P99 acima do limite e C++ não ativado. GDScript permanece backend oficial. Só retomar native core com gargalo novo comprovado, não como condição para 0.7.4 ou 0.8.x.

## 4. Matriz de dependências e entregas entre repositórios

| Produtor → consumidor | Entrega | Contrato / condição |
|---|---|---|
| Foundation → todos | IDs permanentes, schemas, unidades SI, direitos, dataset/revisão, capability registry | Snapshot exato e compatibilidade explícita; não repinar ou ativar consumidor automaticamente. |
| Engineering Lab → Core 2 e Hyper | Modelo matemático, baseline, hipóteses, parâmetros, resultados/limites | Plano congelado antes do ensaio; adaptar e testar em cada motor; resultado sintético não certifica GP. |
| Architect → Engineering Lab / jogos | Diagnóstico estático e análise de dependência, gargalo candidato | Distinguir certeza de heurística; sem editar jogo, rodar código não revisado ou declarar correção só por diagnóstico. |
| Hub → produtores e consumidores | Tarefa limitada, autorização, ambiente, recibo, SHA, resultado | Orquestração supervisionada; sem duplicar CI esportivo ou inferir permissão da existência de ferramenta. |
| Advanced-3D → Asset Factory | Gerador original, .blend, GLB experimental, referências e direitos | Revisar origem, simplificação/LOD mensurável sem perda proibida de detalhes, UV, tangentes, escala/pivô; não copiar automaticamente. |
| Asset Factory → Foundation → Core 2 / Hyper | Manifesto com IDs, hashes GLB, materiais/PBR, LOD, licença e evidências | Staging → validação nativa → revisão visual → adoção por consumidor; cada destino aceita explicitamente, sem promoção automática. |
| Core 2 ↔ Hyper | Contratos ou conceitos revisados e casos de teste comparáveis | Sem sincronização automática de código, estados, saves ou revisões; mesma seed não garante mesmo resultado entre motores diferentes. |
| Jogos → Engineering Lab / Hub | Telemetria e evidência mínima revisada, casos reproduzíveis | Sem dados privados do jogador; SHA exato e revisão, unidade, condições, fonte e limites de observação. |

Cada entrega precisa identificar produtor, consumidor, SHA(s), versão do schema, finalidade, licença/direitos quando aplicável, artefato/digest, testes executados, resultado e rollback. Aproveitar contracts/evidence/registry existentes, não criar um formato operacional concorrente nesta alteração documental.

## 5. As 198 referências e 120 propostas no ecossistema

A Foundation permanece fonte canônica: [biblioteca](../references/BIBLIOTECA_198.md), [catálogo](../references/CATALOGO_120.md), JSON [REF](../references/references.json) / [IDEA](../references/possibilities.json). Snapshot main consultado: 198/120 entradas, blobs 2556dc59594cfede4201c3ccfc56e6892f25d54f e 72f40cd5b876bd68c5ab0d0a7df4852d866ae2d9. O [índice integral da PR Core 2 #192](https://github.com/Jugadru/APEX-Simulation/blob/51284f36350536ada4c000133b444fa106813ba5/docs/APEX_ROADMAP_FOUNDATION_198_120.md) possui 120 linhas IDEA e 198 linhas REF; preservar nomes, vínculos originais e estados. A PR está aberta e desatualizada quanto à numeração competitiva; não presumir integração na main.

| Departamento e IDs | Pesquisa / autoridade | Consumidores propostos |
|---|---|---|
| physics — IDEA-001–020 (20) | Engineering Lab; Factory apenas geometria/dados de peça | Core 2 0.6.9–0.7.2, 0.7.5/0.7.6, 0.8.0; Hyper física local |
| racecraft — IDEA-021–040 (20) | Engineering Lab Racecraft + Architect | Core 2 0.7.3–0.7.7; Hyper Racecraft |
| strategy — IDEA-041–055 (15) | Engineering Lab Strategy, VSE e simulação | Pit Wall existente, Core 2 0.8.1 e evolução futura; Hyper estratégia |
| soul — IDEA-056–070 (15) | Pesquisa de agentes e relações, Foundation conhecimento | Soul Driver/Staff, rádio, engenharia e carreira |
| factory — IDEA-071–090 (20) | Engineering Lab + Foundation contratos + Factory representações | Core 2 0.8.0, 0.8.3–0.9.0 e logística futura; Hyper fábrica |
| universe — IDEA-091–105 (15) | Foundation Data/Content e pesquisa de gestão | Carreira, mercado, academia, regulamentos, finanças e universo |
| quality — IDEA-106–120 (15) | Architect, Hub, Foundation, Asset Factory | Editores, integridade, replay, headless, benchmark, apresentação e temporada rápida |

### Correção de referências cruzadas de versão na matriz #192 (proposta, sem editar fonte)

| Funcionalidade | Destino antigo #192 | Destino atual na main Core 2 |
|---|---|---|
| Overtaking Preparation | 0.7.3 | 0.7.3 |
| Braking Intelligence (IDEA-022) | 0.7.4 | 0.7.3.1 |
| Side-by-Side (IDEA-025/026/030/033/040) | 0.7.5 | 0.7.4 |
| Defesa (IDEA-028/029) | 0.7.6 | 0.7.4.1 |
| Erros/recuperação (IDEA-014/034/036–038) | 0.7.7 | 0.7.5 |
| Térmica (IDEA-016–018) | 0.7.8 | 0.7.6 |
| Racecraft Quality (IDEA-114/115) | 0.7.9 | 0.7.7 |

Outros destinos da matriz preservados para revisão. Versão integrada implica auditar cobertura antes de novo desenvolvimento; não equivale a IDEA implementada. 198 entradas não são 198 jogos distintos. Referências e licenças continuam em revalidação, não há autorização de importar código, modelos ou dados modernos como 2012.

## 6. Fontes e política de atualização

- [Core 2 — roadmap atual](https://github.com/Jugadru/APEX-Simulation/blob/9c7df064788960b56684433f74624feaebb618d2/docs/APEX_ROADMAP_UNIFICADO_3_0.md), [promoção 047 #206](https://github.com/Jugadru/APEX-Simulation/pull/206), [roadmap detalhado #168](https://github.com/Jugadru/APEX-Simulation/pull/168), [matriz #192](https://github.com/Jugadru/APEX-Simulation/pull/192).
- [Hyper — roadmap](https://github.com/Jugadru/APEX-Hyper-Engine/blob/e942b33fced3415ab07f56bd0e31b6aee1eda1b5/docs/ROADMAP.md), [migração](https://github.com/Jugadru/APEX-Hyper-Engine/blob/e942b33fced3415ab07f56bd0e31b6aee1eda1b5/docs/MIGRATION.md), [forense](https://github.com/Jugadru/APEX-Hyper-Engine/blob/e942b33fced3415ab07f56bd0e31b6aee1eda1b5/docs/HYPER3065_FORENSICS.md).
- [Engineering Lab roadmap](https://github.com/Jugadru/APEX-Engineering-Lab/blob/6add7d5758481b286d785045054c9b8533280a41/ROADMAP.md), [#76](https://github.com/Jugadru/APEX-Engineering-Lab/pull/76).
- [Hub roadmap](https://github.com/Jugadru/Jugadru-APEX-Lab-Hub/blob/b68deda9ddc2bb12f11dc303f49c35c0501d08d1/ROADMAP.md), [#35](https://github.com/Jugadru/Jugadru-APEX-Lab-Hub/pull/35).
- [Factory roadmap](https://github.com/Jugadru/apex-asset-factory/blob/bfcbe2f6231007ec29a4ace89dd0d98fffb43b9a/ROADMAP.md), [changelog](https://github.com/Jugadru/apex-asset-factory/blob/bfcbe2f6231007ec29a4ace89dd0d98fffb43b9a/CHANGELOG.md), [#17](https://github.com/Jugadru/apex-asset-factory/pull/17).
- [Architect README](https://github.com/Jugadru/apex-godot-simulation-architect/blob/e3494473d7fc642a0209980802367f4f72dc4a1e/README.md), [#23](https://github.com/Jugadru/apex-godot-simulation-architect/pull/23), [Advanced-3D #1](https://github.com/Jugadru/Advanced-3D-Modeling/pull/1).
- Foundation [roadmap v1](ROADMAP_V1.md), [debt.json](debt.json), [registry](../foundation/registry.json), [#18](https://github.com/Jugadru/APEX-Foundation/pull/18). Debt ainda contém estados NOT_RUN/BLOCKED históricos; #18 demonstra escopo limitado, não resolução universal. Revisar separadamente com prova, não mudar flags nesta PR.

Atualizar este índice quando houver mudança importante de dependência, promoção, bloqueio ou fase concluída. Cada atualização comum do jogo usa FAST + APEX Test Lab + regressões direcionadas no SHA exato; FULL e runner pessoal somente com autorização. Cada laboratório segue seus próprios gates, inclusive fechamento de série do Engineering Lab. A integração entre repositórios precisa de evidência no produtor e no consumidor. Separar merge, promoção e release. Não remover funcionalidades, diminuir critérios, renumerar sem autorização ou declarar PASS a partir de estados queued/skipped/NOT_RUN. Esta é uma proposta documental; não inicia testes, corrige software, publica releases ou altera registries.

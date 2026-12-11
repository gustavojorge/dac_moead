# Roadmap CEC: seleção de operadores por DRL com mitigação de cold-start

Documento técnico da nova fase do projeto: acoplar um controlador de **Deep Reinforcement Learning** ao MOEA/D para **Adaptive Operator Selection (AOS)**, com o controle **Dual-Agent** proposto no artigo do CEC para mitigar o cold-start. A proposta original está no [documento do CEC](CEC%20-%20Dual-Agent%20Reinforcement%20Learning%20for%20Cold-S%2040dfd11a808380168fb2ca6891a3f2fa.md).

> **Convenção.** Este roadmap resume **o que foi decidido** e **o que falta fazer**. O porquê de cada escolha, os testes pilotos e as referências estão em [decisoes.md](decisoes.md), citado aqui como D1, D2, ... O que vem do documento do CEC está marcado como **[CEC]**.

---

## 1. Objetivo da fase

**Pergunta de pesquisa [CEC]:** *a mitigação do cold-start por um controlador Dual-Agent melhora a convergência e a qualidade da Fronteira de Pareto na configuração dinâmica do MOEA/D, em comparação ao warm-up aleatório?*

**Hipótese:** um agente tabular ativo desde a geração 0 toma decisões informadas desde o primeiro passo, evita o custo de oportunidade do início aleatório e alimenta o *replay buffer* com transições úteis antes de passar o comando, de forma definitiva, para uma Double DQN.

**Escopo deste artigo:** só **AOS**. A cada decisão, o agente escolhe um par (crossover, mutação). Ficam para trabalhos futuros a adaptação de vetores de peso (AAVS) e a seleção da função de agregação (AAFS), citadas no CEC.

**Contribuições:**

1. Um agente tabular usado **especificamente como mitigação do cold-start** no MOEA/D, com passagem definitiva para a DQN e comparado ao início aleatório da literatura. A combinação tabular + DQN vem do Yousif et al. (2026), que é mono-objetivo, seleciona metaheurísticas e alterna os dois agentes a execução inteira (D14).
2. Um estudo de ablação que isola a contribuição do início da busca: mostra se o cold start existe (DQN sem mitigação) e compara duas formas de mitigá-lo, o aquecimento aleatório e o Dual-Agent. Depois de 30% do orçamento, todas as configurações com agente usam só a DQN (D14, D24).

### 1.1 Precedentes

| Artigo | Framework | Objetivos | RL | Início antes da DQN | Lacuna |
|---|---|---|---|---|---|
| Yousif et al. (2026) | Híbrido Walrus-Gazelle | Mono | Q tabular + DQN | Os dois agentes combinados por um peso que depende do estado, a execução inteira | Não é MOEA/D; não é desenhado para o cold-start |
| Tian et al. (2024) | MOEA (seleção ambiental) | Multi | DQN | Ações aleatórias nos primeiros 30% | Início aleatório |
| Tsai e Chiang (2026) | MOEA (seleção ambiental e de pais) | Multi | DQN | Rodízio entre as ações nos primeiros 25% | Aquecimento longo, sem aprendizado |
| Ming et al. (2024) | CMOEAs | Multi | DQN | Ações aleatórias até o buffer atingir o tamanho mínimo | Início aleatório |
| Zhou et al. (2024) | Inclui R-MOEA/D | Multi | Q-learning contínuo | Política pré-treinada *offline* | Sem aprendizado online |
| Sharma et al. (2019) | Evolução Diferencial | Mono | Double DQN | Treino *offline*, uso online | Sem MOEA/D |
| Chu e Tian (2025) | MOEA com recomendação | Multi | SARSA + Q-learning | Transição de política por fases | Os dois agentes são tabulares |

---

## 2. Formulação como MDP

| Componente | Decisão | Onde |
|---|---|---|
| Granularidade | Um par por decisão, o mesmo para os 100 subproblemas | D1 |
| Intervalo de decisão | A cada **2.000 avaliações** (~10 gerações, ~500 decisões por execução), medido em avaliações | D3 |
| Ações | **9 pares**: `onepoint`, `blockswap` e `windstrip` × `random`, `worst` e `movement`. O `windstrip` é provisório, até a validação em duas instâncias; o BlockCopy e o `uniform` ficam implementados, mas fora dos experimentos | D18, D25 |
| Probabilidades de aplicação | Fixas em 0,5 (crossover) e 0,5 (mutação): o agente decide **qual** operador, e não **se** aplica | — |
| Recompensa | $\Delta HV$ normalizado do arquivo na janela da decisão, × 100 para o treino | D2, D7 |
| Normalização | Limites exatos da instância: custo entre o layout mais barato e o mais caro; potência entre 0 e o máximo sem esteira; ponto de referência (1, 1) | D5 |
| Estado | 5 features em [0, 1]: $FE/FE_{max}$; estagnação $\min(v/20, 1)$, com $\varepsilon = 5 \times 10^{-5}$ relativo; $\log_{10}\Delta HV$ (faixa $[10^{-8}, 10^{-1}]$); Spacing ($c/(1+c)$, D21); taxa de entrada no arquivo (D22) | D4, D21, D22 |
| Filho idêntico a um pai | Não é avaliado nem contado, nos três crossovers (já aplicado) | D17 |
| Transições | Todas entram no buffer e na tabela, desde a primeira decisão | D16 |

Uma execução é um episódio. O aprendizado é **online**, dentro da execução, e o agente começa do zero em cada execução (sem pré-treino).

---

## 3. Cold-start e a solução Dual-Agent

### 3.1 O problema

Uma DQN começa com pesos aleatórios e o buffer vazio [CEC]. A literatura contorna isso com um **início aleatório** (Tian 2024, Ming 2024) ou com **pré-treino offline** (Sharma 2019, Zhou 2024). O início aleatório gasta orçamento com escolhas cegas justamente na fase em que a frente se move mais rápido; o pré-treino exige muitas execuções prévias e não se adapta online.

### 3.2 Arquitetura

```
                   estado s_t (5 features, D4)
                          │
           ┌──────────────┴──────────────┐
           ▼                             ▼
    Agente tabular                  Double DQN
    9 estados × 9 pares             MLP 2 × 64, ReLU
    (D10–D13)                       (D7, D15)
           │ a_tab                       │ a_deep
           └──────────┬──────────────────┘
                      ▼
         usa a_deep com probabilidade β(t)   (D14)
                      │
                      ▼
              MOEA/D aplica o par
                      │
                      ▼
     (s_t, a_t, r_t, s_{t+1}) ──► buffer compartilhado ──► treino da DQN
                      └─────────► atualização da tabela
```

| Parte | Decisão | Onde |
|---|---|---|
| Estados do tabular | Melhora ($\log_{10}\Delta HV$ em terços) × estagnação ($v = 0$; 1 a 9; ≥ 10) = 9 estados; 9 × 6 = 54 células | D10, D18, D22 |
| Taxa de aprendizado do tabular | $\alpha = \max(1/n, 0{,}1)$, com $n$ = visitas à célula | D11 |
| Desconto | $\gamma = 0{,}9$ nos dois agentes | D7, D12 |
| Tabela inicial | Par nunca usado naquele estado tem prioridade; desempate começando pelo par padrão (`onepoint` + `random`) | D13 |
| Exploração | $\varepsilon(t) = 0{,}1\,(1 - t/T)$ no tabular e na DQN | D9, D15 |
| DQN | Double DQN: Adam, lr = 0,001, batch de 32, buffer de 10.000, treino a partir de 32 transições, 1 atualização por decisão, rede alvo copiada a cada 10 decisões, perda MSE | D7 |
| Transição | $\beta$ = 0 até ~32ª decisão (início do treino da DQN), cresce linearmente até 1 aos 30% do orçamento (~150ª decisão). **Passagem definitiva**: depois dos 30%, só a DQN decide | D14 |
| Troca de conhecimento | Só o buffer compartilhado; a destilação DQN → tabela do Yousif fica fora (só teria efeito nos primeiros 30%) | D14 |

### 3.3 Diferença entre as configurações com agente

| | Configuração 4: DQN sem mitigação | Configuração 5: aquecimento aleatório | Configuração 6: Dual-Agent |
|---|---|---|---|
| Início da busca | A DQN decide desde a primeira decisão, ainda sem treino | Sorteio uniforme entre os 9 pares nos primeiros 5% (D8, D24, D25) | Agente tabular, passando o comando aos poucos para a DQN até 30% (D14) |
| Conteúdo inicial do buffer | Transições da DQN sem treino | Transições aleatórias | Transições do agente tabular |
| Depois do início | Double DQN, com a mesma rede, os mesmos hiperparâmetros, a mesma exploração e a recompensa por posto (D24) nas três | | |

As três só diferem no início da busca, então qualquer diferença entre elas vem dali.

---

## 4. Protocolo experimental

### 4.1 Configurações

| # | Configuração | Pergunta que responde |
|---|---|---|
| 1 | **Sem agente**: `onepoint` + `random` fixos (o par padrão) | Usar um agente ajuda em algo? |
| 2 | **Sem agente**: `blockswap` + `worst` fixos | O agente supera um bom par fixo? |
| 3 | **Sem agente**: `windstrip` + `worst` fixos (o melhor par fixo dos pilotos) | O agente supera o melhor par fixo? |
| 4 | **DQN sem mitigação**: a DQN decide desde a primeira decisão | O cold start existe? |
| 5 | **Aquecimento aleatório**: sorteio nos primeiros 5% e depois a DQN | A mitigação usual da literatura (Tian 2024, com duração revista na D24) |
| 6 | **Dual-Agent** | A proposta |

Comparação central (grupo 1 da D23): **6 vs 5**. Cold start (grupo 2): 5 vs 4 e 6 vs 4. Agente contra os pares fixos (grupo 3): 6 vs 1, 6 vs 2 e 6 vs 3. Definidas na D19 e revistas nas D24 e D26.

### 4.2 Desenho

| Item | Valor | Onde |
|---|---|---|
| Instâncias de teste | **299**: B a J e 0 a 290, exceto a 240 | D19 |
| Instâncias de desenvolvimento | A, 240 e 344, usadas nas calibrações e fora do experimento | D19, D24 |
| Execuções | 20 por (instância, configuração), com sementes pareadas | D19 |
| Vento | Um cenário por (instância, execução), o mesmo do artigo do CEC 2026, lido de `scripts/wind_scenarios.txt` | D20 |
| Orçamento | 1.000.000 de avaliações | — |
| Custo estimado | ~15.700 CPU-horas sem a sobrecarga do agente; depende do supercomputador | D19 |

### 4.3 Testes de sensibilidade

Num subconjunto pequeno das instâncias de teste:

| Teste | Variação | Onde |
|---|---|---|
| Intervalo de decisão | 8.000 avaliações (valor do RL-DAS) | D3 |
| Aquecimento aleatório da configuração 5 | 30% do orçamento (o valor de Tian 2024) | D8, D24 |
| Exploração | ε do Tian 2024 (alta) nas configurações com agente | D15 |
| Transição | Alternância até o fim, com β dependente do estado (mais perto do Yousif) | D14 |
| Recompensa (opcional) | V1: ΔHV + Spacing; V2: nº de soluções que entram no arquivo; V3: ΔHV amplificado no fim | D2 |
| Baseline extra (opcional) | Melhor par fixo do piloto (`blockswap` + `worst`) | D1 |

### 4.4 Métricas

| Métrica | Definição | Uso |
|---|---|---|
| **Área sob a curva de HV até 30%** | Média do HV do arquivo (limites da instância, D5; referência (1, 1)) a cada decisão até 300 mil avaliações | Métrica principal: efeito do cold-start (D6) |
| **HV com 300 mil e 1 milhão** | Mesma régua, no ponto | Secundárias: início da busca e qualidade final (D6) |
| **HV usual por execução** | Extremos das frentes das configurações na mesma execução, referência 1,1 | Apêndice: mostra que a conclusão não depende da régua |
| **IGD e IGD+** | Distância média de cada ponto da frente de referência ao ponto mais próximo da frente obtida. A referência é por execução: as não dominadas das frentes das 6 configurações na mesma execução (mesmo vento). Limites da D5 | Complementar ao HV, nas paradas da D23 (D27) |
| **Spacing** | Schott | Uniformidade |
| **Curva de HV** | HV em função das avaliações | Efeito do cold-start (início da curva) e qualidade *anytime* |
| **Uso dos operadores** | Frequência de cada par ao longo das avaliações | Interpretação da política |

O efeito do cold-start está nos primeiros 30% do orçamento. A **curva de HV**, a área sob ela e o HV com 300 mil e 1 milhão usam o `decisions.csv`, que tem o HV (limites da D5) a cada 2.000 avaliações. Para o IGD e o HV usual do apêndice, que precisam das frentes, o arquivo Pareto é gravado em 25.000, a cada 50.000 avaliações até 300.000 e a cada 100.000 depois (14 arquivos por execução; cerca de 5 a 6 GB com as 6 configurações da D26).

**Estatística ([D23](decisoes.md#d23-resultados-e-análise-estatística), [D26](decisoes.md#d26-configurações-sem-agente-três-pares-fixos)):** um Wilcoxon pareado sobre as 299 instâncias (média das 20 execuções por instância e configuração) por comparação: a tese sem correção; o cold start (2 comparações) e o agente contra os pares fixos (3 comparações), cada grupo com Holm. Os testes por instância entram só como contagem +/=/−, e a tabela de paradas (25 mil a 1 milhão) mostra quando as diferenças aparecem.

---

## 5. Roadmap técnico

| Fase | Entrega | Critério de pronto | Situação |
|---|---|---|---|
| **0. Correções** | Regra do filho idêntico (problema 10) | Mesmo custo por decisão em todos os pares | ✅ D17 |
| | Cenários de vento dos lotes (problema 1) | Lotes usam `wind_scenarios.txt` | ✅ D20 |
| | Semente como argumento, alimentando todos os geradores e registrada no `log.txt` (problema 3) | Duas execuções com a mesma semente geram o mesmo arquivo Pareto | ✅ |
| | Guarda na mutação `random` para zona sem fundação livre (problema 4) | Nenhuma zona cheia ou vazia nas 516 instâncias: o caso não ocorre, e o código fica como está | ✅ Verificado |
| **1. Interface dos operadores** | Orçamento conferido antes de cada subproblema (problema 6); `evaluate_and_register` ([evaluation.cpp](../../src/moead/src/global_modules/evaluation/evaluation.cpp)) no lugar dos 7 blocos de contagem duplicados; tabela dos 3 crossovers e 3 mutações com assinatura comum ([operators.cpp](../../src/moead/src/global_modules/genetic_operators/operators.cpp), a `worst` recebe o λ e as outras o ignoram); `moead.cpp` pede o par a um controlador a cada 2.000 avaliações ([controller.cpp](../../src/moead/src/metaheuristics/moead/modules/controller.cpp): `fixed` e `random`, `argv[8]`) | Com o controlador `fixed` e a mesma semente, o código novo gera arquivos idênticos aos do anterior: snapshots de 100 e 200 mil avaliações, layout e `infoRun.txt`, em 6 combinações de instância (A, 240), par e semente | ✅ |
| **2. Estado e recompensa** | Módulo [search_state.cpp](../../src/moead/src/metaheuristics/moead/modules/search_state.cpp): limites da D5, HV 2D do arquivo, recompensa (D2) e as 5 features da D22, calculados a cada decisão; contadores da janela em `evaluation.cpp` para a taxa de entrada; log `decisions.csv` com estado, recompensa e par de cada decisão | [check_search_state.py](../../src/analysis/check_search_state.py) recalcula tudo em Python a partir do arquivo gravado em cada decisão: as 785 decisões de 8 execuções (A e 240, 2 pares, controladores `fixed` e `random`) conferem, com diferença máxima de 5 × 10⁻¹³. Com o controlador `fixed` e a mesma semente, os snapshots, o layout e o `infoRun.txt` continuam idênticos aos da fase 1 | ✅ |
| **3. Snapshots densos** | Arquivo Pareto a cada 50.000 avaliações até 300.000 e a cada 100.000 depois ([evaluation.cpp](../../src/moead/src/global_modules/evaluation/evaluation.cpp)); a curva de HV vem do `decisions.csv` (a cada 2.000 avaliações) | Snapshots de 50 e 150 mil gravados; os de 100 e 200 mil, o layout e o `infoRun.txt` idênticos aos da fase 2 com a mesma semente | ✅ |
| **4. Agentes** | [agent.py](../../src/agent/agent.py) (PyTorch): Double DQN (D7, D15), agente tabular (D9–D13, D22), buffer compartilhado e β(t) (D14); controladores `dqn` (configurações 4 e 5, com `DAC_WARMUP` 0 e 0,05) e `dual` (configuração 6) em [controller.cpp](../../src/moead/src/metaheuristics/moead/modules/controller.cpp), com pipe, tempo limite e coluna `decided_by` no `decisions.csv` | [check_agent.py](../../src/analysis/check_agent.py), em A e 240 com 200 mil avaliações: a mesma semente repete o `decisions.csv`; quem decide em cada fase e a ordem da tabela inicial seguem as D8, D13 e D14 em todas as decisões; tempo de 1,05 a 1,16× o da configuração 1. Falhas do agente (script ausente, queda no meio, controlador inválido) encerram com erro | ✅ |
| **5. Piloto nas instâncias de desenvolvimento** | Execuções das configurações em A, 344 e 240, com o vento do CEC ([ablation.py](../../src/analysis/ablation.py)), e dos 6 pares fixos contra o sorteio na A ([operator_headroom.py](../../src/analysis/operator_headroom.py)) | Recompensa por posto, ordem sorteada, DQN sem mitigação e aquecimento de 5% adotados (D24). O cold start existe e cresce com a instância; o Dual-Agent empata com o aquecimento de 5% nas três instâncias (33 de 60 execuções, p = 0,52) | ✅ |
| **6. Lote e análise** | Lotes no supercomputador; scripts de HV, IGD, Spacing, curvas, testes e frequência das ações | Tabelas e figuras do artigo geradas a partir de `dataset/` | ⏳ |

### 5.1 Canal de comunicação com o agente

Com uma decisão a cada 2.000 avaliações (D3), há só **~500 chamadas por execução**, contra ~2.000 avaliações (~0,5 s na A) entre duas chamadas. O custo de uma ida e volta por decisão é desprezível.

| Opção | Treino online | Veredito |
|---|---|---|
| ONNX Runtime | Não (só inferência) | Descartada |
| **IPC por decisão** (pipe com Python + PyTorch) | Sim | **Recomendada**: simples e com sobrecarga desprezível |
| libtorch embutida | Sim | Desnecessária com ~500 chamadas por execução |

Protocolo implementado, uma linha de texto por mensagem:

```
C++ → agente:  decide <avaliações> <recompensa> <f1> <f2> <f3> <f4> <f5>
agente → C++:  <ação 0–5> <tabular | dqn | explore | random>
C++ → agente:  end <avaliações> <recompensa> <f1> <f2> <f3> <f4> <f5>     (última transição; o agente encerra)
```

O agente tabular e a DQN ficam no lado Python, junto com o buffer e o seletor β(t).

---

## 6. Pendências

As decisões de desenho estão fechadas (D1 a D20, índice em [decisoes.md](decisoes.md)). Ficam:

| Pendência | Quando |
|---|---|
| ε da estagnação com vento variável (D4, D20) | Fase 5 |
| Escala da recompensa × 100 (D7) | Fase 5 |
| Sobrecarga do agente e custo final do experimento (D19) | Fase 5 |

As ferramentas de análise e verificação estão em [src/analysis/](../../src/analysis/README.md); os pilotos das decisões D1 a D22, no commit `67e016131` (pasta `experiments/pilots/`).

---

## Referências

As referências completas, com os PDFs, estão em [decisoes.md](decisoes.md#referências) e em [papers/](papers/).

# Roadmap CEC: seleção de operadores por DRL com mitigação de cold-start

Documento técnico da nova fase do projeto: acoplar um controlador de **Deep Reinforcement Learning** ao MOEA/D para **Adaptive Operator Selection (AOS)**, com o controle **Dual-Agent** proposto no artigo do CEC para mitigar o cold-start. A proposta do artigo está em [cec_cold_start/](CEC%20-%20Dual-Agent%20Reinforcement%20Learning%20for%20Cold-S%2040dfd11a808380168fb2ca6891a3f2fa.md).

> **Convenção.** O que vem do documento do CEC está marcado como **[CEC]**. O resto (features, recompensa, cronograma da transição, canal de comunicação) é **proposta de implementação** e precisa ser validado com o orientador. As decisões em aberto estão na [seção 6](#6-decisões-em-aberto).

---

## 1. Objetivo da fase

**Pergunta de pesquisa [CEC]:** *a mitigação do cold-start por um controlador Dual-Agent melhora a convergência e a qualidade da Fronteira de Pareto na configuração dinâmica do MOEA/D, em comparação ao warm-up aleatório?*

**Hipótese [CEC]:** um agente tabular $O(1)$ ativo desde a geração 0 toma decisões informadas desde o primeiro passo, elimina o custo de oportunidade da exploração aleatória e alimenta o *replay buffer* com transições de qualidade antes da transição suave para a Dueling DDQN.

**Escopo deste artigo:** só **AOS**. O agente escolhe, a cada decisão, qual crossover e qual mutação aplicar, a partir do pool de [operadores_geneticos.md](../operadores_geneticos/operadores_geneticos.md). Ficam para trabalhos futuros as outras dimensões estruturais citadas no CEC: adaptação de vetores de peso (AAVS) e seleção da função de agregação (AAFS).

**Contribuições [CEC]:**

1. Primeiro controle Dual-Agent (tabular → Deep RL) para DAC no MOEA/D. O único precedente da arquitetura, Yousif et al. (2026), é mono-objetivo e seleciona metaheurísticas.
2. Primeiro estudo de ablação que isola a contribuição causal da mitigação do cold-start.

### 1.1 Precedentes [CEC]

| Artigo | Framework | Objetivos | RL | Solução para o cold-start | Lacuna |
|---|---|---|---|---|---|
| Yousif et al. (2026) | Híbrido Walrus-Gazelle | Mono | Tabular Q + DQN | Ênfase tabular inicial, transição gradual | Não é MOEA/D; não atua em componentes estruturais |
| Ming et al. (2024) | CMOEAs (inclui MOEA/D-DAE) | Multi | DQN | Operadores aleatórios (*random warm-up*) | Sem agente tabular; gasta avaliações com escolhas aleatórias |
| Zhou et al. (2024) | Inclui R-MOEA/D | Multi | Q-Learning contínuo | Política pré-treinada *offline* | Conhecimento offline; sem transição online |
| Sharma et al. (2019) | Evolução Diferencial | Mono | Double DQN | Treino offline, uso online | Só AOS; sem MOEA/D |
| Wang et al. (2024) | MOEA com restrições | Multi | Deep Q-Learning | Coleta de amostras em 2 estágios | Sem transição tabular → profundo |
| Chu e Tian (2025) | MOEA com recomendação | Multi | SARSA + Q-Learning | Transição de política por fases | Os dois agentes são tabulares |

---

## 2. Formulação como MDP

### 2.1 Granularidade da decisão

Uma **decisão** acontece a cada iteração de subproblema, no passo 2.2 do laço ([moead.md](../moead.md#4-fluxo-do-algoritmo)). Por execução são $N \times$ gerações $\approx 100 \times 5.000 = 500.000$ decisões.

As probabilidades de aplicação (0,5 para o crossover e 0,5 para a mutação) **continuam fixas** em todas as configurações. O agente decide **qual** operador aplicar, e não **se** aplica. Assim, o orçamento esperado por decisão é igual ao do baseline, e a única variável da ablação é a escolha do operador. Decisões em que nenhum operador é aplicado (25%) não geram avaliação nem transição.

### 2.2 Espaço de ações (A)

Ação discreta = par (crossover, mutação), $|A| = 3 \times 3 = 9$:

| | `random` | `worst` | `movement` |
|---|---|---|---|
| `onepoint` | $a_0$ (baseline) | $a_1$ | $a_2$ |
| `blockswap` | $a_3$ | $a_4$ | $a_5$ |
| `blockcopy` | $a_6$ | $a_7$ | $a_8$ |

| Operador do pool | Nome no pedido original | Papel |
|---|---|---|
| `onepoint` | Crossover 1D baseline | Recombina faixas contíguas |
| `blockswap` | Spatial Block-Swap | Troca um retângulo da mesma região |
| `blockcopy` | BlockCopy | Transplanta um padrão para outra região |
| `random` | Mutação uniforme | Salto longo (exploração) |
| `worst` | Mutação da pior turbina | Salto dirigido pelo custo ou pelo wake |
| `movement` | Mutação local (no lugar da gaussiana) | Ajuste fino, 0,5–0,7 km |

A mutação gaussiana local não existe no código: foi avaliada e substituída pela Movement Mutation ([operadores_geneticos.md](../operadores_geneticos/operadores_geneticos.md#41-por-que-não-há-mutação-gaussiana)).

Quando o sorteio aplica só um dos dois operadores do par, a recompensa vai para o par inteiro. A alternativa de dois agentes (um por tipo de operador) fica como variante, se a atribuição de crédito se mostrar ruidosa.

### 2.3 Espaço de estados (S)

Vetor contínuo, com todas as componentes em $[0, 1]$, calculado em C++ antes de cada decisão. As métricas do arquivo usam objetivos **normalizados** pelos pontos ideal e nadir do arquivo atual (problema 2 de [problemas_conhecidos.md](../problemas_conhecidos.md)).

| Grupo | Feature | Definição | Custo |
|---|---|---|---|
| Estágio da busca | $t / T_{\max}$ | `countRevalue / stop_criteria` | $O(1)$ |
| Arquivo Pareto | Tamanho | $\lvert \mathcal{A} \rvert / 300$ | $O(1)$ |
| | Hipervolume | HV normalizado do arquivo (2D: ordenação, $O(n \log n)$, $n \leq 300$) | Por geração |
| | Variação recente do HV | $\Delta$HV nas últimas $W$ gerações | Por geração |
| | Taxa de sucesso | Fração das avaliações das últimas $W$ gerações aceitas pelo `adicionarSol` | $O(1)$ incremental |
| | Spacing | SP do arquivo normalizado | Por geração |
| | Estagnação | Gerações desde a última melhoria de $z^*$ | $O(1)$ |
| Subproblema | Peso | $\lambda_{i1}$ (peso do custo) | $O(1)$ |
| | Distância ao ideal | $g^{te}$ normalizado de $x_i$ | $O(1)$ |
| Operadores (opcional) | Sucesso recente por ação | Taxa de substituição das últimas $W$ aplicações de cada ação | $O(1)$ incremental |

As métricas do arquivo são recalculadas uma vez por geração e reaproveitadas pelas 100 decisões dela. Com ~230 µs por avaliação, o custo das features é desprezível.

### 2.4 Função de recompensa (R)

Calculada depois da substituição (passo 2.4), sobre os dois filhos:

$$
r_t = \underbrace{\frac{1}{T}\sum_{j \in B(i)} \max\!\left(0,\; \frac{g^{te}_j(x_j) - g^{te}_j(y)}{g^{te}_j(x_j)}\right)}_{\text{melhoria de } g^{te}} \;+\; w_A \cdot \underbrace{\mathbb{1}[\text{filho aceito no arquivo}]}_{\text{não dominância}} \;+\; w_{HV} \cdot \underbrace{\Delta HV}_{\text{contribuição marginal}} \;-\; c \cdot \underbrace{\mathbb{1}[\text{nenhuma melhoria}]}_{\text{penalidade}}
$$

- **Melhoria de $g^{te}$**: melhoria relativa nos vizinhos substituídos, com $g^{te}$ calculado nos objetivos normalizados. É o sinal local do subproblema.
- **Aceitação no arquivo**: o valor de retorno de `adicionarSol`, hoje descartado pelos operadores. É o sinal global e o mais barato.
- **Contribuição marginal de HV**: $HV(\mathcal{A} \cup \{y\}) - HV(\mathcal{A})$ em 2D, $O(\lvert\mathcal{A}\rvert)$ por filho.
- **Penalidade**: quando os filhos não substituem nenhum vizinho nem entram no arquivo (solução dominada ou sem melhoria).

**Proposta de partida:** começar com os dois primeiros termos ($w_A = 1$, $w_{HV} = 0$, $c = 0$) e registrar os quatro em log. Os pesos dos demais são calibrados depois, com a ablação já funcionando.

**Custo por ação:** o Block Swap e o BlockCopy não avaliam filhos idênticos à base, e o `onepoint` avalia. Enquanto a regra não for única (problema 10), ações diferentes gastam orçamentos diferentes, e a recompensa por avaliação gasta não é comparável entre elas. Por isso a regra precisa ser uniformizada antes do treino.

### 2.5 Transições

Cada decisão gera $(s_t, a_t, r_t, s_{t+1})$, com $s_{t+1}$ o estado do mesmo subproblema na geração seguinte. Uma execução é um episódio, e o aprendizado é **online**, dentro da própria execução, sem pré-treino ([CEC]: o pré-treino offline é uma das abordagens que o artigo quer evitar).

---

## 3. Cold-start e a solução Dual-Agent

### 3.1 O problema

Uma DQN começa com pesos aleatórios e o *replay buffer* vazio [CEC]. Até acumular transições suficientes para um minibatch e algumas centenas de atualizações, a política é ruído. A literatura contorna isso de duas formas [CEC]:

- **Warm-up aleatório**: as primeiras $W$ decisões são sorteadas para encher o buffer. Gasta avaliações com escolhas cegas.
- **Pré-treino offline**: chega com uma política pronta, mas exige centenas de horas de computação e não se adapta online.

No nosso caso, o desperdício cai na fase que mais importa. O orçamento é fixo (1.000.000 avaliações) e é no começo que a frente se move mais rápido. Um warm-up de 5% gasta 50.000 avaliações (~250 gerações) com escolhas aleatórias. Além disso, as transições do warm-up são as primeiras do buffer e enviesam o treino inicial da DQN.

A afirmação de que o começo concentra o ganho de HV ainda precisa ser medida. Os snapshots atuais (a cada 100.000 avaliações) são grossos demais para isso ([seção 5](#5-roadmap-técnico), fase 3).

### 3.2 Arquitetura Dual-Agent [CEC]

```
                 estado s_t (vetor da seção 2.3)
                        │
         ┌──────────────┴──────────────┐
         ▼                             ▼
  Agente tabular                 Dueling DDQN
  Q-learning, O(1)               (online + target)
  estado discretizado            estado contínuo
         │                             │
         │ a_tab                       │ a_deep
         └──────────┬──────────────────┘
                    ▼
       seletor: usa a_deep com probabilidade β(t)
                    │
                    ▼
            MOEA/D aplica o par
                    │
                    ▼
     (s_t, a_t, r_t, s_{t+1}) ──► replay buffer ──► treino da DDQN
                    └─────────────► atualização da tabela Q
```

1. **Agente tabular (desde a geração 0).** Q-learning sobre uma discretização pequena do estado. Proposta: estágio ($t/T_{\max}$ em 4 faixas) × foco do subproblema ($\lambda_{i1}$ em 3 faixas: custo, equilíbrio, potência) × tendência do sucesso (3 faixas: melhorando, estável, piorando) = 36 estados × 9 ações = 324 valores Q. Decide em $O(1)$ e aprende com dezenas de amostras por célula, enquanto a DQN precisa de milhares.
2. **Dueling DDQN (treinada desde a geração 0, usada aos poucos).** Recebe o estado contínuo. É treinada com as transições do buffer, que no início vêm só das decisões do agente tabular.
3. **Transição suave.** O seletor usa a ação da DDQN com probabilidade $\beta(t)$, que cresce de 0 a 1. Proposta: $\beta$ só começa a crescer quando o buffer tem $B_{\min}$ transições, e cresce linearmente até uma fração $t_{\text{fim}}$ do orçamento. Um critério adaptativo (ex.: concordância entre as duas políticas ou estabilidade da perda TD) é uma variante a avaliar.
4. **Buffer compartilhado.** As transições das duas políticas entram no mesmo buffer, então a DDQN aprende também com as decisões do agente tabular.

**O que torna a decisão da geração 0 "informada".** Com a tabela zerada, o agente tabular também começaria às cegas. Proposta: inicializar a tabela com uma preferência pelo par baseline ($a_0$ = `onepoint` + `random`, a melhor combinação medida até agora). Assim, a geração 0 se comporta como o MOEA/D padrão, e não como o warm-up aleatório, e a tabela se afasta do baseline à medida que as recompensas chegam. A exploração do agente tabular usa ε-greedy com ε pequeno ou UCB.

### 3.3 Diferença entre as configurações 2 e 3

As duas configurações usam **a mesma DDQN, com os mesmos hiperparâmetros e o mesmo período inicial** ($W$ decisões, até o buffer atingir $B_{\min}$). Muda só quem decide nesse período e como a DDQN assume:

| | Configuração 2: DRL sem mitigação | Configuração 3: Dual-Agent (proposta) |
|---|---|---|
| Decisões no período inicial | Sorteadas uniformemente entre as 9 ações | Agente tabular |
| Conteúdo inicial do buffer | Transições aleatórias | Transições do agente tabular |
| Entrada da DDQN | Abrupta: ε-greedy a partir do fim do período | Gradual: $\beta(t)$ |

---

## 4. Protocolo experimental e ablação

### 4.1 Configurações

| # | Nome | Seleção de operadores | Papel na ablação |
|---|---|---|---|
| 1 | **Baseline** | Estática: `onepoint` + `random`, prob. 0,5 / 0,5 (o código atual) | Referência sem adaptação |
| 2 | **DRL sem mitigação** | Dueling DDQN com warm-up aleatório | Estado da arte (Ming et al. 2024) |
| 3 | **DRL com mitigação** | Dual-Agent (tabular → Dueling DDQN) | Proposta do CEC |

**Controles recomendados** (baratos e necessários para uma conclusão causal):

| # | Nome | Pergunta que responde |
|---|---|---|
| 1b | Seleção aleatória uniforme entre as 9 ações, a execução inteira | O ganho vem de aprender, ou só de ter um pool maior? |
| 3b | Só o agente tabular, sem DDQN | A DDQN acrescenta algo depois da transição? |

Comparações centrais: **3 vs 2** (contribuição da mitigação, a principal do artigo), **2 vs 1** e **3 vs 1** (contribuição do AOS), **2 vs 1b** (aprender vs sortear).

### 4.2 Desenho

- **Instâncias**: A–J (de referência) e uma amostra estratificada das sintéticas, por número de zonas e de turbinas.
- **Execuções**: 20 por (instância, configuração). A execução $r$ usa a semente $r$ e o mesmo cenário de vento nas cinco configurações.
- **Orçamento**: 1.000.000 avaliações, com o critério checado por subproblema (problema 6).
- **Custo estimado**: ~4 min por execução na A sem o agente. Com 10 instâncias, 5 configurações e 20 runs, são 1.000 execuções, ou ~70–140 CPU-horas, considerando 1× a 2× de sobrecarga do agente.

### 4.3 Métricas

| Métrica | Definição | Uso |
|---|---|---|
| **HV** | Hipervolume com objetivos normalizados pelos extremos de todas as frentes finais da instância e ponto de referência 1,1 (o mesmo critério de [docs/operadores_geneticos/movement_mutation](../operadores_geneticos/movement_mutation/operador-movement-mutation.md#52-experimento-cada-mutação-sozinha)) | Qualidade principal |
| **IGD** | Distância média da frente de referência à frente obtida. A frente verdadeira é desconhecida, então a de referência é a não dominada da união de todas as execuções de todas as configurações na instância | Convergência e cobertura |
| **SP** | Spacing (Schott) | Uniformidade |
| **Curva de HV** | HV em função das avaliações | Efeito do cold-start (o começo da curva) e qualidade anytime (área sob a curva) |
| **Estabilidade** | Desvio-padrão e IQR do HV final entre as 20 execuções | Robustez da convergência |
| **Uso dos operadores** | Frequência de cada ação ao longo das avaliações | Interpretação da política aprendida |

O efeito do cold-start está nas primeiras dezenas de milhares de avaliações, então a curva de HV precisa de snapshots mais densos no início: a cada 10.000 avaliações até 100.000, e a cada 100.000 depois.

**Estatística**: Mann-Whitney bilateral por instância, como no estudo da Movement Mutation, com correção de Holm para as comparações múltiplas. Teste de Friedman com pós-teste de Nemenyi no conjunto de instâncias. Se a semente se mostrar suficiente para parear as execuções, usar o teste de Wilcoxon pareado.

---

## 5. Roadmap técnico

| Fase | Entrega | Critério de pronto |
|---|---|---|
| **0. Correções bloqueantes** | Problemas 2, 3, 10, 6, 4 e 1 de [problemas_conhecidos.md](../problemas_conhecidos.md): normalização para estado e recompensa; semente como argumento, registrada no `log.txt`; regra única para filho idêntico; critério de parada por subproblema; guarda na mutação `random`; política de vento definida | Duas execuções com a mesma semente geram o mesmo arquivo Pareto |
| **1. Interface dos operadores** | Um único `evaluate_and_register(Solution&)` no lugar dos 7 blocos de contagem duplicados, devolvendo a aceitação no arquivo; registro com os 3 crossovers e as 3 mutações sob uma assinatura comum (a `worst` recebe o $\lambda$ por um adaptador); `moead.cpp` escolhe o par por um controlador | O controlador estático reproduz o baseline com a mesma semente |
| **2. Estado e recompensa** | Módulo C++ com as features da seção 2.3, as métricas por geração (HV, SP, taxa de sucesso) e os termos de recompensa da seção 2.4; log opcional de $(s, a, r)$ | Valores conferidos contra um script Python que lê o log |
| **3. Snapshots e controles** | Snapshots densos no início; controladores das configurações 1, 1b (aleatório) e 3b (só tabular), que não precisam de rede | Ablação parcial (1, 1b, 3b) rodando em lote |
| **4. Canal C++ ↔ agente e DDQN** | Dueling DDQN e seletor Dual-Agent (seção 5.1) | Configurações 2 e 3 rodam na A dentro de 2× o tempo do baseline |
| **5. Lote e análise** | Novos argumentos no `moead.sh` e no `main.sh` (controlador, semente), scripts de HV, IGD, SP, curvas, testes e frequência das ações | Tabelas e figuras do artigo geradas a partir de `dataset/` |

### 5.1 Canal de comunicação com o agente

Restrições: o aprendizado é **online** (a rede treina durante a execução), há ~500.000 decisões por execução e uma avaliação custa ~230 µs.

| Opção | Treino online | Sobrecarga | Esforço | Veredito |
|---|---|---|---|---|
| ONNX Runtime | **Não** (só inferência) | Baixa | Médio | Descartada: só serve para política congelada |
| IPC por decisão (pipe ou ZeroMQ com Python) | Sim | Uma ida e volta por decisão (serialização + inferência), comparável às ~2 avaliações (~460 µs) de cada decisão | Baixo | Evitar: sobrecarga alta sem ganho sobre a versão por geração |
| **IPC por geração** (pipe com Python + PyTorch) | Sim | ~5.000 chamadas por execução: as 100 decisões da geração vão num lote, com as recompensas da geração anterior | Baixo | **Recomendada para o artigo** |
| libtorch embutida | Sim | Mínima | Alto (dependência grande no supercomputador; os headers podem quebrar o `-Werror` sem `-isystem`) | Plano B, se a IPC por geração não bastar |

Na IPC por geração, a política fica fixa durante cada geração e é atualizada entre gerações. As decisões de uma geração não dependem umas das outras, porque cada uma usa o estado do seu subproblema, e o estado global só muda por geração. O agente tabular pode ficar no lado Python, junto com a DDQN e o buffer, ou em C++, se a sua atualização dentro da geração se mostrar importante.

Protocolo mínimo, uma linha por mensagem:

```
C++ → agente:  {"gen": g, "states": [[...] × 100], "rewards": [r × 100], "done": false}
agente → C++:  {"actions": [a × 100]}
```

---

## 6. Decisões em aberto

| Decisão | Opções | Proposta deste documento |
|---|---|---|
| Granularidade da ação | Par (9 ações) ou dois agentes (3 + 3) | Par |
| Controle das probabilidades de aplicação | Fixas em 0,5 ou parte da ação | Fixas (é AOS, e não controle de parâmetros) |
| Recompensa | Combinação dos 4 termos da seção 2.4 | Melhoria de $g^{te}$ + aceitação no arquivo |
| Inicialização da tabela Q | Zero, otimista ou viés para o baseline | Viés para o baseline |
| Cronograma de $\beta(t)$ | Linear por orçamento ou adaptativo | Linear depois de $B_{\min}$ |
| Normalização do $g^{te}$ do MOEA/D | Só no estado e na recompensa, ou também na substituição | Só no estado e na recompensa, para que o baseline continue sendo o código atual |
| Vento | Fixo (10 m/s, 30°) ou sorteado por run | A decidir com o orientador; precisa ser o mesmo nas configurações |
| Instâncias sintéticas | Quantas e quais | Amostra estratificada por zonas e turbinas |

---

## Referências

As referências da proposta estão no [documento do CEC](CEC%20-%20Dual-Agent%20Reinforcement%20Learning%20for%20Cold-S%2040dfd11a808380168fb2ca6891a3f2fa.md) (`1-yousif.pdf`, `tian.pdf` e a tabela da seção 1.1). Os PDFs ainda não estão no repositório.

- Yousif et al. (2026). Dual-Agent (Tabular Q + DQN) para seleção de metaheurísticas, mono-objetivo. Precedente da arquitetura.
- Tian et al. DQN no MOEA/D para seleção de operadores (`tian.pdf`).
- Q. Zhang, H. Li. *MOEA/D: A Multiobjective Evolutionary Algorithm Based on Decomposition*. IEEE TEC, 2007.
- Z. Wang, T. Schaul, M. Hessel, H. van Hasselt, M. Lanctot, N. de Freitas. *Dueling Network Architectures for Deep Reinforcement Learning*. ICML 2016.
- H. van Hasselt, A. Guez, D. Silver. *Deep Reinforcement Learning with Double Q-learning*. AAAI 2016.

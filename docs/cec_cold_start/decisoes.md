# Decisões de projeto do agente DRL

Registro das decisões tomadas para o MDP do [roadmap](roadmap_cec_drl_operators.md): o que foi decidido, por quê e quais trabalhos da literatura servem de precedente. Os PDFs citados com arquivo estão em [papers/](papers/). As ferramentas de análise ficam em [src/analysis/](../../src/analysis/README.md); os pilotos das decisões D1 a D22 estão no histórico do git (commit `67e016131`, pasta `experiments/pilots/`).

| # | Decisão | Data | Status |
|---|---|---|---|
| D1 | Granularidade A: uma decisão por geração para todos os subproblemas | 2026-11-29 | ✅ Decidida |
| D2 | Recompensa = ΔHV normalizado; FE/FE_max e Spacing entram no estado | 2026-11-29 | ✅ Revista na D24 |
| D3 | Intervalo de decisão: a cada 2.000 avaliações (~10 gerações, ~500 decisões por execução); 8.000 avaliações como teste de sensibilidade | 2026-11-30 | ✅ Decidida |
| D4 | Espaço de estados: 5 dimensões (FE/FE_max, estagnação, log₁₀ ΔHV, Spacing, diversidade geográfica dos layouts). A diversidade foi trocada pela taxa de entrada no arquivo na D22 | 2026-11-30 | ✅ Revista na D22 |
| D5 | Normalização dos objetivos: limites exatos calculados pela instância (custo mínimo e máximo, potência 0 e sem esteira); ponto de referência (1, 1) | 2026-11-30 | ✅ Decidida |
| D6 | HV reportado no artigo: limites exatos da instância (D5), com área sob a curva até 30% como métrica principal | 2026-11-30, revista em 2026-12-10 | ✅ Decidida |
| D7 | Modelo de RL da parte profunda do Dual-Agent: Double DQN, com a rede do Yousif (MLP 2 × 64, ReLU) | 2026-11-30 | ✅ Revista na D24 |
| D8 | Início aleatório da configuração 2 (DRL sem mitigação): 30% do orçamento, com sensibilidade em 5% | 2026-11-30 | ✅ Revista na D24 |
| D9 | Exploração do agente tabular: ε-greedy com ε₀ = 0,1 caindo linearmente até 0 (Yousif 2026) | 2026-11-30 | ✅ Decidida |
| D10 | Estados do agente tabular: melhora (3 faixas) × diversidade (3 faixas) = 9 estados × 9 pares = 81 células. A diversidade foi trocada pela estagnação na D22, e os pares caíram para 6 na D18 | 2026-12-01 | ✅ Revista na D22 |
| D11 | Taxa de aprendizado do agente tabular: α = max(1/n, 0,1), com n = visitas à célula | 2026-12-01 | ✅ Decidida |
| D12 | Fator de desconto do agente tabular: γ = 0,9, o mesmo da DQN | 2026-12-01 | ✅ Decidida |
| D13 | Tabela inicial do agente tabular: par nunca usado no estado tem prioridade; desempate começando pelo par padrão | 2026-12-01 | ✅ Revista na D24 |
| D14 | Transição tabular → DQN: passagem definitiva por sorteio, β linear de 0 (decisão 32) a 1 (30% do orçamento) | 2026-12-01 | ✅ Decidida |
| D15 | Exploração da DQN: ε(t) = 0,1 · (1 − t/T), o mesmo do tabular, igual nas configurações 2 e 3 | 2026-12-01 | ✅ Decidida |
| D16 | Transições do início da busca: nenhuma é descartada; todas entram no buffer e na tabela desde a primeira decisão | 2026-12-01 | ✅ Decidida |
| D17 | Filho idêntico a um dos pais: não é avaliado nem contado, nos três crossovers | 2026-12-01 | ✅ Decidida e aplicada |
| D18 | Conjunto de ações: 2 crossovers (`onepoint`, `blockswap`) × 3 mutações = 6 pares; o BlockCopy fica implementado, mas fora dos experimentos | 2026-12-01 | ✅ Revista na D25 |
| D19 | Experimento: 299 instâncias (B–J e 0–290, sem a 240), 3 configurações (sem agente, sem mitigação, Dual-Agent), 20 execuções por instância e configuração | 2026-12-01 | ✅ Revista na D26 |
| D20 | Vento: um cenário por (instância, execução), o mesmo do artigo do CEC 2026, lido de `scripts/wind_scenarios.txt` | 2026-12-01 | ✅ Decidida e aplicada |
| D21 | Fórmula do Spacing (feature 4): Spacing de Schott (L1) dividido pela distância média entre vizinhas, levado a [0, 1] por x/(1+x) | 2026-12-01 | ✅ Decidida |
| D22 | Revisão do estado: sai a diversidade geográfica dos layouts, entra a taxa de entrada no arquivo (5 features); o tabular passa a usar melhora × estagnação | 2026-12-02 | ✅ Decidida |
| D23 | Resultados e análise estatística: tabela de áreas sob a curva por instância, um Wilcoxon pareado sobre as 299 instâncias para a tese (sem correção) e para o cold start (Holm), tabela de paradas e curvas de HV | 2026-12-11 | ✅ Revista na D26 |
| D24 | Revisão depois do piloto da fase 5: 4 configurações (entra a DQN sem mitigação), aquecimento aleatório de 5%, recompensa por posto e ordem sorteada da primeira rodada do tabular | 2026-12-11 | ✅ Revista na D26 |
| D25 | Terceiro crossover: `windstrip` (Block Swap numa faixa paralela ao vento) entra nas ações, que passam a 3 × 3 = 9 pares; provisório, até a validação em duas instâncias de desenvolvimento | 2026-12-11 | ✅ Decidida e aplicada (provisória) |
| D26 | Configurações sem agente: três pares fixos (`onepoint` + `random`, `blockswap` + `worst`, `windstrip` + `worst`), totalizando 6 configurações; os grupos da análise passam a ser a tese, o cold start e o agente contra os pares fixos | 2026-12-11 | ✅ Decidida e aplicada |
| D27 | IGD e IGD+ como métricas complementares: frente salva em 14 pontos (25 mil a 1 milhão), referência por execução (as 6 configurações no mesmo vento), limites da D5; entram na tabela de paradas da D23 | 2026-12-11 | ✅ Decidida e aplicada |

---

## D1. Granularidade da decisão: opção A (por geração)

### Decisão

O agente escolhe **um par (crossover, mutação) por geração**, e o mesmo par vale para todos os N = 100 subproblemas daquela geração. O estado descreve a população inteira e a recompensa é calculada uma vez por geração.

### Opções consideradas

| | A — por geração | B — por subproblema |
|---|---|---|
| Quando decide | 1 vez por geração | N vezes por geração, uma para cada subproblema $i$ |
| Estado | Global (população e arquivo) | Global + local ($\lambda_{i1}$ do subproblema) |
| Recompensa | Uma por geração (ΔHV) | Uma por filho (melhoria de $g^{te}$ e contribuição de HV) |
| Vantagem | Simples, alinhada à maioria dos trabalhos com DRL | Pode dar operadores diferentes para regiões diferentes da frente |
| Pré-condição | — | O melhor operador precisa **mudar** com $\lambda_{i1}$ |

### Por que A

A B só traz ganho se subproblemas diferentes precisarem de operadores diferentes. Testamos essa pré-condição e ela **não se confirmou**.

**Teste:** 9 pares fixos (3 crossovers × 3 mutações) × 2 instâncias (A e 240) × 5 execuções, 1.000.000 de avaliações, vento padrão (10 m/s, 30°). Para cada filho, foi registrado se ele vence ao menos um vizinho de $B(i)$ no $g^{te}$, separado por faixa de $\lambda_{i1}$ (5 faixas) e por quartil do orçamento.

**Resultado:**

1. **A ordem dos operadores não muda com $\lambda_{i1}$ nem com a fase da busca.** Em todas as faixas e quartis, `onepoint` é o crossover com mais sucesso (seguido do `blockswap`) e `movement` é a mutação com mais sucesso. O λ muda só a intensidade: `random` e `worst` têm mais sucesso nos subproblemas focados em potência (na A, 1,1% contra 0,4% nos focados em custo), mas ficam atrás da `movement` em todas as faixas. Uma política B convergiria para o mesmo par em todos os subproblemas, que é a A.
2. **O sucesso imediato contradiz o HV final.** O par com mais sucesso por filho é o pior no fim:

   | Par | HV final na A | HV final na 240 |
   |---|---|---|
   | `blockswap` + `worst` | **1,110** (1º) | **0,933** (1º) |
   | `onepoint` + `random` (baseline atual) | 1,098 (4º) | 0,910 (4º) |
   | `onepoint` + `movement` | 1,074 (9º) | 0,811 (9º) |

   HV normalizado pelos extremos de todas as frentes da instância, ponto de referência 1,1. A recompensa por filho da B dependeria justamente de um sinal local desse tipo, que se mostrou enganoso. Na A, a recompensa é o ΔHV do arquivo, e a soma dos ΔHV ao longo da execução é exatamente $HV_{final} - HV_{inicial}$.
3. **Custo de implementação.** A B exige N decisões e N recompensas por geração, crédito por filho e um estado com parte local. A A troca informação com o agente uma vez por geração.

**Limitações do teste:** 5 execuções por par, só as instâncias A e 240, um único cenário de vento e sem teste estatístico. A medida de sucesso foi "vence algum vizinho", e não a melhoria sobre o pai (FIR) nem a contribuição de HV.

### Precedentes na literatura

**Decisão por geração (opção A):**

- **Ming et al. (2024)** — DQN escolhe o operador da população a cada iteração; estado com convergência, diversidade e viabilidade; recompensa = melhoria do estado da população. ([ming_2024.pdf](papers/ming_2024.pdf))
- **Tian et al. (2024)** — DQN escolhe, a cada geração, a estratégia de seleção ambiental da população inteira; recompensa baseada em HV. ([ye_tian_2024.pdf](papers/ye_tian_2024.pdf))
- **Xue et al. (2025)**, QLMOEA/D-AWA — Q-learning no MOEA/D escolhe parâmetros (valor do Tchebycheff e nº de vetores de peso) uma vez por geração, com estado tabular de convergência e diversidade. O próprio artigo cita trabalhos em que a seleção de operador "ocorre antes do início de cada geração". ([fei_xue_2024.pdf](papers/fei_xue_2024.pdf))
- **Zong et al. (2025)** — agentes de RL ajustam o MOEA a cada iteração, com estado global de progresso, qualidade e diversidade da população. ([Mengjie_zong_2025.pdf](papers/Mengjie_zong_2025.pdf))
- **Yousif et al. (2026)** — Dual-Agent (precedente da arquitetura) também decide uma vez por iteração (ε-greedy sobre o estado atual), para a população inteira. ([yousif_2026.pdf](papers/yousif_2026.pdf))

**Decisão por subproblema ou por pai (opção B), considerada e descartada:**

- **Li et al. (2014)**, FRRMAB — bandit no MOEA/D, crédito pela melhoria relativa de fitness (FIR) em janela deslizante. Escolhe um operador por filho, mas a política é a mesma para todos os subproblemas.
- **Sun e Li (2020)**, DYTS — Thompson sampling dinâmico no MOEA/D, também por filho e sem estado local.
- **Tian et al. (2023)**, MOEA/D-DQN — DQN escolhe o operador para cada pai, com as variáveis de decisão do pai como estado. É o precedente mais próximo da B, mas diferencia pelo layout do pai, e não pelo $\lambda$.
- **Brambila-Hernández et al. (2024)**, MOEA/D-QL — Q-learning para seleção de operador no MOEA/D.

FRRMAB e DYTS decidem por filho, mas não têm estado: para eles, decidir por filho ou por geração muda só a frequência de atualização. A diferenciação por $\lambda_{i1}$, que era o argumento da B, não tem precedente direto e não se sustentou no teste.

### Consequências

- O estado tem só features globais; $\lambda_{i1}$ sai do estado.
- A recompensa deve medir a qualidade da frente (ΔHV), não o sucesso local dos filhos ([D2](#d2-função-de-recompensa-δhv-normalizado)). A taxa de sucesso por operador pode ficar no estado como informação, mas não como recompensa.
- Dois achados do teste ficam para decisões futuras:
  - `blockswap` + `worst` supera o baseline `onepoint` + `random` nas duas instâncias. Vale incluir o **melhor par fixo** como baseline da ablação.
  - O BlockCopy vence um vizinho em só 0,02% a 0,3% dos filhos, contra 2% a 14% dos outros crossovers. **Investigado** (3 execuções de `blockcopy` + `random` em A e em 240): não é defeito de código, porque a malha da translação reconhece 100% das fundações e nenhum filho sai idêntico à base. A causa é de desenho. A origem é centrada numa turbina do doador e tem muitas turbinas (~14 por zona na A, ~44 na 240). O destino é centrado numa fundação sorteada, quase sempre vazia, e tem poucas turbinas (~3 na A, ~18 na 240). Para manter a cota, o operador remove ao acaso ~8 (A) e ~23 (240) turbinas da base espalhadas pela zona. Com isso, cerca de 60% das turbinas do filho mudam: o filho nunca domina a base e é dominado por ela em 17% a 28% dos casos. Corrigir (por exemplo, centrar o destino numa turbina da base) é uma decisão de desenho pendente.

---

## D2. Função de recompensa: ΔHV normalizado

> **Revista na [D24](#d24-revisão-depois-do-piloto-da-fase-5):** o agente recebe o posto do ΔHV entre os 20 anteriores, e não o ΔHV × 100. O ΔHV continua sendo o sinal medido.

### Decisão

**Recompensa:**

$$
R_t = HV_{norm}(t) - HV_{norm}(t-1)
$$

$HV_{norm}$ é o hipervolume do arquivo Pareto com os objetivos normalizados por **limites fixos durante toda a execução**. Assim, $HV(t)$ e $HV(t-1)$ estão sempre na mesma escala, e a soma das recompensas de uma execução é exatamente $HV_{final} - HV_0$. Com o fator de desconto γ = 0,9 da [D7](#d7-modelo-de-rl-double-dqn), o agente otimiza a soma descontada, isto é, o ganho de HV das próximas ~10 decisões; a igualdade com o HV final vale exatamente só com γ = 1. Um fator constante de escala pode ser aplicado para estabilidade numérica. Os limites e o ponto de referência estão na [D5](#d5-normalização-dos-objetivos-limites-exatos-pela-instância).

**Estado:** a noção de tempo e a de distribuição da frente entram como features, e não na recompensa:

- **FE/FE_max**, a fração do orçamento já consumida;
- **Spacing** do arquivo, normalizado.

### Proposta inicial e o que mudou

O rascunho em [Função de Recompensa](Função%20de%20Recompensa%20428fd11a808380dabd72ce096532796f.md) propunha:

$$
R_t = \Delta HV_t^{norm} \times \left(1 + \max(Spacing_{t-1} - Spacing_t, 0)\right) \times \left(1 - \frac{\text{Evals}}{\text{MaxEvals}}\right)
$$

| Termo | Decisão | Motivo |
|---|---|---|
| $\Delta HV^{norm}$ | ✅ Mantido | Alinhado à métrica final; precedente direto em Tian 2024, normalização inspirada em Guo 2025 |
| Multiplicador do Spacing | ➡️ Vai para o estado | Explorável, fora de escala e ruidoso no nosso arquivo (abaixo) |
| Decaimento $1 - E/E_{max}$ | ➡️ Vira FE/FE_max no estado | Produz o efeito contrário ao pretendido (abaixo) |

### Por que ΔHV

1. **Alinhamento:** o agente maximiza a soma das recompensas, e essa soma é o próprio ganho de HV da execução. Com desconto (γ = 0,9, D7), ele maximiza o ganho de HV das próximas ~10 decisões, que aponta na mesma direção do resultado final (item 2). O sucesso local por filho não tem essa propriedade e aponta para o par errado (D1, resultado 2).
2. **O ΔHV não cai na armadilha do sucesso local.** Nos snapshots do mesmo teste da D1, a ordem dos pares pelo HV já aparece aos 100 mil avaliações e quase não muda até o fim:

   | Par | HV na A, 100 mil | HV na A, 1 milhão | HV na 240, 100 mil | HV na 240, 1 milhão |
   |---|---|---|---|---|
   | `blockswap` + `worst` | 1,066 (1º) | 1,110 (1º) | 0,842 (1º) | 0,934 (1º) |
   | `onepoint` + `movement` | 1,010 (8º) | 1,074 (9º) | 0,745 (9º) | 0,813 (9º) |

   Um par que gera mais HV cedo também termina com mais HV. Ao contrário do sucesso por filho, o ganho de HV de curto prazo aponta na mesma direção do resultado final.
3. **Em 2 objetivos, o HV já mede convergência e espalhamento** da frente ao mesmo tempo.

### Por que o decaimento temporal sai da recompensa

A intenção era informar ao agente se a busca está no início ou no fim, para incentivar exploração no começo e *exploitation* no final. A intenção é válida, mas o multiplicador não produz esse efeito:

- O fator é o mesmo para todas as ações num dado instante. Ele não indica qual operador usar em cada fase, só faz os ganhos tardios valerem menos. O agente passa a preferir ações que dão HV **rápido**, ou seja, a convergência gulosa que a D1 mostrou ser ruim (`movement`).
- No fim da busca, as recompensas vão a zero e o agente deixa de distinguir os operadores. A fase de *exploitation* não é aprendida.

Com **FE/FE_max no estado**, o agente aprende uma política que depende do tempo. Se explorar no início aumenta o HV final, a soma dos ΔHV registra isso e o agente aprende sozinho "início → operador X, fim → operador Y".

### Por que o Spacing sai da recompensa

- **Pode ser explorado:** o `max(·, 0)` premia toda queda do Spacing e não pune as subidas. Basta o Spacing oscilar para o agente acumular bônus sem melhorar a frente. Além disso, a soma das recompensas deixa de ser o ganho de HV.
- **Escala:** o Spacing é medido em unidades dos objetivos (custo ~10⁷, potência ~10⁶). Sem normalização, o multiplicador explode.
- **Ruído:** o Spacing do arquivo muda mais por causa do grid adaptativo, que descarta soluções acima de 300, do que pelo operador escolhido.
- **Redundância:** em 2 objetivos, o HV já premia o espalhamento.

No **estado**, o Spacing continua informando ao agente como a frente está distribuída.

### Precedentes na literatura

**Como a literatura define a recompensa** (PDFs da pasta [papers/](papers/), conferidos no texto, e busca no Consensus em 2026-11-29/30):

| Família | Trabalho | Recompensa | Fonte |
|---|---|---|---|
| **Melhora de indicador da população ou do arquivo**, a família mais usada quando a decisão é por geração | Tian et al. (2024) | ΔHV relativo, $(HV_{t+1} - HV_t)/HV_t$ | [ye_tian_2024.pdf](papers/ye_tian_2024.pdf) |
| | Tsai e Chiang (2026) | $aIGD_2 = IGD(P_t, \text{Arquivo}_t)$: IGD da população em relação ao arquivo de não dominados. Testaram também $aIGD_1$, a melhora local de IGD entre gerações, e ficaram com $aIGD_2$ | [cheng_je_tsai_AND_tsung_che_chiang.pdf](papers/cheng_je_tsai_AND_tsung_che_chiang.pdf) |
| | Ming et al. (2024) | Melhora de convergência + diversidade + viabilidade da população | [ming_2024.pdf](papers/ming_2024.pdf) |
| | Ming et al. (2025) | $r_t = c + d + f$ do arquivo: melhora da média da soma dos objetivos (convergência), da amplitude de cada objetivo (diversidade) e da violação média (viabilidade) | [ming_2025_…pdf](papers/ming_2025_Automated_configuration_of_evolutionary_algorithms_via_deep_reinforcement_learning_for_constrained_multiobjective_optimization.pdf) |
| | Shao et al. (2024, 2026) | Melhora combinada de convergência e diversidade | Consensus (resumo) |
| | Zong et al. (2025) | Melhora do IGD, de segunda ordem, amplificada no fim | [Mengjie_zong_2025.pdf](papers/Mengjie_zong_2025.pdf) |
| | Xue et al. (2024), QLMOEA/D-AOS | Razão de melhora de Spacing e PD | Consensus (resumo) e citação em Tsai 2026 |
| **Melhora de cada filho**, típica de bandits ou de decisão por filho | Yin e Xiang (2024), AdaW-DDQN | $\hat r = 1$ se o filho melhora o pai, 0 caso contrário; a recompensa é a média numa janela FIFO, para estabilizar o sinal | [shihong_yin_AND_zhengrong_xiang.pdf](papers/shihong_yin_AND_zhengrong_xiang.pdf) |
| | Sun e Li (2020), DYTS; Li et al. (2014), FRRMAB | FIR, a melhora relativa do $g^{te}$ | [lei_sun_2020.pdf](papers/lei_sun_2020.pdf) |
| | Sharma et al. (2019) | Melhora do filho sobre o pai | [mudita_sharma_2019.pdf](papers/mudita_sharma_2019.pdf) |
| **Contagem de não dominados** | Zhao et al. (2026) | Nº de soluções novas no arquivo externo | [haoyi_zhao.pdf](papers/haoyi_zhao.pdf) |
| | Zhou et al. (2024) | Recompensa por indivíduo que continua não dominado | [zhou_2024.pdf](papers/zhou_2024.pdf) |
| **Outras** | Tahernezhad-Javazm et al. (2024), R2-RLMOEA | $V$ se a média dos quartis de desempenho (posto no R2 + norma L2) melhora, 0 se não. $V$ varia com a geração, de $c_{initial}$ a $c_{final}$ | [Tahernezhad-Javazm.pdf](papers/Tahernezhad-Javazm.pdf) |
| | Guo et al. (2025), RLDE-AFL (mono-objetivo) | Melhora do melhor valor, normalizada pela melhora total possível | [guo_2025.pdf](papers/guo_2025.pdf) |
| | Yousif et al. (2026) | $w_1 \Delta f + w_2 D - w_3 P_{stag}$ | [yousif_2026.pdf](papers/yousif_2026.pdf) |

**Leitura:** a maioria dos trabalhos que decidem uma vez por geração usa a **melhora de um indicador da frente** (HV, IGD ou convergência + diversidade). Vários somam termos de convergência e de diversidade porque usam IGD, que precisa de uma frente de referência, ou medidas separadas para cada aspecto. Em 2 objetivos, o HV sozinho mede os dois. O ΔHV normalizado pertence a essa família, e por isso não acrescentamos termos.

A forma escolhida (ΔHV com limites fixos, cuja soma é $HV_{final} - HV_0$) é uma **adaptação nossa**. Ela junta o sinal de Tian 2024 com a ideia de normalização de Guo 2025. Só Tian 2024 usa ΔHV como recompensa. Os demais trabalhos abaixo são precedentes de partes da decisão, e não do ΔHV.

**ΔHV como recompensa (precedente direto):**

- **Tian et al. (2024)** — recompensa = incremento relativo do HV, $(HV_{P_{t+1}} - HV_{P_t}) / HV_{P_t}$. Decisão por geração, como a nossa. ([ye_tian_2024.pdf](papers/ye_tian_2024.pdf))

**Normalização da melhora (inspiração da forma):**

- **Guo et al. (2025)**, RLDE-AFL — mono-objetivo. Recompensa = melhora do melhor valor, normalizada pela melhora total possível: $(y^*_{t-1} - y^*_t)/(y^*_0 - y^*)$. Assim, a soma das recompensas fica em [0, 1] e tem a mesma escala em todas as instâncias. ([guo_2025.pdf](papers/guo_2025.pdf))

**Recompensa = melhora da população inteira (e não de um filho):**

- **Ming et al. (2024)** — recompensa = melhora do estado da população (convergência + diversidade + viabilidade), sem HV. ([ming_2024.pdf](papers/ming_2024.pdf))

**Busca por outros precedentes de ΔHV:** nenhum outro trabalho usa ΔHV. Tsai 2026 usa IGD em relação ao arquivo; Ming 2025, convergência + diversidade + viabilidade do arquivo; Yin 2024, um sinal binário por filho; Tahernezhad 2024, uma comparação binária de quartis (tabela acima, conferido nos PDFs).

**Tempo no estado, e não na recompensa:**

- **Guo et al. (2025)** — a recompensa não tem fator temporal. O tempo entra no estado como $s_{time} = t/T$, com uma camada própria na rede. ([guo_2025.pdf](papers/guo_2025.pdf))
- **Guo et al. (2024)**, RL-DAS — FEs/MaxFEs é feature de estado. O fator MaxFEs/FEs_end da recompensa é constante por episódio, calculado depois do fim, e premia quem atinge o critério de parada antes. Com orçamento fixo, como o nosso, ele vale sempre 1.
- **Sharma et al. (2019)**, DE-DDQN — o orçamento restante é uma das 99 features de estado. ([mudita_sharma_2019.pdf](papers/mudita_sharma_2019.pdf))
- **Zong et al. (2025)** — faz o oposto do decaimento: **amplifica** as melhoras tardias, por serem mais difíceis. ([Mengjie_zong_2025.pdf](papers/Mengjie_zong_2025.pdf))
- **Tsai e Chiang (2026)** citam o MOEA/D-ODC, que usa um fator de amplificação **crescente** com as gerações para combater as recompensas esparsas do fim da busca.
- **Tahernezhad-Javazm et al. (2024)** multiplicam a recompensa por um fator $V$ que varia com a geração, com o argumento de que o desempenho dos operadores no início não é igual ao do fim. O sentido da variação depende de $c_{initial}$ e $c_{final}$, que não foram conferidos.
- Quando a literatura escala a recompensa pelo tempo, é para **reforçar o fim** da busca, onde as melhoras são raras. Nenhum dos trabalhos lidos usa um decaimento como $1 - E/E_{max}$.

**Diversidade na recompensa (alternativas consideradas):**

- **Xue et al. (2024)**, QLMOEA/D-AOS — recompensa baseada em Spacing e PD, no MOEA/D.
- **Ma et al. (2026)**, RGM — recompensa composta: filhos não dominados + contribuição marginal ao Spacing.
- **Shao et al. (2024, 2026)** — recompensa = melhora combinada de convergência e diversidade.
- **Zhao et al. (2026)**, QMOHH — recompensa = número de soluções não dominadas novas no arquivo externo. Não usa Spacing: o "decay" do artigo é um fator de tempo de sobrevivência na escolha do líder, e não na recompensa. ([haoyi_zhao.pdf](papers/haoyi_zhao.pdf))

### Variantes para uma ablação opcional

Para justificar a escolha com dados, se houver tempo ou se um revisor pedir. É separada da ablação do *cold-start* do roadmap e custa execuções próprias.

| Variante | Recompensa |
|---|---|
| Principal | $\Delta HV_{norm}$ |
| V1 | $\Delta HV_{norm} + w \cdot (-\Delta Spacing_{norm})$, aditiva e simétrica |
| V2 | Nº de soluções que entram no arquivo (Zhao 2026), com o retorno de `adicionarSol` |
| V3 | $\Delta HV_{norm}$ amplificado no fim da busca (Zong 2025, MOEA/D-ODC) |

### Pendências

- **Intervalo de decisão (fim da busca):** no fim, o ΔHV de uma única geração (~200 avaliações) fica perto de zero. A solução é decidir a cada K gerações, e não acrescentar termos à recompensa. **Resolvido na [D3](#d3-intervalo-de-decisão-a-cada-2000-avaliações)**. A alternativa da literatura (Zong 2025, MOEA/D-ODC) é multiplicar a recompensa por um fator que cresce com o tempo, para que ganhos pequenos no fim valham mais. Ela fica como variante V3, e não como versão principal, porque com o fator crescente a soma das recompensas deixa de ser o HV final: o agente passaria a dar mais peso ao fim da busca do que ao começo. Decidir a cada K gerações mantém essa propriedade, porque cada recompensa é só a soma do ΔHV de K gerações. Se a V3 ganhar da principal na ablação, a troca se justifica com dados.
- **Transições do início da busca:** nas primeiras gerações, o HV sobe rápido com qualquer operador, e a recompensa não distingue as ações. Tsai e Chiang (2026) descartam as transições das primeiras 20 gerações para não "contaminar" o replay buffer com esses sinais. Decidido na [D16](#d16-transições-do-início-da-busca-nenhuma-é-descartada): nenhuma transição é descartada.
- **Limitação da evidência:** a ordem do HV foi medida com pares fixos. Com o agente trocando de par, o efeito de cada escolha se mistura com o das seguintes. Os primeiros 100 mil avaliações não foram medidos.

---

## D3. Intervalo de decisão: a cada 2.000 avaliações

### Decisão

O agente decide **a cada 2.000 avaliações**. O par escolhido vale até o fim da primeira geração que completar 2.000 avaliações desde a última decisão. Só então o agente recebe a recompensa (o ΔHV acumulado nesse intervalo, D2), observa o novo estado e escolhe de novo.

- São **~10 gerações por decisão** (uma geração gasta ~200 avaliações) e **~500 decisões por execução** (1.000.000 de avaliações, ~5.000 gerações).
- **Teste de sensibilidade:** rodar também com **8.000 avaliações** (~40 gerações, ~125 decisões), o valor do RL-DAS para o mesmo orçamento. Se 8.000 ganhar, a decisão é revista.

**Em avaliações, e não em gerações:** o Block Swap e o BlockCopy não avaliam o filho idêntico à base (problema 10 de [problemas_conhecidos.md](../problemas_conhecidos.md)). Por isso, o número de avaliações por geração depende do par escolhido. Com o intervalo medido em gerações, cada ação gastaria um orçamento diferente. O RL-DAS também define o intervalo em avaliações.

### O que é o intervalo

Com 2.000 avaliações:

1. O agente escolhe um par, por exemplo `blockswap` + `worst`.
2. O MOEA/D usa esse par por ~10 gerações.
3. O agente recebe como recompensa o quanto o HV subiu nesse intervalo e escolhe o próximo par.

Decidir em toda geração não funciona no fim da busca: o HV quase não sobe numa geração só, e a recompensa sai zero em ~40% das vezes.

### Teste

**Montagem:** execuções com `onepoint` + `random` (2 em A e 2 em 240, 1.000.000 de avaliações). Em 11 pontos da execução (10 mil, 50 mil, 100 mil, 200 mil, ..., 900 mil avaliações), o processo é duplicado por `fork`. Cada cópia aplica um dos 9 pares por 50 gerações, partindo exatamente do mesmo estado, com 2 repetições por par e sementes diferentes (396 janelas no total). O HV do arquivo foi registrado após 1, 2, 5, 10, 25 e 50 gerações, com normalização fixa por instância.

**Medidas, para cada K:**

- **% de zeros:** janelas com ΔHV = 0.
- **Confiabilidade:** concordância (τ de Kendall) entre as duas repetições na ordem dos 9 pares pelo ΔHV da janela. 0 é ordem aleatória, 1 é ordem idêntica.
- **Viés:** τ entre a ordem de uma janela de K gerações e a ordem após 50 gerações na repetição independente.

**Resultado:**

| K (gerações) | Avaliações por decisão | Decisões por execução | % de zeros, fim da busca (A / 240) | Confiabilidade, meio (A / 240) | Confiabilidade, fim (A / 240) |
|---|---|---|---|---|---|
| 1 | 200 | 5.000 | 42% / 44% | 0,04 / 0,17 | 0,11 / 0,09 |
| 5 | 1.000 | 1.000 | 13% / 16% | 0,09 / 0,31 | 0,13 / 0,23 |
| **10** | **2.000** | **500** | **7% / 7%** | **0,19 / 0,33** | **0,17 / 0,19** |
| 25 | 5.000 | 200 | 1% / 3% | 0,21 / 0,40 | 0,16 / 0,33 |
| 50 | 10.000 | 100 | 1% / 1% | 0,28 / 0,42 | 0,20 / 0,42 |

Meio = 100 mil a 400 mil avaliações; fim = 500 mil a 900 mil.

**Leitura:**

1. **Com intervalo curto, a recompensa é quase sempre zero no fim.** Com K = 1, ~40% das recompensas são zero; a partir de K = 10, menos de 10%.
2. **A confiabilidade cresce com o K, mas devagar.** De K = 10 para K = 50, ela sobe pouco, e o número de decisões cai para um quinto.
3. **A janela curta não tem viés, só ruído.** Em todos os K, o τ contra o resultado de 50 gerações é praticamente igual à confiabilidade. A janela curta não aponta para o par errado; o ruído é compensado pela média sobre muitas decisões.

### Por que 2.000, e não 8.000 como no RL-DAS

O RL-DAS usou 8.000 avaliações para 1.000.000 (20D) e recomenda o intervalo entre MaxFEs/200 e MaxFEs/10. Os motivos que eles dão para evitar intervalos pequenos não se aplicam aqui. Segundo o artigo, decidir em toda geração foi ruim por *"too frequent switching and a large number of feature samplings (which consume a lot of additional evaluations)"*.

| No RL-DAS | No nosso caso |
|---|---|
| As features de paisagem gastam avaliações a cada decisão | As features (D2 e estado) usam só arquivo e população: custo zero em avaliações |
| Troca de algoritmo inteiro (variantes de DE), com restauração de contexto | Troca só o operador; população, arquivo e $z^*$ continuam os mesmos |
| Treino *offline* em muitas execuções: 125 decisões por execução bastam | Aprendizado **dentro de uma execução**, que é o foco do artigo (*cold-start*) |

Além disso:

- O estudo de sensibilidade do RL-DAS foi feito **só em 10D** (200 mil avaliações; o melhor foi 2.500, intervalos maiores pioraram *"gently"*). Os 8.000 para 1.000.000 não foram testados.
- **Com 8.000, o agente tabular não aprende:** com 9 estados × 9 ações = 81 células e ~125 decisões, seriam ~1,5 visita por célula. Com 2.000 são ~6. O tabular é a parte do Dual-Agent que trata o *cold-start*.
- O ganho de confiabilidade de 2.000 para 5.000–10.000 avaliações foi pequeno (tabela acima).

### Precedentes na literatura

| Trabalho | Orçamento | Intervalo | Avaliações por decisão | Decisões por execução |
|---|---|---|---|---|
| Guo et al. (2024), RL-DAS | 200.000 (10D) / 1.000.000 (20D) | 2.500 / 8.000 avaliações | 2.500 / 8.000 | 80 / 125 |
| Ming et al. (2025) | 200.000–300.000, N = 100 | 5 gerações (`step`, para o *"reward delay issue"*) | ~500 | ~400–600 |
| Tsai e Chiang (2026) | 200N–500N, N = 126 | 1 geração | 126 | 200–500 |
| Tian et al. (2024) | 10.000–30.000, N = 100 | 1 geração | 100 | 100–300 |
| Guo et al. (2025), RLDE-AFL | 20.000, N = 100 | 1 geração | 100 | 200 |
| Zong et al. (2025) | 10.000, N = 100 | 1 geração | 100 | 100 |
| **Nosso** | **1.000.000** | **2.000 avaliações** | **2.000** | **~500** |

A faixa da literatura é de **100 a 600 decisões por execução**, e as 500 decisões da D3 estão dentro dela. O Ming 2025 é o precedente mais próximo: mantém a ação por várias gerações para que o efeito apareça na recompensa. O RL-DAS é o único com orçamento igual ao nosso, e as diferenças estão na tabela anterior.

### Riscos e limitações

- **Recompensa ruidosa em qualquer intervalo.** Mesmo com 50 gerações, duas repetições concordam pouco na ordem dos 9 pares (τ ≤ 0,5). Muitos pares têm efeito parecido no curto prazo, e o agente vai precisar de muitas decisões para separá-los. Reduzir o conjunto de ações (por exemplo, tirar o BlockCopy, ver D1) ajudaria.
- **Com 2.000, a DQN pode ficar mais instável** do que com 8.000. O teste de sensibilidade responde isso.
- **Limites do teste:** 2 execuções por instância, só A e 240, sempre a partir da trajetória do `onepoint` + `random`, cenário de vento padrão.

---

## D4. Espaço de estados: 5 dimensões

### Decisão

A cada decisão (D3), o agente recebe um vetor com **5 valores**, todos na faixa [0, 1]:

| # | Bloco | Feature | Fórmula | Parâmetros |
|---|---|---|---|---|
| 1 | Progresso | Consumo do orçamento | $FE / FE_{max}$ | — |
| 2 | Progresso | Estagnação | $\min(v / T_s, 1)$ | $\varepsilon = 5 \times 10^{-5}$ (relativo, com a normalização da D5), $T_s = 20$ decisões |
| 3 | Objetivos | Ganho de HV da última janela, em escala log | $(\log_{10}\max(\Delta HV, 10^{-8}) + 8) / 7$, cortado em [0, 1] | Piso $10^{-8}$, faixa $[10^{-8}, 10^{-1}]$ |
| 4 | Objetivos | Spacing do arquivo | $c/(1+c)$, com $c$ = Spacing de Schott (L1) dividido pela distância média ao vizinho mais próximo, objetivos normalizados pela D5 | Fórmula na [D21](#d21-fórmula-do-spacing-feature-4) |
| 5 | Operadores | **Taxa de entrada no arquivo** (substitui a diversidade geográfica, D22) | Fração das avaliações da janela que entraram no arquivo Pareto | — |

As features 1 a 4 olham para a busca e para a **frente** (objetivos). A feature 5 é a única que olha para os **layouts** (espaço de decisão). Nenhuma gasta avaliação: todas usam só o arquivo Pareto e a população.

O rascunho original está em [Espaço de Estados](Espaço%20de%20Estados%20427fd11a8083805f96f2f12f02f662d0.md).

### Feature 1: consumo do orçamento, $FE/FE_{max}$

- **Como:** `countRevalue / 1.000.000`.
- **Para que serve:** informa se a busca está no início ou no fim, para que o agente aprenda uma política que muda com o tempo (por exemplo, explorar no começo e refinar no fim). Substitui o fator de decaimento da recompensa, descartado na D2.
- **Precedentes:**
  - **Guo et al. (2024), RL-DAS:** FEs/MaxFEs como feature de estado.
  - **Guo et al. (2025), RLDE-AFL:** $s_{time} = t/T$, com uma camada própria na rede. ([guo_2025.pdf](papers/guo_2025.pdf))
  - **Zong et al. (2025):** $t/T_{max}$ (feature 3 da Tabela I). ([Mengjie_zong_2025.pdf](papers/Mengjie_zong_2025.pdf))
  - **Sharma et al. (2019):** orçamento restante $(FE_{max} - t)/FE_{max}$ (feature 4). ([mudita_sharma_2019.pdf](papers/mudita_sharma_2019.pdf))

### Feature 2: estagnação, $\min(v/T_s, 1)$

- **Como:**
  1. A cada decisão, calcula o ganho relativo da janela, $\Delta HV / HV$.
  2. Se $\Delta HV / HV < \varepsilon = 5 \times 10^{-5}$ (a janela melhorou o HV em menos de 0,005%), soma 1 ao contador $v$. Um ΔHV negativo, que ocorre quando o grid do arquivo descarta soluções, também conta.
  3. Se passar do limiar, $v$ volta a zero.
  4. A feature é $\min(v/20, 1)$: 0 = melhorou agora; 0,5 = parado há 10 decisões; 1 = parado há 20 decisões ou mais (~40 mil avaliações, 4% do orçamento).
- **Para que serve:** avisa que a busca travou, o que pede uma troca de estratégia. O log ΔHV (feature 3) diz *quanto* subiu agora; a estagnação diz *há quanto tempo* não sobe.
- **Origem de $T_s = 20$:** **Yousif et al. (2026)** usam um contador de iterações seguidas em que o melhor global não melhora e detectam estagnação quando ele passa de **20 iterações**. Adaptação nossa: lá o 20 dispara a reinicialização de 20% da população; aqui é o ponto em que a feature satura em 1, e a "iteração" é uma decisão do agente. ([yousif_2026.pdf](papers/yousif_2026.pdf))
- **Origem de $\varepsilon = 5 \times 10^{-5}$: teste nosso, em duas etapas.** A literatura usa $\varepsilon = 0$ (qualquer melhora conta), porque mede o melhor valor de um problema mono-objetivo. Aqui o HV do arquivo quase sempre sobe um pouco: com $\varepsilon = 0$, o contador quase nunca sairia de zero.

  **Etapa 1, escolha do comportamento.** Nas janelas de 2.000 avaliações do teste da D3, com o HV normalizado pelos extremos observados nas frentes, a fração de janelas que contariam como paradas foi (A / 240):

  | Fase | ε = 0 | ε = 10⁻⁵ | **ε = 10⁻⁴** | ε = 10⁻³ |
  |---|---|---|---|---|
  | Início (10–50 mil) | 0% / 0% | 0% / 0% | **0% / 0%** | 0–28% / 0–6% |
  | Meio (100–400 mil) | 0–3% / 0–3% | 0–8% / 0–19% | **17–75% / 3–36%** | 69–89% / 17–92% |
  | Fim (500–900 mil) | 0–19% / 0–14% | 28–58% / 11–36% | **75–92% / 33–78%** | 86–100% / 86–100% |

  Nessa escala, só $10^{-4}$ separa as fases: zero no início, crescente no meio, alto no fim. Esse é o comportamento desejado.

  **Etapa 2, recalibração com os limites da D5.** Com a régua da D5, mais larga, os ganhos de HV de uma janela ficam 2 a 3 vezes menores (a mediana de $\log_{10}\Delta HV$ desce de 0,1 a 0,5), e o mesmo $10^{-4}$ passaria a acusar estagnação mais cedo. O teste foi refeito (mesma montagem, novas execuções) e os ΔHV recalculados com os limites da D5:

  | ε (limites da D5) | Início | Meio | Fim |
  |---|---|---|---|
  | 3 × 10⁻⁵ | 0% / 0% | 19–67% / 0–25% | 61–89% / 28–56% |
  | **5 × 10⁻⁵** | **0–6% / 0%** | **22–75% / 3–36%** | **75–92% / 39–64%** |
  | 10⁻⁴ | 0–11% / 0% | 42–92% / 6–42% | 81–94% / 47–75% |
  | *Referência: 10⁻⁴ na escala da etapa 1 (teste refeito)* | *0–6% / 0%* | *22–83% / 3–36%* | *69–89% / 39–69%* |

  Com os limites da D5, $5 \times 10^{-5}$ reproduz o comportamento escolhido na etapa 1. O ε é relativo ($\Delta HV/HV$), como o ΔHV relativo de Tian 2024 e de Zong (feature 9), mas isso **não** o torna independente da normalização: alargar a régua encolhe o ΔHV mais do que o HV. Por isso ele foi recalibrado, e precisa ser revisto se a normalização mudar.
- **Outros precedentes de estagnação no estado:**
  - **Zong et al. (2025):** $\upsilon/T_{max}$, gerações de estagnação (feature 4).
  - **Sharma et al. (2019):** avaliações desde a última melhora do melhor valor, divididas por $FE_{max}$ (feature 6).

### Feature 3: ganho de HV da última janela, em escala log

- **Como:** o mesmo ΔHV da recompensa (D2), com a mesma normalização fixa, transformado para o estado:
  1. piso: valores abaixo de $10^{-8}$ (inclusive zero e negativos) viram $10^{-8}$;
  2. log: $\log_{10}$;
  3. escala: a faixa $[-8, -1]$ vira [0, 1], com corte nas pontas.
- **Para que serve:** mostra se o par atual está rendendo e qual é a tendência de convergência.
- **Por que log:** o ΔHV de uma janela cai de ~$10^{-2}$ no início para ~$10^{-5}$–$10^{-7}$ no fim. Sem log, a rede vê "praticamente zero" em quase toda a execução e não distingue uma janela boa de uma ruim no fim, que é quando a escolha fica difícil. Exemplo: no fim, um par bom (ΔHV = 0,00004) e um ruim (0,000005) viram 0,004 e 0,0005 na escala linear, mas 0,60 e 0,45 na escala log. Nas janelas do teste da D3, escaladas para [0, 1], a variação entre janelas dentro de cada fase foi:

  | Forma | Início | Meio | Fim |
  |---|---|---|---|
  | ΔHV bruto | 0,29 | 0,03 | **0,004** |
  | ΔHV / HV (Tian, Zong) | 0,19 | 0,02 | **0,002** |
  | **log₁₀(ΔHV)** | 0,05 | **0,16** | **0,17** |

  Dividir pelo HV não resolve, porque o HV fica perto de 1.
- **Só no estado:** a recompensa continua sendo o ΔHV linear (D2), cuja soma é o HV final.
- **Precedentes:**
  - **Zong et al. (2025):** ganho relativo de HV entre gerações como feature (feature 9).
  - **Tian et al. (2024):** o mesmo ganho relativo, usado como recompensa. ([ye_tian_2024.pdf](papers/ye_tian_2024.pdf))
  - **Tsai e Chiang (2026):** incluir a variação das métricas nas últimas gerações melhorou o estado; todas as variantes com estado superaram a sem estado. ([cheng_je_tsai_AND_tsung_che_chiang.pdf](papers/cheng_je_tsai_AND_tsung_che_chiang.pdf))
  - **Escala log:** **Guo et al. (2025)** representam os valores dos objetivos por mantissa e expoente ($y = \varpi \times 10^e$) porque a escala varia muito entre problemas, o que é, na prática, uma escala logarítmica. ([guo_2025.pdf](papers/guo_2025.pdf))

### Feature 4: Spacing do arquivo

> Fórmula definida na [D21](#d21-fórmula-do-spacing-feature-4).

- **Como:** desvio padrão das distâncias de cada solução do arquivo à vizinha mais próxima, com custo e potência normalizados pelos mesmos limites fixos da recompensa. 0 = perfeitamente uniforme.
- **Para que serve:** mostra se a frente tem buracos ou aglomerados.
- **Precedentes:**
  - **Xue et al. (2025), QLMOEA/D-AWA:** o estado do Q-learning no MOEA/D vem das razões $Sp_t/Sp_{t-1}$ e $Pd_t/Pd_{t-1}$. ([fei_xue_2024.pdf](papers/fei_xue_2024.pdf))
  - **Xue et al. (2024), QLMOEA/D-AOS:** Spacing e PD no MOEA/D com Q-learning para seleção de operadores.
  - **Zong et al. (2025):** distância média ao vizinho mais próximo no espaço dos objetivos (feature 7).
  - **Tsai e Chiang (2026):** Spacing é uma das 5 métricas candidatas a estado.
- **Atenção:** quando o arquivo enche (300 soluções), o grid adaptativo já espalha as soluções, e o Spacing pode ficar quase constante. Só aparece rodando.

### Feature 5: diversidade geográfica dos layouts

> **Substituída na [D22](#d22-revisão-do-estado-sai-a-diversidade-entra-a-taxa-de-entrada-no-arquivo)** pela taxa de entrada no arquivo: medida em execuções completas, a diversidade desaba nas primeiras 50 mil avaliações e fica constante depois, sem distinguir os pares.

- **Como:** para dois layouts $a$ e $b$, a distância de $a$ para $b$ é a média, sobre as turbinas de $a$, da distância até a turbina mais próxima de $b$ na mesma zona. A distância entre os dois é a média das duas direções. A feature é a média sobre os 4.950 pares da população (100 soluções), dividida pela diagonal do retângulo das fundações da zona para ficar em [0, 1].
- **Para que serve:** é a única feature do espaço de decisão. Com a população concentrada, o crossover entre pais quase iguais gera cópias (24–48% dos filhos já saem idênticos a um pai, ver [discussao_reuniao.md](../discussao_reuniao.md)), e um par mais disruptivo (`random`, `worst`) faz mais sentido.
- **Por que a versão geográfica, e não a de Hamming (mesma fundação ou não):** a de Hamming não sabe a que distância a turbina foi parar. Uma turbina movida para a fundação vizinha (160 m) conta igual a uma movida para o outro lado da zona (10 km). No WFLOP, a posição física determina o efeito esteira. As duas medem a mesma coisa, então só uma entra.
- **Custo:** uma vez por decisão. Na instância A, ~6 milhões de distâncias por decisão, alguns segundos na execução inteira. Na 240, com mais turbinas, deve ficar abaixo de 10% do tempo; se pesar, calcula-se sobre uma amostra de pares.
- **Precedentes:**
  - **Yousif et al. (2026):** diversidade da população ($D_t$) no espaço de decisão, usada no estado e no peso entre o agente tabular e a DQN. ([yousif_2026.pdf](papers/yousif_2026.pdf))
  - **Yin e Xiang (2024), AdaW-DDQN:** distância euclidiana média da população no espaço de decisão como parte do estado. ([shihong_yin_AND_zhengrong_xiang.pdf](papers/shihong_yin_AND_zhengrong_xiang.pdf))
- **Status:** entra no estado. Se a ablação por blocos for feita, a variante "sem o bloco Decisão" é o teste dela, sem execução extra.

### O que saiu, e por quê

| Feature | Origem | Motivo |
|---|---|---|
| $\lambda_{i1}$ do subproblema | Proposta para a opção B | Com a opção A (D1), o par vale para todos os subproblemas |
| Taxa de sucesso de cada operador (6 valores) | Rascunho; Sharma 2019, RL-DAS | (1) Mede a coisa errada: na D1, a taxa de sucesso apontou o pior par (`movement`) como o melhor. (2) É redundante: a Q-network já aprende o valor de cada par pela recompensa. (3) Fica velha: com a opção A, só 2 dos 6 valores se atualizam por janela. (4) Crédito indefinido quando crossover e mutação são aplicados no mesmo filho. Os trabalhos de MOEA com DRL mais próximos (Tian 2024, Tsai 2026, Ming 2024 e 2025, Zong 2025) não usam histórico de operadores |
| mFDC | Rascunho; RL-DAS | Hamming não enxerga geografia; no MOEA/D a população é espalhada pela frente de propósito; a versão multiobjetivo não tem precedente |
| ΔD_H da elite | Rascunho; RL-DAS | "Top 10%" não tem definição clara com dois objetivos |
| Entropia do grid ($H_{grid}$) | Rascunho | Mesma informação da diversidade de Hamming: $\bar D_H = \frac{2N}{N-1}\sum_j p_j(1-p_j)$ usa as mesmas frações $p_j$ |

### Candidatas avaliadas e descartadas

| Candidata | Precedente | Por que não entra |
|---|---|---|
| Amplitude da frente (cobertura dos extremos) | Zong (feature 8), Tsai (Spread), Ming 2025 ($d$) | Em 2 objetivos, os extremos já entram no HV, que guia a recompensa; o Spacing cobre a uniformidade |
| Fração da população no arquivo ($r_{nd}$) | Zong (feature 6) | Informação de convergência, já dada pelo log ΔHV e pela estagnação |
| Tendência do ΔHV nas últimas 5 decisões | Tsai (mdf/stddf em $T_{state} = 5$), Zong (janelas de 5) | Útil porque a recompensa é ruidosa (D3), mas a estagnação já acumula as janelas recentes. **É a primeira candidata a entrar** se a ablação mostrar falta de informação |

### Cobertura das categorias da literatura

| Categoria | Na literatura | No nosso estado |
|---|---|---|
| Tempo / orçamento | RL-DAS, Guo 2025, Zong, Sharma | Feature 1 |
| Estagnação | Yousif, Zong, Sharma | Feature 2 |
| Convergência | Ming 2024 (con), Tsai (distância ao ideal), Zong (HV), Shao 2024/2026, Hu 2023 | Feature 3 (velocidade de convergência) |
| Distribuição da frente | Xue, Zong, Tsai | Feature 4 |
| Diversidade no espaço de decisão | Yousif, Yin | Feature 5 |
| Viabilidade | Ming, Shao, Hu | Não se aplica: as soluções são sempre viáveis (ver [wflop.md](../wflop.md#4-invariantes-de-viabilidade)) |
| Histórico de operadores | Sharma, RL-DAS | Retirado (acima) |

**Tamanho:** 5 dimensões, dentro da faixa da literatura. Tsai usa 2, Yousif e Ming 2024 usam 3, Tian 2024 usa 8 (com 2 objetivos), Zong 23 e Sharma 99. O Guo 2025 observa que os 99 do Sharma deixam o algoritmo lento.

### Ablação do estado (secundária)

Por blocos, como no RL-DAS: "sem o bloco Decisão" (sem a feature 5) e, opcionalmente, "com histórico de operadores", para mostrar se ele fazia falta. A ablação central do artigo continua sendo a do *cold-start*.

### Pendências

- **Estado do agente tabular:** decidido na [D10](#d10-estados-do-agente-tabular-melhora--diversidade-9-estados). A proposta original (estágio do orçamento × tendência do ΔHV) foi trocada por melhora × diversidade, como no Yousif 2026.
- **Calibração:** ε e $T_s$ foram escolhidos com pares fixos e janelas independentes, e o teste não mede sequências de janelas seguidas. Conferir nas primeiras execuções com o agente.
- **Limites da normalização:** definidos na [D5](#d5-normalização-dos-objetivos-limites-exatos-pela-instância). O ε foi recalibrado para eles ($5 \times 10^{-5}$, feature 2). A faixa $[10^{-8}, 10^{-1}]$ da feature 3 foi conferida e mantida: com os limites da D5, os valores vão do piso ($10^{-8}$) até ~$10^{-1,8}$ (maior ganho, no início), e a variação entre janelas dentro de cada fase fica entre 0,06 e 0,23, igual à da normalização anterior. A ponta entre $10^{-1,8}$ e $10^{-1}$ fica sem uso em A e 240 e serve de margem para instâncias com ganhos maiores no início.

---

## D5. Normalização dos objetivos: limites exatos pela instância

### Por que normalizar

O MOEA/D atual não precisa de normalização, exceto no Tchebycheff (problema 2 de [problemas_conhecidos.md](../problemas_conhecidos.md)): a dominância, usada no arquivo, não depende de escala, e o grid do arquivo tem a sua própria normalização interna, com limites que mudam ao longo da execução e servem só para escolher a solução descartada ([BoundedParetoSet.cpp](../../src/moead/src/adaptive_grid/BoundedParetoSet.cpp)). O código também não calcula HV.

O **agente** precisa de normalização, porque usa números que dependem da escala:

| Onde | Problema sem normalizar |
|---|---|
| Recompensa (ΔHV, D2) | O HV é uma área em "reais × kW". O mesmo progresso daria recompensas de tamanhos diferentes em instâncias diferentes |
| Spacing (feature 4, D4) | Distância entre soluções: as diferenças de custo (milhões) apagariam as de potência (milhares) |
| ε e faixa do log (D4) | Números fixos, que só fazem sentido com o HV sempre na mesma escala |

### Decisão

Cada objetivo é convertido para [0, 1] com $(\text{valor} - \text{mínimo}) / (\text{máximo} - \text{mínimo})$, usando **limites exatos calculados a partir dos arquivos da instância**, uma vez, antes da busca:

| | Mínimo | Máximo |
|---|---|---|
| **Custo** | Soma das $N_{turb}(z)$ fundações mais baratas de cada zona $z$ (o layout mais barato possível) | Soma das $N_{turb}(z)$ fundações mais caras de cada zona (o layout mais caro possível) |
| **Potência** | 0 | Todas as turbinas, móveis e fixas, produzindo sem esteira: $0{,}6127 \cdot U^3 \cdot (n \cdot P_{móvel} + F \cdot P_{fixa})$ |

- Custo é minimizado e potência é maximizada; na escala normalizada, a potência entra como $1 - p_{norm}$ para o HV.
- **Ponto de referência do HV: (1, 1)** na escala normalizada. Como os limites são exatos, toda solução viável fica dentro do quadrado, e o HV fica em [0, 1].
- Os limites ficam fixos durante toda a execução (D2), e o mesmo cálculo vale para recompensa, estado e avaliação final.
- $P_{móvel}$ e $P_{fixa}$ são os valores que o próprio código lê das curvas das turbinas para o vento da execução (`power` e `powerFxd` em [instance_info.cpp](../../src/moead/instance_info.cpp)).

### Teste

Os limites foram comparados com as frentes finais das 45 execuções do teste da D1 (9 pares × 5 execuções por instância, 1.000.000 de avaliações, 10 m/s e 30°):

| Limite | A | 240 |
|---|---|---|
| Custo mínimo | 50.571.871, **igual** ao mínimo das frentes | 151.415.741, **igual** ao mínimo das frentes |
| Custo máximo | 110.840.523 (frentes até 88.831.775) | 222.177.122 (frentes até 193.027.474) |
| Potência máxima sem esteira | 496.901 (frentes até 463.649) | 663.944 (frentes até 655.891) |
| Potência mínima = 0 | Frentes a partir de 216.794 | Frentes a partir de 88.886 |
| **Faixa ocupada pela frente na escala** | Custo 0–63%; potência 44–93% | Custo 0–59%; potência 13–99% |

Nenhuma solução sai da faixa, e a frente ocupa uma parte grande da escala nos dois objetivos, sem ficar comprimida num canto.

### Alternativas descartadas

| Alternativa | Problema |
|---|---|
| Ideal e nadir do arquivo, atualizados a cada geração (sugestão original do problema 2) | Os limites mudam durante a execução: HV(t) e HV(t−1) ficam em escalas diferentes e a soma das recompensas deixa de ser o HV final (D2) |
| Limites da população inicial | As soluções boas saem da faixa. A potência mínima da população inicial ficou **acima** da potência das soluções mais baratas da frente final: com ela, a frente iria a −16% (A) e −31% (240) da escala |
| Extremos de execuções de referência | Não existem para uma instância nova, e acoplariam a escala a resultados anteriores |

### Pendências

- **Recalibração de ε e da faixa do log (D4): feita.** Com estes limites, o ε passou de $10^{-4}$ para $5 \times 10^{-5}$, e a faixa $[10^{-8}, 10^{-1}]$ foi mantida (detalhes na feature 2 e nas pendências da D4). $T_s = 20$ não depende da normalização.
- **Avaliação final do artigo:** resolvida na [D6](#d6-hv-reportado-no-artigo-limites-da-instância-d5).
- O texto do problema 2 em [problemas_conhecidos.md](../problemas_conhecidos.md), que recomendava normalizar "pelos pontos ideal e nadir do arquivo", foi atualizado para apontar para esta decisão.

---

## D6. HV reportado no artigo: limites da instância (D5)

### Decisão

*Revista em 2026-12-10.* Todos os HVs do artigo usam os **limites exatos da instância** da [D5](#d5-normalização-dos-objetivos-limites-exatos-pela-instância), com ponto de referência (1, 1):

- **métrica principal:** área sob a curva do HV até 30% do orçamento, ou seja, a média das medições do HV do arquivo, uma a cada decisão, até 300 mil avaliações;
- **HV em pontos fixos** (as paradas da tabela 2 da [D23](#d23-resultados-e-análise-estatística), de 25 mil a 1 milhão de avaliações), que é a medição do `decisions.csv` nesses pontos.

É o mesmo limite da recompensa e do estado do agente, então o artigo usa uma régua só. Os arquivos de frente salvos nos snapshots deixam de ser necessários para o HV.

### Decisão anterior e por que mudou

A versão anterior reportava o **HV usual**, como no artigo do CEC 2026: juntar as frentes finais de todas as configurações de cada instância, normalizar pelos extremos delas e calcular o HV com ponto de referência 1,1.

1. **O vento muda de execução para execução (D20).** A potência cresce com v³, então os extremos da instância misturam cenários, e as execuções de vento fraco ficam com HV baixo por causa do vento. No piloto da fase 5 (instância A), o desvio do HV usual chegou a ±0,33. No pipeline do CEC (instância 0, MOEA/D), a execução 19 tem HV de 0,076, contra 0,56 a 1,05 nas outras. Isso não favorece nenhum algoritmo, porque todos usaram os mesmos ventos, mas aumenta a variação e tira poder dos testes.
2. **Normalizar por execução** (extremos das configurações na mesma execução) resolve o vento, mas a régua passa a depender de quais configurações entram na comparação, e só existe depois que todas rodaram.
3. **Os limites da D5 já se ajustam ao vento**, não dependem das configurações comparadas e estão disponíveis durante a execução.
4. **A conclusão não muda.** Instância A, 20 execuções, vitórias da primeira configuração:

| Comparação | HV com 300 mil: por execução → D5 | HV com 1 milhão: por execução → D5 |
|---|---|---|
| DQN sem mitigação × sem agente | 19/20 → 18/20 | 19/20 → 19/20 |
| Dual-Agent (recompensa por posto) × Dual-Agent (original) | 15/20 → 15/20 (p = 0,02) | 14/20 → 14/20 |
| Dual-Agent × aquecimento 5% | 13/20 → 13/20 | 9/20 → 11/20 |
| Aquecimento 5% × DQN sem mitigação | 10/20 → 11/20 | 8/20 → 8/20 |

Nenhuma comparação muda de significativa para não significativa, nem o contrário.

### Verificação dos limites

- **Custo:** soma das fundações mais baratas de cada zona até a soma das mais caras. São limites exatos e alcançáveis, porque o custo é só a soma das fundações ocupadas e cada zona tem um número fixo de turbinas.
- **Potência:** de 0 até 0,6127 × v³ × (soma dos coeficientes das turbinas móveis e fixas), que é a potência de todas as turbinas sem wake. A potência de cada turbina é 0,6127 × coeficiente × v³ com coeficiente fixo, e o wake só reduz o vento, então nenhuma solução passa desse valor (nas turbinas fixas, ver o problema 11 de [problemas_conhecidos.md](../problemas_conhecidos.md)).
- **Conferido:** as 112.033 soluções das frentes da instância A (todas as configurações, 20 execuções, snapshots de 50 mil, 300 mil e 1 milhão) ficam dentro da caixa, com custo normalizado de 0 a 0,63 e potência de 26% a 99,8% do máximo. Nas frentes finais de A, 344 e 240 (180 execuções, 51.547 soluções), nenhuma sai da caixa.
- **Sentido dos objetivos:** o HV do C++ trata a potência como "maior é melhor" (`y = (potência máxima − potência) / potência máxima`, menor é melhor). Recalculado em Python como maximização direta (fração do custo economizado × fração da potência máxima, referência (0, 0)), bate com o do C++ até 4 × 10⁻⁶ nas mesmas 180 execuções. O verificador em Python precisa ler a curva da turbina como o C++ (problema 5 de [problemas_conhecidos.md](../problemas_conhecidos.md)).

### Custo da escolha

A caixa é folgada: nenhuma solução fica abaixo de 26% da potência máxima nem acima de 0,63 do custo. Por isso os HVs ficam perto de 0,87–0,90 e as diferenças absolutas parecem pequenas (+0,001 a +0,003). As comparações se apoiam nos testes pareados, que não dependem da escala. A régua não é a usual da área, então o artigo precisa descrevê-la, e o HV usual por execução pode ir num apêndice como verificação de robustez.

### Referências do procedimento

- **Ponto de referência (1, 1) em objetivos normalizados:** Yin e Xiang (2024). ([shihong_yin_AND_zhengrong_xiang.pdf](papers/shihong_yin_AND_zhengrong_xiang.pdf))
- **Ponto de referência no nadir ou um pouco pior:** *"a slightly worse point than the nadir point is usually used for hypervolume calculation in the EMO community"* (Ishibuchi et al., 2018, resumo; Ishibuchi et al., 2017, resumo). Aqui o canto (1, 1) é o pior ponto teórico (layout mais caro, potência zero), que nenhuma solução viável alcança. Lidos só os resumos, pelo Consensus.
- **Desempenho ao longo do tempo:** avaliar algoritmos pela qualidade ao longo da execução, e não só no fim, é o comportamento *anytime* (López-Ibáñez e Stützle, *Automatically improving the anytime behaviour of optimisation algorithms*, European Journal of Operational Research, 2014). Não conferido no texto completo.

---

## D7. Modelo de RL: Double DQN

> **Revista na [D24](#d24-revisão-depois-do-piloto-da-fase-5):** a escala da recompensa (× 100, item 10 dos hiperparâmetros) foi substituída pela recompensa por posto.

### Decisão

A parte profunda do Dual-Agent é um **Double DQN**: o DQN do Yousif et al. (2026), com o alvo calculado como no Double DQN (a rede online escolhe a ação do próximo estado e a rede alvo avalia essa ação). Entrada: as 5 features da D4. Saída: 9 valores Q, um por par (3 crossovers × 3 mutações).

### Hiperparâmetros

Os valores vêm da literatura, sem ajuste fino próprio. Tsai e Chiang (2026) mostram que, num cenário como o nosso, faixas largas de lr, γ, batch, tamanho da rede e atualização da rede alvo dão desempenho estatisticamente igual (Tabela 4 do artigo), o que justifica usar os valores publicados.

| # | Hiperparâmetro | Papel no modelo | Influência | Valor | Origem |
|---|---|---|---|---|---|
| 1 | Arquitetura | Tamanho da rede que estima o Q de cada par | Pequena não aprende a relação estado → ação; grande precisa de muitos dados | MLP, 2 camadas ocultas × 64, ReLU, saída linear | Yousif 2026; Tsai 2026 (testou de [4, 4] a [1024, 1024] e usou [64, 64]) |
| 2 | Otimizador e taxa de aprendizado | Tamanho de cada passo de ajuste da rede | Alta: instável; baixa: aprende devagar, o que pesa com ~500 transições | Adam, lr = 0,001 | Yousif 2026; Tsai 2026 testou de 10⁻⁴ a 0,1 |
| 3 | Batch | Transições usadas em cada atualização | Pequeno: atualização ruidosa; grande: mais lento | 32 | Yousif 2026; Tsai 2026 (testou de 8 a 128 e usou 32) |
| 4 | Replay buffer | Memória de transições usada no treino | Pequeno esquece; grande mantém experiências antigas | 10.000 (na prática guarda as ~500 transições da execução, D3) | Yousif 2026 |
| 5 | Início do treino | Quando a rede começa a treinar | Cedo demais treina com pouquíssimos dados | Quando o buffer tiver 32 transições (~32ª decisão) | Yousif 2026: treina quando $\lvert M \rvert \geq m$, com $m$ = batch |
| 6 | Frequência de treino | Atualizações da rede por decisão | Mais atualizações aproveitam os dados, mas podem sobreajustar | 1 por decisão | Yousif 2026: *"updated after every iteration"* |
| 7 | Atualização da rede alvo | De quanto em quanto tempo a rede alvo copia a online | Estabiliza o alvo; rara demais deixa o alvo desatualizado | A cada 10 decisões | Tsai 2026 (testou 10, 50 e 100, sem diferença relevante) |
| 8 | Fator de desconto γ | Peso das recompensas futuras; horizonte efetivo ≈ 1/(1 − γ) decisões | Baixo: míope; alto: aprende mais devagar e sofre mais com ruído | 0,9 (≈ 10 decisões, ≈ 20 mil avaliações) | Tsai 2026 (0,9) e Tian 2024 (0,9), os dois mais próximos do nosso caso. Outros: Zhao 2026 0,95; Xue 2025 0,8; Guo 2025 0,99 |
| 9 | Função de perda | Erro entre o Q previsto e o alvo | — | Erro quadrático (MSE) | Tian 2024 (Eq. 2); Yin 2024 (Eq. 19) |
| 10 | Escala da recompensa | Multiplica o ΔHV antes do treino | O ΔHV fica entre 10⁻² e 10⁻⁶; valores Q muito pequenos atrapalham o treino | × 100 | Zong 2025 multiplica a recompensa por 100; Yousif normaliza as recompensas, sem informar o fator. **O valor exato é nosso** |
| 11 | Exploração (ε) | Probabilidade de escolher um par ao acaso | Muita desperdiça orçamento; pouca deixa de testar pares | **A decidir** | Ligada ao *cold-start* e ao Dual-Agent (pendências) |

Alvo do Double DQN (van Hasselt et al., 2016, seção "Double DQN"): $Y_t^{DoubleDQN} = R_{t+1} + \gamma\, Q\big(S_{t+1}, \arg\max_a Q(S_{t+1}, a; \theta_t); \theta_t^-\big)$, em que a rede online ($\theta_t$) escolhe a ação e a rede alvo ($\theta_t^-$) a avalia. Os autores a descrevem como *"perhaps the minimal possible change to DQN towards Double Q-learning"*, com a rede alvo como cópia periódica da online e custo computacional mínimo. ([van_hasselt_2015.pdf](papers/van_hasselt_2015.pdf))

**Origem dos valores:** 1 a 9 vêm da literatura; 10 tem precedente, mas o número é nosso; 11 está em aberto.

**γ = 0,9 e a D2:** com γ < 1, o agente maximiza o ganho de HV das próximas ~10 decisões, e não o da execução inteira. A propriedade "soma das recompensas = HV final" da D2 vale exatamente só com γ = 1. A escolha de 0,9 se apoia em dois pontos: é o valor dos dois trabalhos mais próximos, e a D2 mostrou que, para o HV, o ganho de curto prazo aponta na mesma direção do resultado final (a ordem dos pares aos 100 mil avaliações já é a ordem final).

### Por que Double DQN

1. **A variante pouco importa num cenário como o nosso.** Tsai e Chiang (2026), o trabalho mais parecido (MOEA, decisão por geração, poucas ações, estado compacto), testaram DQN, Double DQN, Dueling DQN, PER e Noisy DQN: *"The performance of all DRL models is similar. It may be due to the effective state representation and the small number of actions that enable the standard DQN to learn the optimal policy easily."* ([cheng_je_tsai_AND_tsung_che_chiang.pdf](papers/cheng_je_tsai_AND_tsung_che_chiang.pdf))
2. **A nossa recompensa é ruidosa** (D3: τ ≤ 0,5 entre repetições). O DQN padrão calcula o alvo com o máximo dos valores Q estimados, e com estimativas ruidosas esse máximo superestima o valor. O Double DQN corrige isso só no cálculo do alvo, sem custo extra.
3. **É a menor mudança em relação à base do artigo.** O Yousif usa DQN padrão; no texto do artigo, fica "o DQN do Yousif, com o alvo do Double DQN".
4. **A variante não é a contribuição.** A contribuição é o Dual-Agent para o *cold-start*; uma rede mais simples deixa menos a justificar.

### Alternativas descartadas

| Alternativa | Motivo |
|---|---|
| Só Q-learning tabular | Exige discretizar o estado de forma grosseira. No Dual-Agent, o tabular já é a parte que atua no início da busca |
| LSTM | O estado da D4 já carrega a memória necessária (estagnação, ΔHV da janela). Jeong e Song (2025), citado no rascunho, usam LSTM **supervisionada** (perda de entropia cruzada binária, treino *offline*), e não aprendizado por reforço |
| PPO | *On-policy*: descarta as transições a cada atualização. Com ~500 transições por execução (D3), sobra pouco dado. O RL-DAS (Guo 2024) e o RLDE-AFL (Guo 2025) usam PPO, mas treinam *offline* em muitas instâncias |
| DQN padrão | Superestima o valor com recompensa ruidosa; a correção do Double DQN não custa nada |
| Dueling DQN | Muda a arquitetura da rede; o Tsai mostrou que não traz ganho num cenário como o nosso. O Yin 2024 compara AdaW-DDQN com MOEA/D-DQN, que são algoritmos diferentes, sem isolar o efeito do Dueling |

### Precedentes na literatura

| Variante | Trabalhos |
|---|---|
| DQN padrão | Yousif 2026 (base do Dual-Agent), Ming 2024 e 2025, Tian 2024, Tsai 2026 |
| Double DQN | Sharma 2019 (DE-DDQN) ([mudita_sharma_2019.pdf](papers/mudita_sharma_2019.pdf)), Tahernezhad-Javazm 2024 (R2-RLMOEA) ([Tahernezhad-Javazm.pdf](papers/Tahernezhad-Javazm.pdf)) |
| Dueling DQN | Yin e Xiang 2024 (AdaW-DDQN) ([shihong_yin_AND_zhengrong_xiang.pdf](papers/shihong_yin_AND_zhengrong_xiang.pdf)) |
| PPO | Guo 2024 (RL-DAS) ([guo_2024.pdf](papers/guo_2024.pdf)), Guo 2025 (RLDE-AFL) ([guo_2025.pdf](papers/guo_2025.pdf)) |

A sigla "DDQN" é ambígua: Sharma e Tahernezhad a usam para *Double* DQN, e Yin para *Dueling* DQN.

### Hiperparâmetros da literatura (conferidos nos PDFs)

| Parâmetro | Yousif 2026 (DQN) | Tsai 2026 (DQN) | Zhao 2026 (Q tabular) | Guo 2024, RL-DAS (PPO) | Jeong e Song 2025 (LSTM supervisionada) |
|---|---|---|---|---|---|
| Rede | MLP 2 × 64, ReLU, saída linear | 2 × 64 (testaram de [4, 4] a [1024, 1024]) | — | Não informado no texto | 3 camadas LSTM × 16 unidades |
| Otimizador / lr | Adam, 0,001 | 0,005 (testaram de 10⁻⁴ a 0,1) | α = 0,1 | 10⁻⁵ (ator e crítico) | Adam, 0,001, com redução automática |
| γ | Não informado (só "entre 0 e 1") | 0,9 (testaram 0,1, 0,5 e 0,9) | 0,95 | Não informado no texto | Não se aplica |
| Batch | 32 | 32 (testaram de 8 a 128) | — | 16 instâncias por lote, 200 épocas | 32 sequências de 100 |
| Buffer / dados | Replay de 10.000 | Replay | — | *On-policy* | Treino *offline* (80/20) |
| Rede alvo | Não informado | Atualizada a cada 10 | — | — | — |
| Exploração | ε-greedy com decaimento de ε₀ a ε_min | ε = 1, −0,15 a cada 10% do orçamento, após *warm-up* de 25% em rodízio | ε de 0,9 a 0,1, linear | Política estocástica | Não se aplica |

Correções em relação ao [rascunho](Modelo%20de%20Reinforcement%20Learning%20429fd11a808380dd8b58f75d2e43fd4e.md): o γ = 0,99 atribuído ao Yousif não aparece no artigo; o Zhao informa γ = 0,95 e α = 0,1; os valores do RL-DAS no rascunho (lr = 3 × 10⁻⁴, 2 × 128, buffer de 2.048 a 4.096, batch de 64, entropia de 0,01) não aparecem no artigo, que usa lr = 10⁻⁵ e lotes de 16 instâncias; o Jeong e Song não usa *policy gradient* nem Dirichlet (o Dirichlet é de um baseline que eles comparam).

### Pendências

- **Exploração (ε):** o ε de 0,9 a 0,1 do Zhao, aplicado a ~500 decisões, deixaria cerca de metade das decisões aleatórias, que é o desperdício do *warm-up* aleatório que o artigo critica. O início aleatório da configuração 2 foi decidido na [D8](#d8-início-aleatório-da-configuração-2-30-do-orçamento); a exploração do agente tabular e da DQN continua em aberto (pendências da D8).
- **Escala da recompensa:** conferir nas primeiras execuções se o fator 100 deixa os valores Q numa faixa razoável.
- **Roadmap:** a seção do modelo em [roadmap_cec_drl_operators.md](roadmap_cec_drl_operators.md) fala em *Dueling DDQN* e precisa ser atualizada para Double DQN.

---

## D8. Início aleatório da configuração 2: 30% do orçamento

> **Revista na [D24](#d24-revisão-depois-do-piloto-da-fase-5):** o aquecimento aleatório passa a ser de 5% (configuração 3), e os 30% viram teste de sensibilidade.

### Contexto: o que a tese compara

A pergunta do artigo é se começar com um agente que já decide (o tabular do Dual-Agent) é melhor do que começar decidindo ao acaso ([roadmap](roadmap_cec_drl_operators.md#33-diferença-entre-as-configurações-2-e-3)):

| | Configuração 2: DRL sem mitigação (estado da arte) | Configuração 3: Dual-Agent (proposta) |
|---|---|---|
| Início da busca | Decide **ao acaso** até juntar dados | O **agente tabular** decide desde a geração 0 |
| Depois | A DQN assume | A DQN assume aos poucos |

A única diferença entre as duas tem que ser o início. Por isso o início aleatório da configuração 2 tem que ser **o da literatura**: se for curto ou longo demais por escolha nossa, o baseline deixa de representar o estado da arte, e um revisor pode dizer que ele foi enfraquecido.

### Decisão

- **Configuração 2:** as decisões dos primeiros **30% do orçamento** (300 mil avaliações, as primeiras ~150 das ~500 decisões, D3) são sorteadas uniformemente entre os 9 pares. Depois, a DQN (D7) assume.
- **Teste de sensibilidade:** a configuração 2 também roda com **5%** de início aleatório (50 mil avaliações, ~25 decisões). Se a proposta ganhar também do aquecimento curto, o resultado não depende de um baseline com aquecimento longo.

### Por que 30%

| Trabalho | Início antes da DQN | Tipo |
|---|---|---|
| **Tian et al. (2024)** | **30%** das gerações: *"the parameter λ is set to 30% of the total number of generations"* | **Ações aleatórias** (*"an environmental selection strategy is selected randomly at earlier stages"*), depois DQN ([ye_tian_2024.pdf](papers/ye_tian_2024.pdf)) |
| Tsai e Chiang (2026) | 25% do orçamento ($T_{warmup}$ = 25% FE_max) | **Rodízio** entre as ações (A → B → C → A), depois ε a partir de 1 ([cheng_je_tsai_AND_tsung_che_chiang.pdf](papers/cheng_je_tsai_AND_tsung_che_chiang.pdf)) |
| Ming et al. (2024) | Até o buffer atingir o tamanho mínimo ($r_{sep}$) | **Ações aleatórias**, depois DQN ([ming_2024.pdf](papers/ming_2024.pdf)) |

O Tian é o que corresponde exatamente ao que a configuração 2 representa: ações **aleatórias** no início, DQN num MOEA, decisão por geração. O Tsai usa um valor próximo (25%), mas com rodízio, que é outro tipo de aquecimento. O Ming define o início pelo tamanho do buffer, e não por uma fração do orçamento.

### Pendências

O resto da exploração ainda está em aberto e depende do desenho do Dual-Agent:

- **Agente tabular (configuração 3):** decidido na [D9](#d9-exploração-do-agente-tabular-ε₀--01-linear-até-0).
- **Tabela inicial do agente tabular:** decidida na [D13](#d13-tabela-inicial-do-agente-tabular-par-nunca-usado-tem-prioridade): par nunca usado tem prioridade, com desempate começando pelo par padrão (e não pelo melhor par da D1, o que seria vazamento de informação).
- **DQN, quando decide:** decidida na [D15](#d15-exploração-da-dqn-o-mesmo-ε-do-tabular).
- **Transição tabular → DQN (β(t)):** decidida na [D14](#d14-transição-tabular--dqn-passagem-definitiva-até-30-do-orçamento).

---

## D9. Exploração do agente tabular: ε₀ = 0,1, linear até 0

### Decisão

O agente tabular da configuração 3 usa **ε-greedy com ε₀ = 0,1, caindo linearmente até 0** ao longo da execução:

$$
\varepsilon(t) = \varepsilon_0 \left(1 - \frac{t}{T}\right), \qquad \varepsilon_0 = 0{,}1
$$

com $t$ = decisão atual e $T$ = total de decisões (~500, D3). Em cada decisão, com probabilidade ε o par é sorteado entre os 9; caso contrário, é o de maior valor na tabela.

### O que isso dá no nosso caso

| Decisão | ε | Chance de escolher ao acaso |
|---|---|---|
| 1ª | 0,10 | 10% |
| 250ª | 0,05 | 5% |
| 500ª | 0,00 | nunca |

- Execução inteira: média de 0,05, ou **~25 escolhas ao acaso em 500**.
- Primeiras 150 decisões (o período do início aleatório da configuração 2, D8): ε de 0,10 a 0,07, média de ~0,085, ou **~13 escolhas ao acaso**, contra **150** na configuração 2. Essa diferença é o centro da tese.

### Por que o valor do Yousif

1. **É a base do Dual-Agent.** O Yousif et al. (2026) usa exatamente esse cronograma no seu Q-learning (Eq. 22: *"the initial value of ε0 was set to 0.1"*), o que mantém a proposta fiel ao precedente da arquitetura e evita um valor nosso. ([yousif_2026.pdf](papers/yousif_2026.pdf))
2. **É coerente com a tese.** Pouca exploração significa poucas decisões às cegas, que é o que o agente tabular deve oferecer em comparação ao início aleatório.
3. **Tem outro precedente no MOEA/D.** O Xue et al. (2025) usa ε = 0,1 fixo no Q-learning do QLMOEA/D-AWA. ([fei_xue_2024.pdf](papers/fei_xue_2024.pdf))

O ε de 0,9 a 0,1 do rascunho vem do Zhao et al. (2026), um hiper-heurístico tabular sem agente profundo. Aplicado a ~500 decisões, ele deixaria cerca de metade das decisões ao acaso, que é o desperdício que o artigo critica.

### Risco e como a ablação o controla

Com pouca exploração e a tabela começando com preferência pelo par padrão, o tabular pode quase não experimentar os outros 8 pares, e a configuração 3 viraria, na prática, "MOEA/D padrão no início". A ablação do [roadmap](roadmap_cec_drl_operators.md#41-configurações) separa os efeitos:

- **Configuração 1:** MOEA/D com o par padrão fixo (`onepoint` + `random`) do início ao fim, sem agente.
- **Configuração 3b:** só o agente tabular, sem DQN.

Se a configuração 3 ganhar da 1, o ganho não vem só do par padrão.

---

## D10. Estados do agente tabular: melhora × diversidade, 9 estados

### O que são

O agente tabular guarda uma tabela com uma linha por situação da busca (estado) e uma coluna por par de operadores (ação). Cada célula é a nota (valor Q) do par naquela situação. A cada decisão, ele descobre em que linha está, escolhe o par de maior nota (ou um ao acaso, com probabilidade ε, D9) e, depois da recompensa, atualiza só aquela célula. Como as features da D4 são contínuas, elas são agrupadas em faixas, e cada combinação de faixas é uma linha.

### Decisão

| Dimensão | Feature (D4) | Faixas |
|---|---|---|
| Melhora | Feature 3: $\log_{10}\Delta HV$ escalado para [0, 1] | Baixa [0; 1/3), média [1/3; 2/3), alta [2/3; 1] |
| ~~Diversidade~~ **Estagnação** (D22) | Feature 2: $\min(v/20, 1)$ | Acabou de melhorar ($v = 0$), parado há pouco ($1 \leq v \leq 9$), parado há muito ($v \geq 10$) |

São **9 estados × 9 pares = 81 células**. As colunas são as mesmas 9 ações da DQN (D7).

### Por que melhora × diversidade

- **É o estado do Yousif 2026,** a base do Dual-Agent: *"Each state St = [Dt, It] in the table"*, com diversidade da população e taxa de melhora *"binned into discrete levels"*. ([yousif_2026.pdf](papers/yousif_2026.pdf))
- **O estágio do orçamento, proposto antes na D4, não serve ao tabular:** na configuração 3, o tabular decide principalmente no início, quando o estágio vale sempre "início".
- **O Xue 2025** usa a mesma estrutura de 3 × 3 = 9 estados (variação do Spacing × variação da diversidade) no Q-learning do MOEA/D. ([fei_xue_2024.pdf](papers/fei_xue_2024.pdf))

### Por que 81 células não é grande nem pequeno demais

| Trabalho | Estados × ações | Células | Decisões por execução | Visitas por célula |
|---|---|---|---|---|
| Xue 2025 | 9 × 6 | 54 | ~300 a 1.000 | ~6 a 18 |
| Zhao 2026 | 10 × 8 | 80 | ~1.000 | ~12 |
| Chu e Tian 2025 | 20 × 10 | 200 | — | — |
| **Nosso** | **9 × 9** | **81** | **~500** | **~6** |

No período em que o tabular decide (por exemplo, as primeiras ~150 decisões), seriam menos de 2 visitas por célula se todas as linhas fossem usadas. Mas, no início, a melhora fica quase sempre na faixa "alta" (teste da D3), e só 3 das 9 linhas aparecem: na prática, ~27 células com ~5 visitas cada. As outras linhas passam a ser usadas quando a busca desacelera, o que importa na configuração 3b (só o tabular, a execução inteira). A tabela fica pequena quando há poucos dados e completa depois.

Se o BlockCopy sair do conjunto de ações (D1), a tabela fica com 9 × 6 = 54 células, como a do Xue.

### Pendências

- ~~Medir os limites das faixas de diversidade~~: a diversidade foi trocada pela estagnação (D22), que tem faixas definidas pelo próprio contador.
- **Tabela inicial:** decidida na [D13](#d13-tabela-inicial-do-agente-tabular-par-nunca-usado-tem-prioridade).

---

## D11. Taxa de aprendizado do agente tabular: α = max(1/n, 0,1)

### O que é

O α diz quanto a nota de uma célula muda a cada recompensa nova. Na atualização do Q-learning,

$$
Q(s,a) \leftarrow Q(s,a) + \alpha \left[\, r + \gamma \max_{a'} Q(s',a') - Q(s,a) \,\right],
$$

α = 0,1 move a nota 10% em direção ao alvo, e α = 1 a substitui pelo alvo.

### Decisão

$$
\alpha = \max\!\left(\frac{1}{n(s,a)},\; 0{,}1\right)
$$

com $n(s,a)$ = número de visitas à célula, contando a atual.

| Visita à célula | α | Efeito |
|---|---|---|
| 1ª | 1 | A nota passa a ser o primeiro alvo; o valor inicial sai |
| 2ª | 1/2 | Média dos 2 primeiros alvos |
| 5ª | 1/5 | Média dos 5 |
| 10ª em diante | 0,1 | Valor da literatura |

### Por que não o α = 0,1 fixo

Com α fixo, depois de $k$ visitas a nota ainda carrega $(1-\alpha)^k$ do valor inicial. No período em que o tabular decide, cada célula usada recebe ~5 visitas (D10):

| α fixo | Peso do valor inicial após 5 visitas |
|---|---|
| 0,1 | 59% |
| 0,3 | 17% |
| 0,5 | 3% |

Com 0,1, quando a DQN assumir, as notas do tabular ainda seriam mais valor inicial do que aprendizado, o que esvazia o argumento da tese de que o tabular aprende com poucas amostras. O Xue 2025 e o Zhao 2026 usam 0,1 com mais visitas por célula (~6 a 18) e com o tabular atuando a execução inteira.

Com $1/n$, a nota é a **média dos alvos recebidos**: aprende rápido e não é dominada por uma recompensa ruidosa isolada (D3). O piso de 0,1 mantém o tabular se adaptando depois, porque a busca muda ao longo da execução.

### Origem

- **$1/n$:** média incremental, o método padrão para estimar valores de ação a partir de amostras (Sutton e Barto, 2018, cap. 2). É o mesmo princípio dos bandits de seleção de operadores, como o FRRMAB (Li et al., 2014).
- **Piso de 0,1:** Xue et al. (2025) e Zhao et al. (2026), ambos com α = 0,1 no Q-learning tabular. ([fei_xue_2024.pdf](papers/fei_xue_2024.pdf), [haoyi_zhao.pdf](papers/haoyi_zhao.pdf))
- **A combinação das duas é nossa**, e o artigo deve dizer isso.

### Consequência para a tabela inicial

Com α = 1 na primeira visita, o valor inicial de uma célula desaparece assim que ela é visitada. A tabela inicial passa a importar só para as células **ainda não visitadas**, isto é, para decidir quais pares o agente experimenta antes de ter dados. Isso simplifica a próxima decisão.

---

## D12. Fator de desconto do agente tabular: γ = 0,9

### Decisão

O agente tabular usa **γ = 0,9**, o mesmo da DQN (D7). O horizonte efetivo é de ~10 decisões (~20 mil avaliações).

### Por que o mesmo γ da DQN

- **Os dois agentes aprendem com as mesmas recompensas e transições:** o buffer é compartilhado ([roadmap](roadmap_cec_drl_operators.md), seção 3.2).
- **No Yousif 2026, os dois trocam conhecimento:** as experiências do Q-learning alimentam o buffer da DQN, e a DQN *"distilled DQN knowledge improves the Q-table entries"*. Para que as notas dos dois sejam comparáveis, elas precisam estar na mesma escala, e o γ define essa escala: o valor Q é a soma descontada das recompensas futuras. Com γ diferentes, a mesma situação teria notas em escalas diferentes. ([yousif_2026.pdf](papers/yousif_2026.pdf))

### Origem do valor

- **O Yousif não informa o γ:** o texto diz só *"a number range in [0,1]"*, e a tabela de sensibilidade lista a faixa [0, 1].
- **0,9** vem de Tsai e Chiang (2026) e Tian et al. (2024), os dois trabalhos mais próximos do nosso (D7).
- No Q-learning tabular da literatura, o Xue 2025 usa 0,8 e o Zhao 2026, 0,95. O 0,9 fica entre os dois. ([fei_xue_2024.pdf](papers/fei_xue_2024.pdf), [haoyi_zhao.pdf](papers/haoyi_zhao.pdf))

---

## D13. Tabela inicial do agente tabular: par nunca usado tem prioridade

> **Revista na [D24](#d24-revisão-depois-do-piloto-da-fase-5):** a prioridade do par nunca usado continua, mas a ordem da primeira rodada é sorteada pela semente, e não fixa a partir de `onepoint` + `random`.

### O problema

Com o α da D11, o valor inicial de uma célula some na primeira visita. Ele só decide quais pares o agente experimenta **antes de ter dados**. Com a tabela em 0 e uma preferência pelo par padrão (proposta original do [roadmap](roadmap_cec_drl_operators.md), seção 3.2):

1. o agente usa o par padrão, que recebe uma recompensa positiva (o ΔHV quase sempre é positivo, D2);
2. a nota dele fica acima de 0, e os outros 8 pares continuam em 0;
3. o agente quase nunca experimenta os outros, só pelo ε (D9).

O tabular viraria "o MOEA/D padrão com um pouco de sorteio", e a configuração 3 tenderia a ficar igual à configuração 1, o que impediria o experimento de testar a tese.

### Decisão

**Num estado, um par que ainda não foi usado naquele estado tem prioridade sobre qualquer par já usado.** Quando todos os 9 já foram usados naquele estado, o agente escolhe o de maior nota (ou um ao acaso, com probabilidade ε, D9).

- **Desempate entre pares nunca usados:** a ordem começa pelo par padrão (`onepoint` + `random`) e segue a ordem fixa dos 9 pares. Assim, a primeira decisão da execução é a do MOEA/D padrão.
- Na implementação, isso equivale a iniciar as células com um valor maior que qualquer nota possível (valores iniciais otimistas); a regra dispensa escolher esse número.

### Custo

No início da busca, só ~3 dos 9 estados aparecem (D10). São 3 × 9 = **~27 decisões de experimentação**, cada par uma vez em cada situação, contra **150 decisões ao acaso** no início da configuração 2 (D8). Os pares ruins (por exemplo, `onepoint` + `movement`) entram nessa experimentação: ~3 decisões cada no início, ~6 mil avaliações por par, de 1.000.000.

### Precedentes

- **Valores iniciais otimistas:** técnica padrão para fazer o agente experimentar todas as ações antes de escolher (Sutton e Barto, 2018, seção 2.6).
- **UCB1 (Auer et al., 2002):** o algoritmo começa com *"Initialization: Play each machine once"* e só depois escolhe pelo índice média + bônus, $\bar{x}_j + \sqrt{2 \ln n / n_j}$ (Figura 1 do artigo, p. 237). A regra da D13 é o mesmo princípio, aplicado dentro de cada estado da tabela. ([peter_auer_202.pdf](papers/peter_auer_202.pdf))
- **FRRMAB (Li et al., 2014):** seleção de operadores no MOEA/D com bandit baseado em UCB. Não conferido no texto completo se o FRRMAB também aplica cada operador uma vez antes de comparar.
- O aquecimento em rodízio do Tsai e Chiang (2026) também experimenta todas as ações de forma organizada, mas durante 25% do orçamento. ([cheng_je_tsai_AND_tsung_che_chiang.pdf](papers/cheng_je_tsai_AND_tsung_che_chiang.pdf))

### Alternativa descartada

| Alternativa | Problema |
|---|---|
| Preferência pelo par padrão, demais em 0 (roadmap) | Trava no par padrão; a configuração 3 tende a ficar igual à 1 |
| Preferência pelo melhor par da D1 (`blockswap` + `worst`) | Vazamento de informação: o par foi medido nas mesmas instâncias do experimento |

### Pendência

- Atualizar a seção 3.2 do roadmap, que propõe a preferência pelo par baseline e o justifica como "a melhor combinação medida até agora".

---

## D14. Transição tabular → DQN: passagem definitiva até 30% do orçamento

### O problema

Na configuração 3, os dois agentes sugerem um par a cada decisão, e é preciso uma regra para escolher qual sugestão o MOEA/D usa. No início, o tabular deve mandar (aprende com poucas amostras); depois, a DQN (generaliza sobre o estado contínuo).

### Decisão

A cada decisão, com probabilidade β o MOEA/D usa o par da DQN; caso contrário, o do tabular. O β cresce linearmente:

| Decisão | β (chance de a DQN mandar) |
|---|---|
| Até a ~32ª (buffer com 32 transições, início do treino da DQN, D7) | 0: só o tabular |
| ~91ª | 0,5 |
| A partir da ~150ª (30% do orçamento) | 1: só a DQN |

$$
\beta(t) = \min\!\left(1,\; \max\!\left(0,\; \frac{t - t_0}{t_1 - t_0}\right)\right)
$$

com $t$ = avaliações consumidas, $t_0$ = momento em que o buffer atinge 32 transições e $t_1$ = 300 mil avaliações (30% do orçamento). Medido em avaliações, como o intervalo de decisão (D3).

**A passagem é definitiva:** depois dos 30%, só a DQN decide até o fim da execução.

### Por que terminar aos 30%

Na configuração 2, a DQN assume sozinha aos 30% (D8). Terminando a transição no mesmo ponto, as configurações 2 e 3 ficam **idênticas depois dos 30%**, e a única diferença entre elas é quem decide antes:

| Primeiros 30% do orçamento | Configuração 2 | Configuração 3 |
|---|---|---|
| Quem decide | Sorteio uniforme entre os 9 pares | Tabular, passando o comando aos poucos para a DQN |
| Depois dos 30% | DQN | DQN |

Se a configuração 3 terminar melhor, o ganho vem do início, que é o que a tese afirma.

### Relação com o Yousif 2026: inspiração, não cópia

Conferido no PDF ([yousif_2026.pdf](papers/yousif_2026.pdf)), o Yousif combina os dois agentes de outro modo:

- calcula a cada iteração um peso $\lambda_t = \dfrac{w_D D_t + w_I I_t}{w_D D_t + w_I I_t + w_S St_t + \varepsilon}$, a partir de diversidade, melhora e estagnação (Eq. 26);
- faz uma **média ponderada das duas ações**, $C_t = \lambda_t A^Q_t + (1 - \lambda_t) A^D_t$ (Eq. 27), e converte o resultado numa de 3 ações ordenadas (*exploitation* se $C_t < 0{,}3$, *exploration* se $C_t > 0{,}7$, mistura no meio);
- **alterna os dois agentes a execução inteira:** o λ não depende do tempo nem do tamanho do buffer.

Por que não copiar:

1. **A média exige ações ordenadas.** As 3 ações do Yousif formam uma escala; os nossos 9 pares não têm ordem, e a média entre dois pares não é um par. Por isso o peso vira probabilidade de sorteio.
2. **A tese é sobre o *cold-start*.** Com alternância até o fim, a configuração 3 diferiria da 2 também depois dos 30%, e o ganho não poderia ser atribuído ao início. O λ do Yousif também deixaria a DQN assumir cedo, ainda sem treino, se a busca estagnasse no começo.

**Divisão das contribuições:**

- **Do Yousif:** combinar um agente tabular com uma DQN, com o tabular alimentando o buffer da DQN.
- **Nosso:** usar o tabular **especificamente para mitigar o *cold-start***, com passagem definitiva para a DQN, comparado ao início aleatório da literatura.

### Origem de cada parte

| Parte | Origem |
|---|---|
| Passar a decisão aos poucos entre os dois agentes | Yousif 2026 (peso entre agentes, Eq. 26–27), adaptado para sorteio |
| Início do treino da DQN com 32 transições | Yousif 2026 ($\lvert M \rvert \geq m$, D7) |
| Ponto final em 30% | Tian et al. (2024), via D8 |
| Crescimento linear | Escolha nossa, no mesmo formato do decaimento do ε do Yousif (Eq. 22) |
| Sorteio entre os agentes com β e passagem definitiva | **Adaptação nossa**, a declarar no artigo |

### Consequências

- **Troca de conhecimento DQN → tabela** (a destilação do Yousif): só teria efeito nos primeiros 30%, quando o tabular ainda decide. Depois, o tabular não decide mais. Fica fora da versão principal.
- **Buffer compartilhado:** mantido. As transições do tabular entram no buffer e treinam a DQN desde a ~32ª decisão.

### Variante para teste de sensibilidade

| Variante | Regra |
|---|---|
| Alternância até o fim | β depende do estado, mais perto do Yousif, sem passagem definitiva. Mede se manter o tabular depois dos 30% ajuda; não testa a tese do *cold-start* |

---

## D15. Exploração da DQN: o mesmo ε do tabular

### Decisão

Quando a DQN decide, ela usa ε-greedy com o **mesmo cronograma do agente tabular (D9)**, contínuo ao longo da execução:

$$
\varepsilon(t) = 0{,}1 \left(1 - \frac{t}{T}\right)
$$

com $t$ = decisão atual e $T$ = total de decisões (~500, D3). A regra é **igual nas configurações 2 e 3**, para que as duas sejam idênticas depois dos 30% do orçamento (D14).

| Momento | ε da DQN |
|---|---|
| 30% do orçamento (a DQN assume sozinha) | ~0,07 |
| Fim da execução | 0 |

São ~12 escolhas ao acaso nas ~350 decisões da DQN.

### O que a literatura faz (conferido nos PDFs)

| Trabalho | ε da DQN | Exploração depois do aquecimento |
|---|---|---|
| Yousif 2026 | *"the exploration strategy takes the deterministic decay policy between ε₀ to ε min throughout the iterations"*; os valores da DQN não são informados (no Q-learning, ε₀ = 0,1) | Baixa |
| Tian et al. (2024) | *"ϵ is a value that gradually decreases"*; a fórmula sai mal na extração do PDF e foi lida como $0{,}1^{t/t_{max}}$ (de 1 a 0,1) | Alta: ~0,5 aos 30%, quando a DQN assume |
| Tsai e Chiang (2026) | *"it starts by 1 and is reduced by rdec (0.15) every Teps (10%) of FE is consumed"*, depois do aquecimento de 25% | Alta: de 1 aos 25% a ~0,1 aos 85% |
| Ming et al. (2024) | ε-greedy; o valor está no material suplementar, não disponível. Os autores relatam pouca sensibilidade ao limiar | — |

### Por que o ε do Yousif

1. **Vem da base da arquitetura**, e não é um valor nosso. ([yousif_2026.pdf](papers/yousif_2026.pdf))
2. **O tabular e a DQN ficam com a mesma regra:** nenhum parâmetro a mais para justificar.
3. **Não dilui o resultado.** Com o ε do Tian ou do Tsai, cerca de metade das decisões depois dos 30% seria sorteio nas duas configurações, o que dilui o que cada uma aprendeu e é o "decidir às cegas" que a tese critica.
4. **Não enfraquece o baseline.** O que faz da configuração 2 o estado da arte é o início aleatório de 30% (Tian 2024, D8), que continua igual.

### Teste de sensibilidade

| Variante | Regra |
|---|---|
| Exploração alta | ε do Tian 2024 ($0{,}1^{t/t_{max}}$) nas configurações 2 e 3. Mostra se a conclusão se mantém com exploração alta depois do aquecimento |

---

## D16. Transições do início da busca: nenhuma é descartada

### Decisão

Todas as transições, desde a primeira decisão, entram no buffer da DQN e atualizam a tabela do agente tabular. Não há período de descarte.

### O que a literatura faz

Tsai e Chiang (2026) descartam as transições das primeiras 20 gerações: *"During the early generations, the population moves toward the Pareto front quickly and can lead to high rewards regardless of the actions used. To prevent these 'nondiscriminative' signals from misleading the agent and contaminating the replay buffer, we do not store the transition data in the first Tskip (20) generations."* ([cheng_je_tsai_AND_tsung_che_chiang.pdf](papers/cheng_je_tsai_AND_tsung_che_chiang.pdf))

### Por que não descartar

1. **O problema não aparece nos nossos dados.** No teste da D3, a concordância entre repetições na ordem dos 9 pares (τ de Kendall), com janelas de 2.000 avaliações, foi:

   | Fase | A | 240 |
   |---|---|---|
   | Início (10–50 mil) | 0,31 | 0,40 |
   | Meio (100–400 mil) | 0,19 | 0,33 |
   | Fim (500–900 mil) | 0,17 | 0,19 |

   No início, a recompensa distingue os pares tão bem ou melhor que nas outras fases.
2. **O efeito seria mínimo:** as 20 gerações do Tsai equivalem a ~2 das nossas decisões (D3).
3. **Conflita com a tese:** o agente tabular deve aprender desde a geração 0; descartar as primeiras transições é o que ele quer evitar.
4. **A DQN consegue separar as fases:** o estado inclui FE/FE_max e $\log_{10}\Delta HV$ (D4), então as recompensas maiores do começo ficam associadas a estados do começo.

### Limitação

O teste da D3 não mediu as primeiras 10 mil avaliações (~5 decisões). Como são poucas transições, o efeito no treino é pequeno em qualquer caso.

---

## D17. Filho idêntico a um dos pais: não é avaliado nem contado

### O problema (problema 10 de [problemas_conhecidos.md](../problemas_conhecidos.md))

| Operador | Antes |
|---|---|
| `onepoint` ([crossover.cpp](../../src/moead/src/global_modules/genetic_operators/crossover/crossover.cpp)) | Avaliava sempre: um filho igual a um pai gastava 1 avaliação para recalcular custo e potência já conhecidos |
| `blockswap` e `blockcopy` | Devolviam a base sem avaliar, mas só comparavam com a base |

Na instância A, 24–36% dos filhos do `onepoint` e 46–48% dos do `blockswap` saíam iguais a um pai ([discussao_reuniao.md](../discussao_reuniao.md)). Com regras diferentes, cada par tinha um custo diferente por decisão, e o agente poderia preferir um par por gastar menos orçamento, e não por gerar filhos melhores.

### Decisão

Nos três crossovers, se o filho tiver o **mesmo layout de qualquer um dos dois pais**, o operador devolve esse pai **sem avaliar e sem contar no orçamento**. É a opção A de [discussao_reuniao.md](../discussao_reuniao.md), com a comparação estendida ao doador: um filho igual ao doador também não traz informação nova.

### Por que

1. O custo e a potência de um filho idêntico a um pai já são conhecidos; reavaliar não gera informação.
2. O contador `countRevalue` passa a significar exatamente "avaliações realizadas".
3. A regra é única, então nenhum par ganha orçamento por gerar mais cópias.
4. É coerente com o intervalo de decisão medido em avaliações (D3): todas as ações recebem o mesmo orçamento por decisão.

### Validação

Execuções curtas (30 mil avaliações, instância A, `random` como mutação), antes e depois da mudança:

| Operador | Gerações antes | Gerações depois |
|---|---|---|
| `onepoint` | 150 | 232 |
| `blockswap` | 223 | 220 |

O `onepoint` passou a render o mesmo número de gerações que o `blockswap` com o mesmo orçamento: ~35% das suas avaliações eram recálculos de um pai.

---

## D18. Conjunto de ações: 6 pares, sem o BlockCopy

> **Revista na [D25](#d25-terceiro-crossover-windstrip):** o `windstrip` entra como terceiro crossover, e as ações passam a 9 pares. O BlockCopy continua fora.

### Decisão

Os experimentos usam **2 crossovers (`onepoint`, `blockswap`) × 3 mutações (`random`, `worst`, `movement`) = 6 pares**. O BlockCopy **continua implementado** no código (`blockcopy` na linha de comando), mas fica **fora do conjunto de ações** do agente e das configurações da ablação, a princípio.

### Por que

**Estudo piloto da D1** (9 pares × 5 execuções em A e 240): os três pares com BlockCopy ficaram entre o 5º e o 8º lugar no HV final, sempre abaixo dos pares de `onepoint` e `blockswap` com `random` ou `worst`. O BlockCopy venceu um vizinho em só 0,02–0,3% dos filhos (contra 2–14% dos outros crossovers) e nunca dominou a base, alterando ~60–65% das turbinas a cada cruzamento.

**Diagnóstico:** a janela de destino, sorteada em qualquer fundação da zona, cai quase sempre numa área vazia. O operador cola muitas turbinas, remove poucas e tira o excesso ao acaso da zona inteira.

**Tentativa de correção** (destino centrado numa turbina da base), 3 execuções por crossover, com `random`:

| | `onepoint` | `blockswap` | BlockCopy corrigido |
|---|---|---|---|
| Sucesso (filho vence ≥1 vizinho, só crossover), A / 240 | 2,5% / 3,5% | 2,3% / 3,5% | 0,07% / 0,13% |
| Turbinas alteradas por cruzamento, A / 240 | — | — | 67% / 47% |
| HV final, A / 240 | 1,085 / 0,889 | 1,099 / 0,902 | 1,068 / 0,840 |

A correção trocou um problema pelo inverso: a janela centrada numa turbina pega uma região cheia da base, remove muitas turbinas, cola menos do que removeu e preenche o déficit ao acaso (~6 turbinas por cruzamento na A, ~8,5 na 240). A correção foi **revertida**, e o código voltou à especificação documentada em [operador-blockcopy-crossover.md](../operadores_geneticos/block_copy_crossover/operador-blockcopy-crossover.md).

**A causa é do desenho:** a janela cobre de 10% a 50% da largura e da altura da zona, e tudo o que estava ali na base é trocado por turbinas em posições transladadas. O Block Swap usa uma janela parecida, mas troca os blocos no mesmo lugar, e as posições comuns aos dois pais se mantêm.

**O desbalanço (2 crossovers × 3 mutações) não é um problema técnico:** o agente escolhe entre pares, e 6 pares funcionam como 9. No artigo, o BlockCopy entra como operador avaliado num estudo piloto e descartado por ser dominado. Como o piloto usou as instâncias A e 240, isso deve ser declarado como seleção prévia do conjunto de operadores.

### Consequências nas outras decisões

| Decisão | Antes (9 pares) | Agora (6 pares) |
|---|---|---|
| D7, saída da DQN | 9 valores Q | 6 valores Q |
| D10, tabela do agente tabular | 9 estados × 9 pares = 81 células (~6 visitas por célula) | 9 × 6 = **54 células** (~9 visitas por célula), o mesmo tamanho da tabela do Xue 2025 |
| D13, experimentação inicial | ~27 decisões (3 estados × 9 pares) | **~18 decisões** (3 × 6) |
| D8, início aleatório da configuração 2 | Sorteio entre 9 pares | Sorteio entre 6 pares |

O Tsai e Chiang (2026) atribuem o bom desempenho do DQN deles, em parte, ao *"small number of actions"*. ([cheng_je_tsai_AND_tsung_che_chiang.pdf](papers/cheng_je_tsai_AND_tsung_che_chiang.pdf))

### Trabalho futuro

- Redesenhar o BlockCopy (por exemplo, janelas menores ou colagem só em posições compatíveis com a base) ou substituí-lo por outro crossover da literatura, se for importante manter 3 × 3.

---

## D19. Experimento: instâncias, configurações e execuções

> **Revista na [D26](#d26-configurações-sem-agente-três-pares-fixos):** as configurações sem agente passam a ser três pares fixos, e o grupo 2 da D23 se divide em cold start (2 comparações) e agente contra os pares fixos (3 comparações).

> **Revista na [D24](#d24-revisão-depois-do-piloto-da-fase-5):** são 4 configurações (entra a DQN sem mitigação), o aquecimento aleatório é de 5% e a 344 também é instância de desenvolvimento.

### Decisão

| Item | Valor |
|---|---|
| Instâncias | **299**: as de referência de B a J (9) e as sintéticas de 0 a 290, exceto a 240 (290). A e 240 ficam fora porque foram usadas no desenvolvimento (abaixo) |
| Configurações | **3** (abaixo) |
| Execuções | **20 por instância e configuração**, com sementes pareadas: a execução $r$ usa a mesma semente e o mesmo cenário de vento nas 3 configurações |
| Orçamento | 1.000.000 de avaliações por execução |

| Configuração | O que é | Pergunta que responde |
|---|---|---|
| **1. Sem agente** | MOEA/D com o par padrão fixo (`onepoint` + `random`) do início ao fim | Usar um agente ajuda em algo? |
| **2. Sem mitigação do *cold-start*** | DQN (D7) com início aleatório de 30% (D8) | O estado da arte, com o início aleatório |
| **3. Com mitigação: Dual-Agent** | Agente tabular desde a geração 0, passando o comando à DQN até 30% do orçamento (D9–D14) | A proposta |

A tese é **3 melhor que 2**. A configuração 1 é a mais barata (sem rede nem agente) e responde à primeira pergunta de um revisor.

### Instâncias de desenvolvimento e de teste

As instâncias **A** e **240** foram usadas para calibrar decisões: o intervalo de decisão (D3), o ε e a faixa do log (D4), os limites da normalização (D5) e a saída do BlockCopy (D18). Avaliar a proposta nelas daria um resultado otimista, porque as escolhas foram feitas olhando para elas. Por isso, **A e 240 são instâncias de desenvolvimento** e ficam fora do experimento; as 299 restantes são instâncias de teste, não usadas em nenhuma decisão.

### Por que 20 execuções

- **A arquitetura é aleatória** dos dois lados: o MOEA/D sorteia pais, cortes e mutações, e o agente sorteia na exploração (ε, D9 e D15) e na transição (β, D14). Uma execução é uma amostra; com uma só por instância, não dá para separar o efeito do método do efeito da sorte.
- **O agente aprende dentro de cada execução e começa do zero na seguinte** (sem treino prévio, que é o cenário de *cold-start*). As execuções são independentes.
- **20 é o número do artigo anterior do grupo** (*Meta-Learning-Based Algorithm Selection for Multi-Objective Wind Farm Layout Optimization*, CEC 2026: *"Results concern 20 executions of each metaheuristic per instance, with 10⁶ objective function evaluations"*), e o mínimo usual na literatura: Tsai 2026 usa 20; Tian 2024, RL-DAS (Guo 2024) e Yin 2024 usam 30; Sun 2020 usa 31.
- Permite o teste de Wilcoxon por instância, além da comparação agregada sobre as 299 instâncias.

### Custo estimado

Tempo de cada instância estimado pela escala $O((n+F)^2)$ da avaliação, a partir da A (~4,5 min por execução). As instâncias de 0 a 290 custam em média ~12 vezes a A (mediana ~7 vezes, máximo ~80 vezes).

| Configurações | Execuções | CPU-horas (sem a sobrecarga do agente) |
|---|---|---|
| 3 | 20 | ~15.700 |
| 2 (só 2 e 3) | 20 | ~10.500 |

Com 12 núcleos, seriam meses; o experimento depende do **supercomputador** ([guia_execucao.md](../guia_execucao.md), seção 7), como no artigo anterior. A sobrecarga do agente (rede, HV e features a cada 2.000 avaliações) ainda precisa ser medida.

### Por que não reaproveitar os resultados do artigo anterior

O código mudou desde então: vento fixo em vez de sorteado, correção dos ids repetidos (C5) e regra do filho idêntico (D17). A configuração 1 precisa ser rodada de novo com o código atual.

### Pendências

- **Testes de sensibilidade** (início de 5%, intervalo de 8.000, ε do Tian, alternância até o fim, variantes da recompensa, melhor par fixo): ficam para depois, num subconjunto pequeno de instâncias.
- **Atualizar o roadmap** (seção 4.1), que lista 5 configurações e estima o custo como se toda instância levasse o tempo da A.

---

## D20. Vento: os cenários do artigo do CEC 2026

### Decisão

Cada (instância, execução) usa **um cenário de vento** (velocidade e direção), **o mesmo do artigo anterior do grupo** (CEC 2026), e o cenário é idêntico nas 3 configurações da ablação (D19).

- Os cenários estão em [scripts/wind_scenarios.txt](../../scripts/wind_scenarios.txt) (`instance run angle wind`): 10.320 linhas, as 516 instâncias do artigo × 20 execuções, extraídas dos `log.txt` do MOEA/D em `algorithms_raw_results/MOEAD/<inst>/<run>/` do [repositório oficial](https://github.com/mowflopcec/wflopcec26).
- O [moead.sh](../../scripts/smaller_scripts/moead.sh) procura o cenário da (instância, execução) e o passa ao executável como argumentos 3 e 4. Sem cenário, o script para com erro.
- Cobertura conferida: as **5.980 combinações** do experimento (299 instâncias × 20 execuções) têm cenário.

### Como o vento foi definido no CEC 2026

1. O **MOEA/D rodou primeiro**, com o sorteio pela rosa dos ventos `RVO_HKN.txt` (Hollandse Kust Noord) ativo: cada (instância, execução) recebeu um cenário, gravado no `log.txt` (por exemplo, instância 0: run 1 com 13 m/s e 240°, run 2 com 5 m/s e 180°).
2. Os **outros algoritmos leram o cenário do log do MOEA/D**. No `comolsd.sh` da branch [`comolsd-runner`](https://github.com/gustavojorge/MO_WFLOP-experiment-runner/tree/comolsd-runner): `angle=$(grep "Angle:" "../dataset/moead/$instance/$run/log.txt" ...)`, repassado como `./exe/comolsd "$instance" "$path" "$angle" "$wind"`. O NSGA-II e o COMOLS/D têm os mesmos cenários do MOEA/D nos logs conferidos.
3. No código publicado, o sorteio está comentado (padrão 10 m/s e 30°); os cenários existem só nos logs. A tabela `wind_scenarios.txt` torna o experimento reproduzível sem depender deles.

### Por que

- **Comparabilidade com o artigo anterior:** as mesmas condições de vento por (instância, execução).
- **Pareamento entre as configurações:** a execução $r$ tem o mesmo vento nas 3 configurações, como pede a D19.
- **Precedente no próprio grupo:** é o mecanismo do `comolsd.sh`.
- **Sem mudança no executável:** ele já aceita ângulo e vento como argumentos 3 e 4.

### Distribuição dos cenários nas 5.980 combinações do experimento

260 cenários distintos; velocidades de 1 a 30 m/s, com a maior parte entre 5 e 13 m/s (moda em 8 m/s).

### Cuidados

- **Ventos abaixo de ~3 m/s** (velocidade de partida da turbina NREL 15 MW, primeiro valor da curva): 207 combinações (~3,5%) têm 1 ou 2 m/s. Nelas, a potência fica próxima de zero e o objetivo de potência quase não distingue layouts. Isso já acontecia no CEC 2026; vale observar se o agente se comporta de forma diferente nesses casos.
- **Calibrações feitas com 10 m/s:** os testes das D3, D4 e D5 usaram vento fixo. Os limites da D5 são calculados com o vento de cada execução e continuam válidos; o ε da estagnação (D4) deve ser conferido nas primeiras execuções com vento variável.
- **Problema 5** de [problemas_conhecidos.md](../problemas_conhecidos.md) (interpolação da curva da turbina fixa): passa a afetar todos os ventos que não estão exatamente na tabela da curva.

---

## D21. Fórmula do Spacing (feature 4)

### Decisão

Com os objetivos do arquivo normalizados pelos limites da D5 ($\hat f_1$ = custo normalizado, $\hat f_2$ = potência normalizada):

1. Para cada solução $i$ do arquivo, a distância à vizinha mais próxima na distância L1 (Schott): $d_i = \min_{j \neq i} \left(|\hat f_1^i - \hat f_1^j| + |\hat f_2^i - \hat f_2^j|\right)$.
2. Spacing de Schott: $SP = \sqrt{\frac{1}{n-1}\sum_i (\bar d - d_i)^2}$, com $\bar d$ = média dos $d_i$.
3. Razão pelo espaçamento típico: $c = SP / \bar d$ (coeficiente de variação das distâncias).
4. Feature: $c / (1 + c)$, em [0, 1). 0 = frente perfeitamente uniforme; perto de 1 = espaçamento muito irregular.

Com menos de 3 soluções no arquivo, a feature vale 0.

### Por que

Medido em 4 execuções completas (A e 240 × `onepoint` + `random` e `blockswap` + `worst`), com o arquivo gravado a cada 10 mil avaliações e a normalização da D5:

| | A | 240 |
|---|---|---|
| $SP$ bruto | 0,0024 a 0,0073 | 0,0030 a 0,0067 |
| $\log_{10} SP$ | −2,61 a −2,14 | −2,53 a −2,17 |
| $c = SP / \bar d$ | 1,31 a 2,68 | 0,80 a 1,84 |
| Feature $c / (1 + c)$ | 0,57 a 0,73 | 0,44 a 0,65 |

- **O valor bruto fica colado no zero** (0,002 a 0,007 numa faixa de 0 a 1): a rede não enxergaria a variação.
- **A escala log não resolve:** ao contrário do ΔHV (D4, feature 3), que varia ~10.000 vezes, o Spacing varia ~3 vezes, e o log o comprime numa faixa estreita.
- **A razão $c$** muda ao longo da execução e entre os pares, e não depende do tamanho da frente nem do número de soluções no arquivo: mede o quanto o espaçamento varia em relação ao espaçamento típico.

### Base bibliográfica

| Escolha | Base | Situação |
|---|---|---|
| Spacing de Schott com distância L1 | Schott (1995), citado por Tsai e Chiang (2026) como a referência [16] do Spacing do estado deles; o Xue et al. (2025) usa o Spacing no estado do Q-learning do MOEA/D | Conferido nos PDFs |
| Dividir pela distância média entre vizinhas | Sem precedente direto encontrado. Precedentes indiretos: o Xue et al. (2025) tira a escala do Spacing dividindo pelo valor da geração anterior (*"Sp1/Sp0"*); a métrica Spread de Deb et al. (2002) divide os desvios entre vizinhas pela distância média, e o Tsai usa uma versão dela como candidata a estado ([23], Wang et al., 2010) | **Adaptação nossa**, a declarar no artigo; PDF do Deb não conferido |
| $x / (1 + x)$ | Yousif et al. (2026): *"div_norm = diversity/(diversity + 1)"* | Conferido no PDF |

### Alternativa descartada

| Alternativa | Problema |
|---|---|
| Spacing atual dividido pelo da decisão anterior (forma do Xue) | Tem precedente direto, mas mede só se o Spacing melhorou ou piorou, e não o quanto a frente está uniforme; seria ruidosa, como o ΔHV de uma janela curta |

---

## D22. Revisão do estado: sai a diversidade, entra a taxa de entrada no arquivo

### Decisão

**Estado da DQN (5 features):**

| # | Feature | Definição | Onde |
|---|---|---|---|
| 1 | Consumo do orçamento | $FE/FE_{max}$ | D4 |
| 2 | Estagnação | $\min(v/20, 1)$, $\varepsilon = 5 \times 10^{-5}$ relativo | D4 |
| 3 | Melhora | $\log_{10}\Delta HV$ escalado de $[10^{-8}, 10^{-1}]$ para [0, 1] | D4 |
| 4 | Spacing | $c/(1+c)$, com $c$ = Spacing de Schott / distância média entre vizinhas | D21 |
| 5 | **Taxa de entrada no arquivo** | Fração das avaliações da janela da decisão que entraram no arquivo Pareto (retorno de `evaluate_and_register`) | **Nova** |

Sai a **diversidade geográfica dos layouts** (antiga feature 5 da D4).

**Estados do agente tabular (D10):** melhora (feature 3, em terços) × **estagnação** (feature 2: acabou de melhorar, $v = 0$; parado há pouco, $1 \leq v \leq 9$; parado há muito, $v \geq 10$) = 9 estados × 6 pares = 54 células. As duas medidas são relacionadas (melhora alta implica $v = 0$), então ~5 ou 6 dos 9 estados devem aparecer na prática, com mais visitas por célula.

### Por que sai a diversidade

4 execuções completas (A e 240 × `onepoint` + `random` e `blockswap` + `worst`), com a população gravada a cada 50 mil avaliações. Distância média entre as turbinas de dois layouts da população (geográfica) e fração de turbinas em fundações diferentes (Hamming):

| Avaliações | A, geográfica | A, Hamming | 240, geográfica | 240, Hamming |
|---|---|---|---|---|
| 0 (população inicial) | 876 m | 0,99 | 634 m | 0,98 |
| 50 mil | 195–214 m | 0,33–0,34 | 168–181 m | 0,17 |
| 100 mil a 950 mil | 199–254 m | 0,31–0,36 | 167–212 m | 0,16–0,19 |

1. **Desaba nas primeiras 50 mil avaliações** (~25 decisões) e **fica praticamente constante** até o fim: depois disso, dois layouts quaisquer da população compartilham de 2/3 (A) a mais de 80% (240) das fundações.
2. **Os dois pares têm a mesma diversidade:** a feature não reflete o que a busca está fazendo.
3. **Custo:** com 4.950 pares e até 432 turbinas (instância 0), seriam ~900 milhões de distâncias por decisão; com 100 pares amostrados, o ruído (±25%) é maior que a variação da feature.
4. **No tabular,** depois de 50 mil avaliações tudo cairia numa só faixa de diversidade, e só 3 dos 9 estados seriam úteis.

### Por que entra a taxa de entrada no arquivo

16 execuções completas (A e 240 × os 6 pares fixos e o controlador `random` com 2 sementes), com o arquivo e o número de entradas gravados a cada janela de 2.000 avaliações. Comparação com a outra candidata, o desvio padrão do ΔHV nas últimas 5 decisões (forma de estado do Tsai e Chiang, 2026):

| Critério | Taxa de entrada no arquivo | Desvio do ΔHV (5 decisões) |
|---|---|---|
| Varia ao longo da execução | Sim: medianas de 0,05 a 0,10 por fase, faixa de 0,03 a 0,17 | Sim: de 0,77 no início a 0,40–0,51 no fim |
| Distingue os pares (η² entre os 6 pares fixos, meio / fim) | **A: 0,34 / 0,74; 240: 0,49 / 0,87** | ≤ 0,08 |
| Correlação (Spearman) com as features atuais | ≤ 0,52 (com $FE/FE_{max}$) | −0,81 com a estagnação (A); 0,60 com o log ΔHV (240) |
| Ganho de R² na previsão da próxima recompensa | ~0 (0,285 → 0,286 na A) | ~0 (0,285 → 0,289 na A) |

- **A taxa de entrada é a única candidata que reflete o par em uso:** a partir de ~100 mil avaliações, o valor dela depende fortemente do par aplicado, enquanto o log ΔHV quase não muda com o par (η² de 0,01 a 0,04). Ela informa ao agente se o par atual ainda produz soluções não dominadas novas.
- **O desvio do ΔHV repete a estagnação e o log ΔHV** e não distingue os pares.
- **Nenhuma feature melhora a previsão da recompensa da próxima janela**, o que confirma que essa recompensa é muito ruidosa (D3); o critério que importa é o estado refletir o efeito da ação.
- **Custo zero:** a `evaluate_and_register` (fase 1) já devolve se a solução entrou no arquivo.

Achado extra: o **Spacing** (D21) também distingue os pares no fim da busca (η² de 0,54 na A e 0,87 na 240).

### Precedentes

- **Zong et al. (2025):** fração de soluções não dominadas da população no estado ($r_{nd}$, feature 6 da Tabela I). ([Mengjie_zong_2025.pdf](papers/Mengjie_zong_2025.pdf))
- **Zhao et al. (2026):** número de soluções não dominadas novas no arquivo como recompensa. ([haoyi_zhao.pdf](papers/haoyi_zhao.pdf))
- **Brambila-Hernández et al. (2024), MOEA/D-QL:** estado = o filho entrou ou não na frente 0 (lido só no resumo, pelo Consensus).
- **Yousif et al. (2026), estado do tabular:** o estado completo é $[D_t, I_t, St_t]$ (diversidade, melhora e estagnação, Eq. 25–26); trocar a diversidade pela estagnação mantém o tabular dentro desse precedente. ([yousif_2026.pdf](papers/yousif_2026.pdf))

### Cuidados

- **Escala:** a taxa fica entre ~0,03 e 0,17, na parte de baixo de [0, 1]. Não foi aplicada escala nova, para não introduzir uma constante; conferir no piloto (fase 5) se a rede aprende bem com ela.
- **Limites:** 1 execução por par, só A e 240, vento fixo de 10 m/s.

O teste pode ser refeito com `experiments/pilots/d22_state_features.py`, no commit `67e016131`.

---

## D23. Resultados e análise estatística

> **Revista na [D26](#d26-configurações-sem-agente-três-pares-fixos):** as configurações sem agente passam a ser três pares fixos, e o grupo 2 da D23 se divide em cold start (2 comparações) e agente contra os pares fixos (3 comparações).

### Decisão

O experimento final gera exatamente estes resultados:

**0. Dados.** Os `decisions.csv` de cada (instância, configuração, execução), com o HV do arquivo a cada 2.000 avaliações (limites da instância, D5 e D6).

**1. Tabela 1, resultado principal.** Uma linha por instância (299), uma coluna por configuração. Cada célula é a média das 20 áreas sob a curva do HV até 30% do orçamento. A área de uma execução é a média das suas 150 medições até 300 mil avaliações. A tabela pode ter uma coluna +/=/− por instância, vinda de um Wilcoxon pareado nas 20 execuções daquela instância, só como descrição.

**2. Grupo 1, a tese.** Dual-Agent × aquecimento aleatório. Um único Wilcoxon pareado sobre as 299 linhas da tabela 1 (uma diferença por instância), com um p e sem correção, por ser um teste só.

**3. Grupo 2, o cold start.** Duas comparações na mesma métrica:
- aquecimento aleatório × DQN sem mitigação;
- Dual-Agent × DQN sem mitigação.

Um Wilcoxon pareado sobre as 299 instâncias por comparação, com correção de Holm entre os dois p.

**3b. Grupo 3, o agente contra os pares fixos** (D26). Três comparações na mesma métrica: Dual-Agent × cada uma das configurações sem agente (`onepoint` + `random`, `blockswap` + `worst`, `windstrip` + `worst`). Um Wilcoxon pareado sobre as 299 instâncias por comparação, com Holm entre os três p.

**4. Tabela 2, paradas.** Uma linha por parada (25 mil, 50 mil, 100 mil, 200 mil, 300 mil, 500 mil e 1 milhão de avaliações), com o HV e o IGD médios de cada configuração naquela parada (média sobre as instâncias das médias das 20 execuções; IGD pela D27) e o p do Wilcoxon pareado sobre as 299 instâncias para cada comparação, nas duas métricas. Mostra quando as diferenças aparecem e não decide a tese. As paradas são mais densas no início, onde está o cold start.

**5. Gráfico.** Curva do HV médio das 20 execuções ao longo das avaliações, uma por configuração, para instâncias escolhidas por critério fixo (uma pequena, uma média e uma grande), e não pelo resultado.

Ficam de fora, por ora: o HV com 300 mil e 1 milhão como métricas com teste próprio (aparecem só na tabela 2) e os testes de robustez (teste do sinal e teste bayesiano com ROPE).

### Por que assim

| Escolha | Motivo |
|---|---|
| Wilcoxon **pareado** | Cada execução tem a mesma semente e o mesmo vento em todas as configurações (D20). O vento muda muito o HV entre execuções; o pareamento o cancela. O Kruskal-Wallis do pipeline do CEC trata as execuções como independentes e perde poder |
| **Unidade = instância** | A afirmação do artigo é sobre instâncias. As 20 execuções de uma instância estimam o desempenho naquela instância e não são 20 problemas independentes |
| **Sem teste global** (Friedman) | As comparações são planejadas. O teste global responde "há alguma diferença?", pergunta que o artigo não faz, e os pós-testes por posto médio dependem de quais outros algoritmos estão na comparação |
| **Holm por grupo** | Cada grupo é uma afirmação do artigo. A correção protege a afirmação sem cobrar dela os testes de outra. Os grupos ficam fixados aqui, antes dos resultados finais. Juntar os três testes num grupo só faria a vitória do Dual-Agent sobre a DQN sem mitigação na instância A deixar de ser significativa (0,033 × 2 = 0,066) |
| **Paradas como descrição** | São vários testes sobre a mesma trajetória. Servem para mostrar quando a diferença existe; a decisão fica com o p único da área sob a curva |

### Precedentes

- **Wilcoxon pareado sobre um valor por instância, para comparar dois algoritmos em vários problemas:** Demšar (2006), JMLR. Carrasco et al. (2020) descrevem essa prática em computação evolutiva e de enxame.
- **Comparações planejadas sem teste global, e crítica aos pós-testes por posto médio:** Benavoli, Corani e Mangili (2016), JMLR; Campelo e Wanner (2020), Journal of Heuristics.
- **Correção de Holm:** Holm (1979). Controla a taxa de falsos positivos da família sem supor nada sobre a dependência entre os testes.
- **Avaliação ao longo da execução (anytime) e por orçamento fixo:** Hansen et al. (2022), IEEE TEVC.

Encontrados e resumidos pelo Consensus; nenhum conferido no texto completo.

---

## D24. Revisão depois do piloto da fase 5

> **Revista na [D26](#d26-configurações-sem-agente-três-pares-fixos):** as configurações sem agente passam a ser três pares fixos, e o grupo 2 da D23 se divide em cold start (2 comparações) e agente contra os pares fixos (3 comparações).

### Decisão

| Item | Antes | Agora |
|---|---|---|
| Configurações | 3: sem agente, "sem mitigação" (DQN com aquecimento aleatório de 30%) e Dual-Agent | **4**: (1) sem agente, com `onepoint` + `random` fixos; (2) **DQN sem mitigação**, decidindo desde a primeira decisão; (3) **aquecimento aleatório de 5%** e depois a DQN; (4) **Dual-Agent** |
| Aquecimento aleatório (D8) | 30% do orçamento, com sensibilidade em 5% | **5%**, com sensibilidade em 30% (o valor de Tian et al., 2024) |
| Recompensa do agente (D2, D7) | ΔHV × 100 | **Posto do ΔHV entre os 20 anteriores**, centrado em 0 (de −0,5 a 0,5), nos dois agentes |
| Primeira rodada do tabular (D13) | Pares nunca usados na ordem fixa, começando em `onepoint` + `random` | Pares nunca usados **em ordem sorteada pela semente** |
| Instâncias de desenvolvimento (D19) | A e 240 | A, 240 e **344** (58 turbinas, fora das instâncias de teste) |

A tese passa a ser **4 melhor que 3**. A existência do cold start é **3 e 4 melhores que 2**, e o valor do agente é **4 melhor que 1** (grupos 1 e 2 da [D23](#d23-resultados-e-análise-estatística)). A transição do Dual-Agent continua terminando aos 30% do orçamento (D14).

### Por que

**Recompensa por posto.** No piloto da A, com 20 execuções:
- a recompensa original caiu cerca de 2.000 vezes nas primeiras 150 decisões (mediana de 8,1 × 10⁻³ nas decisões 1–5 e de 4,4 × 10⁻⁶ nas decisões 61–150);
- na primeira rodada dos 6 pares, o par testado primeiro teve a maior recompensa em **20 de 20** execuções. O agente aprendia a ordem dos testes, e não qual par era bom: o Dual-Agent escolhia `onepoint` + `random` em 39% das decisões iniciais, e esse par perde para o sorteio.

O posto dentro de uma janela recente tira a escala que cai com o tempo. Com ele, na A:
- a DQN com aquecimento melhorou o HV final (16 de 20 execuções, p = 0,003);
- o Dual-Agent melhorou o HV com 300 mil avaliações (15 de 20, p = 0,02) e passou a escolher pares com `worst` em 56% das decisões iniciais, contra 33% do sorteio. O piloto dos pares fixos ([operator_headroom.py](../../src/analysis/operator_headroom.py)) indica `worst` como o melhor no início e `movement` como o pior.

Precedente: o FRRMAB (Li et al., 2014) usa crédito por posto numa janela deslizante para lidar com recompensas que mudam ao longo da busca. A janela de 20 é adaptação nossa, igual ao Tₛ da D4.

**Ordem sorteada.** É a mesma causa do viés acima. Com a ordem fixa, `onepoint` + `random` era sempre o primeiro testado e recebia a maior recompensa. Sorteada pela semente, a ordem deixa de favorecer um par em todas as execuções.

**DQN sem mitigação.** A antiga configuração "sem mitigação" tinha um aquecimento aleatório, que já é uma mitigação (a de Tian et al., 2024). Sem uma DQN que decida desde o início, não há como mostrar que o cold start existe.

**Aquecimento de 5%.** A DQN sem mitigação alcança as demais por volta de 200 mil avaliações na A. Com isso, 30% de sorteio é um adversário fraco, e um revisor poderia dizer que a comparação foi feita contra um espantalho. Na A, 5% rendeu o mesmo que 30% (11 de 20, p = 0,41 na área sob a curva). Comparar com o aquecimento mais forte é o teste mais exigente para a tese.

### Resultado do piloto (área sob a curva até 30%, 20 execuções por instância)

| Comparação | A (34 turbinas) | 344 (58) | 240 (77) | As 3 juntas |
|---|---|---|---|---|
| Dual-Agent × DQN sem mitigação | 15/20, p = 0,03 | 14/20, p = 0,02 | 13/20, p = 0,02 | 42/60, p = 0,003 |
| Aquecimento 5% × DQN sem mitigação | 16/20, p = 0,006 | 14/20, p = 0,02 | 14/20, p = 0,008 | 44/60, p = 0,0004 |
| **Dual-Agent × aquecimento 5%** | 11/20, p = 0,45 | 12/20, p = 0,31 | 10/20, p = 0,65 | 33/60, p = 0,52 |

Cada célula traz as vitórias e o p de Wilcoxon pareado. A coluna "as 3 juntas" usa o teste do sinal. O cold start existe e cresce com o tamanho da instância (perda de 0,0025, 0,0063 e 0,0093 na área sob a curva), as duas mitigações o recuperam, e o Dual-Agent empata com o aquecimento de 5% nas três instâncias. No HV final, as três configurações com DQN empatam.

### Implementação

- [agent.py](../../src/agent/agent.py): a recompensa por posto e a ordem sorteada (semente + 4) são o padrão. `DAC_REWARD=absolute` e `DAC_FIRST_ORDER=fixed` reproduzem a versão anterior.
- O aquecimento é escolhido por `DAC_WARMUP`: `0` na configuração 2, `0.05` na 3 e o padrão `0.3` na 4, onde marca o fim da transição β (D14). Os scripts dos lotes (fase 6) precisam passar esse valor por configuração.
- Piloto: [ablation.py](../../src/analysis/ablation.py), configurações `1_sem_agente`, `4r_sem_mitigacao`, `2r_aquecimento_5` e `3r_dual`, mais as versões anteriores para comparação.

### Referências

- K. Li, Á. Fialho, S. Kwong, Q. Zhang. *Adaptive Operator Selection With Bandits for a Multiobjective Evolutionary Algorithm Based on Decomposition*. IEEE Transactions on Evolutionary Computation 18(1), 2014. Não conferido no texto completo.

---

## D25. Terceiro crossover: `windstrip`

### Decisão

O conjunto de ações passa a **3 crossovers (`onepoint`, `blockswap`, `windstrip`) × 3 mutações = 9 pares**. O `windstrip` é o Block Swap com a região trocada numa **faixa paralela à direção do vento**, em vez de um retângulo alinhado aos eixos. O BlockCopy e o `uniform` ficam implementados, mas fora das ações.

A decisão é **provisória**: antes dos lotes, as configurações da ablação rodam em duas instâncias de desenvolvimento com os 9 pares. Se o `windstrip` não se mostrar pelo menos equivalente aos crossovers atuais, as ações voltam aos 6 pares da D18.

### O operador

Para cada zona, como no Block Swap (seção 3 de [operadores_geneticos.md](../operadores_geneticos/operadores_geneticos.md)):
1. sorteia uma turbina do doador e uma largura entre 10% e 50% da extensão da zona na direção perpendicular ao vento;
2. a faixa é o conjunto de posições cuja distância à reta do vento que passa por essa turbina é no máximo metade da largura;
3. o filho recebe as turbinas da base fora da faixa e as do doador dentro dela; o excesso sai ao acaso entre as de fora, e, se o doador tem menos turbinas na faixa que a base, sorteia outra faixa (até 10 tentativas).

**Motivação:** o wake se propaga na direção do vento, então as turbinas que se afetam ficam na mesma faixa. Herdando a faixa inteira de um pai, o filho mantém juntos os grupos que interagem. A base é o Block Swap de Tran et al. (2013); a orientação pelo vento é adaptação nossa.

### Evidência (piloto na instância A)

[crossover_candidates.py](../../src/analysis/crossover_candidates.py), 20 execuções por par, 300 mil avaliações, vento do CEC, área sob a curva do HV (D6, D23):

| Par | Média da área | × `onepoint` (mesma mutação) | × `blockswap` (mesma mutação) |
|---|---|---|---|
| `windstrip` + `random` | **0,8754** | 8/20, p = 0,87 | **13/20, p = 0,03** |
| `windstrip` + `worst` | **0,8826** | 12/20, p = 0,06 | 13/20, p = 0,13 |
| `uniform` + `random` | 0,8723 | **4/20, p = 0,004** | 7/20, p = 0,67 |
| `uniform` + `worst` | 0,8803 | 6/20, p = 0,18 | 5/20, p = 0,10 |

O `windstrip` teve a maior média com as duas mutações e não perdeu em nenhuma comparação. O `uniform` (mantém as fundações comuns aos pais e sorteia o resto, como a *random respectful recombination* de Radcliffe) perdeu para o `onepoint` e fica de fora. Em todos os layouts avaliados, a cópia instrumentada conferiu a viabilidade (turbinas por zona, uma por fundação, grid consistente) sem nenhuma falha. A evidência é de uma instância pequena, com diferenças pequenas, por isso a decisão é provisória.

### Consequências nas outras decisões

| Decisão | Antes (6 pares) | Agora (9 pares) |
|---|---|---|
| D7, saída da DQN | 6 valores Q | **9 valores Q** |
| D8 e D24, aquecimento aleatório e controlador `random` | Sorteio entre 6 pares | Sorteio entre 9 pares |
| D10 e D22, tabela do agente tabular | 9 estados × 6 pares = 54 células (~9 visitas por célula) | 9 × 9 = **81 células** (~6 visitas por célula), o desenho original da D10 |
| D13, primeira rodada do tabular | ~18 decisões (3 estados × 6) | **~27 decisões** (3 × 9), dentro das ~150 em que o tabular atua |

### Implementação

- [controller.cpp](../../src/moead/src/metaheuristics/moead/modules/controller.cpp): `EXPERIMENT_CROSSOVERS` passa a ter `windstrip`; os pares são, em ordem, `onepoint`, `blockswap` e `windstrip`, cada um com `random`, `worst` e `movement`.
- [agent.py](../../src/agent/agent.py): `ACTIONS = 9`.
- [check_agent.py](../../src/analysis/check_agent.py) e [operator_headroom.py](../../src/analysis/operator_headroom.py): os 9 pares.
- Os pilotos da D24 usaram 6 pares e precisam ser refeitos com 9 na validação.

---

## D26. Configurações sem agente: três pares fixos

### Decisão

O experimento passa de 4 para **6 configurações**:

| # | Configuração (pasta em `dataset/result/<instância>/`) | Controlador | Par |
|---|---|---|---|
| 1 | `sem_agente_onepoint_random` | `fixed` | `onepoint` + `random`, o par padrão |
| 2 | `sem_agente_blockswap_worst` | `fixed` | `blockswap` + `worst` |
| 3 | `sem_agente_windstrip_worst` | `fixed` | `windstrip` + `worst` |
| 4 | `dqn_sem_mitigacao` | `dqn`, `DAC_WARMUP=0` | os 9 pares (D25) |
| 5 | `aquecimento` | `dqn`, `DAC_WARMUP=0.05` | os 9 pares |
| 6 | `dual_agent` | `dual` | os 9 pares |

A análise (D23) passa a ter três grupos: **grupo 1**, a tese (Dual-Agent × aquecimento, sem correção); **grupo 2**, o cold start (aquecimento e Dual-Agent × DQN sem mitigação, Holm entre 2); **grupo 3**, o agente contra os pares fixos (Dual-Agent × cada configuração sem agente, Holm entre 3).

### Por que

Pedido do orientador: com um só par fixo, o par padrão, não dá para saber se o agente supera uma boa escolha estática de operador. Testar os 9 pares fixos seria o completo, mas custaria 9 configurações a mais. Os dois pares escolhidos são **os melhores pares fixos dos pilotos** da instância A, de desenvolvimento:

| Par fixo | Área sob a curva até 300 mil (A, 20 execuções) | Piloto |
|---|---|---|
| `windstrip` + `worst` | 0,8826 | [crossover_candidates.py](../../src/analysis/crossover_candidates.py) |
| `blockswap` + `worst` | 0,8820 | [operator_headroom.py](../../src/analysis/operator_headroom.py) e crossover_candidates.py |
| `onepoint` + `random` (padrão) | 0,8748 | ambos |

O `blockswap` + `worst` também combina dois operadores da literatura de WFLOP (Tran et al., 2013; Ju & Liu, 2019). Os pares com `movement` ficaram de fora: perderam para o sorteio em 20 de 20 execuções, e um par fraco não informa nada como referência. O sorteio uniforme entre os 9 pares (controlador `random`) foi considerado e preterido em favor de dois pares fixos.

Os pares fixos foram escolhidos na instância A, de desenvolvimento, então podem ser usados nas instâncias de teste.

### Custo

Seis configurações em vez de quatro: cerca de 50% a mais de tempo de processamento nos lotes, um pouco menos porque as configurações sem agente não rodam o Python.

### Implementação

- [moead.sh](../../scripts/smaller_scripts/moead.sh): as configurações `sem_agente_onepoint_random`, `sem_agente_blockswap_worst` e `sem_agente_windstrip_worst`; [main.sh](../../scripts/main.sh) roda as 6.
- [collect.py](../../src/analysis/collect.py): gera `hv_<configuração>.csv` para as 6.
- [ablation.py](../../src/analysis/ablation.py): configurações `1b_blockswap_worst` e `1w_windstrip_worst` e as comparações do Dual-Agent com os três pares fixos.

---

## D27. IGD e IGD+ como métricas complementares

### Decisão

Além do HV, o artigo reporta o **IGD** e o **IGD+**, a pedido do orientador, como métricas complementares. Eles entram na tabela de paradas da [D23](#d23-resultados-e-análise-estatística), ao lado do HV, com o mesmo Wilcoxon pareado sobre as instâncias em cada parada. O HV continua sendo a métrica principal.

| Item | Como é |
|---|---|
| Pontos | A frente é salva em **14 pontos**: 25 mil, de 50 em 50 mil até 300 mil e de 100 em 100 mil até 1 milhão. O de 25 mil foi acrescentado para cobrir o início do cold start |
| Frente de referência | **Uma por execução:** as soluções não dominadas da união das frentes das **6 configurações na mesma execução**, em todos os pontos |
| Normalização | Os limites da instância no vento da execução (D5), os mesmos do HV, e não os extremos da frente de referência |
| IGD | Média, sobre os pontos da referência, da distância euclidiana ao ponto mais próximo da frente obtida. Menor é melhor |
| IGD+ | Igual, mas a distância só conta o quanto a frente obtida é pior que o ponto da referência em cada objetivo, $\sqrt{\sum_i \max(a_i - r_i, 0)^2}$. Corrige o caso em que o IGD favorece uma frente dominada |
| Saída | `dataset/result/<instância>/igd_<configuração>.csv` e `igdplus_<configuração>.csv`: 20 linhas (execuções) × 14 colunas (pontos) |

### Por que assim

- **O IGD não pode ser calculado durante a execução**, porque a frente de referência só existe depois que todas as configurações terminam. Por isso a frente é salva nos pontos de parada e o IGD é calculado no fim, por [igd.py](../../src/analysis/igd.py), que o `main.sh` chama ao fim de cada instância.
- **Referência por execução, e não por instância:** o vento muda a cada execução, e com ele a frente verdadeira. Juntar as frentes de execuções diferentes misturaria ventos, o mesmo problema da normalização do HV no pipeline do CEC (D6). As 6 configurações de uma mesma execução têm o mesmo vento e a mesma semente.
- **Referência com as 6 configurações juntas:** se a referência de cada configuração viesse só das frentes dela, a frente final seria a própria referência e o IGD final daria zero, sem comparação.
- **A mesma normalização do HV:** as duas métricas ficam na mesma régua, que não depende de quais configurações estão na comparação.

### Verificação

Nas frentes do piloto da instância A (4 configurações, 20 execuções, sem o ponto de 25 mil, que o piloto não gravava), o IGD cai ao longo da busca e ordena as configurações como o HV:

| Configuração | IGD com 50 mil | IGD com 300 mil | IGD com 1 milhão |
|---|---|---|---|
| Sem agente (`onepoint` + `random`) | 0,0127 | 0,0051 | 0,0025 |
| DQN sem mitigação | 0,0100 | 0,0035 | 0,0016 |
| Aquecimento 5% | 0,0082 | 0,0038 | 0,0019 |
| Dual-Agent | 0,0086 | 0,0032 | 0,0016 |

O cálculo levou cerca de 6 s por instância. O programa grava a frente em 25 mil (conferido com orçamento reduzido).

### Referências

- IGD+: H. Ishibuchi, H. Masuda, Y. Tanigaki, Y. Nojima. *Modified distance calculation in generational distance and inverted generational distance*. EMO 2015. Não conferido no texto completo.

---

## Referências

- F. Ming, W. Gong, L. Wang, Y. Jin. *Constrained Multi-objective Optimization with Deep Reinforcement Learning Assisted Operator Selection*. IEEE/CAA Journal of Automatica Sinica, 2024. arXiv:2402.12381.
- Y. Tian, L. Yao, S. Shao, Y. Zhang, X. Zhang. *Deep Reinforcement Learning Based Adaptive Environmental Selection for Evolutionary Multi-Objective Optimization*. 2024.
- F. Xue, Y. Chen, T. Dong, P. Wang, W. Fan. *MOEA/D with adaptive weight vector adjustment and parameter selection based on Q-learning*. Applied Intelligence 55:399, 2025. doi:10.1007/s10489-024-05906-z.
- M. Zong, J. Li, Z. Wang. *An Multi-Agent Reinforcement Learning-Based Adaptive Multi-Objective Evolutionary Algorithm*. 7th DOCS, IEEE, 2025. doi:10.1109/DOCS67533.2025.11200563.
- H. Ishibuchi, R. Imada, Y. Setoguchi, Y. Nojima. *How to Specify a Reference Point in Hypervolume Calculation for Fair Performance Comparison*. Evolutionary Computation 26(3), 2018.
- H. Ishibuchi, R. Imada, Y. Setoguchi, Y. Nojima. *Reference point specification in hypervolume calculation for fair comparison and efficient search*. GECCO, 2017.
- K. Shang, H. Ishibuchi, L. He, L. M. Pang. *A Survey on the Hypervolume Indicator in Evolutionary Multiobjective Optimization*. IEEE Transactions on Evolutionary Computation, 2020.
- P. Auer, N. Cesa-Bianchi, P. Fischer. *Finite-time Analysis of the Multiarmed Bandit Problem*. Machine Learning 47:235–256, 2002. ([peter_auer_202.pdf](papers/peter_auer_202.pdf))
- R. S. Sutton, A. G. Barto. *Reinforcement Learning: An Introduction*. 2ª ed. MIT Press, 2018.
- H. van Hasselt, A. Guez, D. Silver. *Deep Reinforcement Learning with Double Q-learning*. AAAI, 2016. arXiv:1509.06461 (2015). ([van_hasselt_2015.pdf](papers/van_hasselt_2015.pdf))
- N. R. Yousif, E. M. El-Gendy, A. Y. Haikal. *DMARS_WGO: a deep reinforcement-driven hybrid metaheuristic for intelligent adaptive optimization*. Scientific Reports, 2026. doi:10.1038/s41598-026-46134-4.
- K. Li, Á. Fialho, S. Kwong, Q. Zhang. *Adaptive Operator Selection With Bandits for a Multiobjective Evolutionary Algorithm Based on Decomposition*. IEEE Transactions on Evolutionary Computation 18(1), 2014.
- L. Sun, K. Li. *Adaptive Operator Selection Based on Dynamic Thompson Sampling for MOEA/D*. PPSN XVI, 2020.
- Y. Tian, X. Li, H. Ma, X. Zhang, K. C. Tan, Y. Jin. *Deep Reinforcement Learning Based Adaptive Operator Selection for Evolutionary Multi-Objective Optimization*. IEEE Transactions on Emerging Topics in Computational Intelligence 7(4), 2023.
- J. R. Schott. *Fault tolerant design using single and multicriteria genetic algorithm optimization*. Dissertação de mestrado, MIT, 1995. http://hdl.handle.net/1721.1/11582
- K. Deb, A. Pratap, S. Agarwal, T. Meyarivan. *A Fast and Elitist Multiobjective Genetic Algorithm: NSGA-II*. IEEE Transactions on Evolutionary Computation 6(2), 2002.
- J. A. Brambila-Hernández et al. *Novel Decomposition-Based Multi-objective Evolutionary Algorithm Using Reinforcement Learning Adaptive Operator Selection (MOEA/D-QL)*. Studies in Computational Intelligence, 2024.
- H. Guo, S. Ma, Z. Huang, Y. Hu, Z. Ma, X. Zhang, Y.-J. Gong. *Reinforcement Learning-Based Self-Adaptive Differential Evolution through Automated Landscape Feature Learning*. GECCO '25, ACM, 2025. doi:10.1145/3712256.3726309.
- H. Guo, Y. Ma, Z. Ma, J. Chen, X. Zhang, Z. Cao, J. Zhang, Y.-J. Gong. *Deep Reinforcement Learning for Dynamic Algorithm Selection: A Proof-of-Principle Study on Differential Evolution* (RL-DAS). IEEE Transactions on Systems, Man, and Cybernetics: Systems, 2024. arXiv:2403.02131. ([guo_2024.pdf](papers/guo_2024.pdf))
- H. Y. Jeong, B. D. Song. *Meta-learning-based adaptive operator selection for traveling salesman problem*. Applied Soft Computing 185:113930, 2025. ([jeong_song_2025.pdf](papers/jeong_song_2025.pdf))
- M. Sharma, A. Komninos, M. López-Ibáñez, D. Kazakov. *Deep reinforcement learning based parameter control in differential evolution*. GECCO '19, 2019.
- F. Xue et al. *A decomposition-based multi-objective evolutionary algorithm with Q-learning for adaptive operator selection*. The Journal of Supercomputing, 2024.
- D. Ma et al. *Reward-Guided Grouping-Linked Mutation for Large-Scale Multi-Objective Evolutionary Optimization*. DOCS, 2026.
- S. Shao et al. *Deep reinforcement learning assisted automated guiding vector selection for large-scale sparse multi-objective optimization*. Swarm and Evolutionary Computation, 2024.
- S. Shao et al. *Deep Reinforcement Learning-Assisted Automated Operator Portfolio for Constrained Multi-Objective Optimization*. IEEE Transactions on Emerging Topics in Computational Intelligence, 2026.
- F. Tahernezhad-Javazm et al. *R2 Indicator and Deep Reinforcement Learning Enhanced Adaptive Multi-Objective Evolutionary Algorithm*. arXiv:2404.08161, 2024.
- S. Yin, Z. Xiang. *Adaptive operator selection with dueling deep Q-network for evolutionary multi-objective optimization*. Neurocomputing 581:127491, 2024.
- F. Ming et al. *Automated Configuration of Evolutionary Algorithms via Deep Reinforcement Learning for Constrained Multiobjective Optimization*. IEEE Transactions on Cybernetics, 2025.
- C.-J. Tsai, T.-C. Chiang. *Deep Reinforcement Learning Based Environmental and Mating Selection for Evolutionary Multi-objective Optimization*. GECCO '26, 2026. doi:10.1145/3795095.3805102.
- Z. Hu et al. *Deep reinforcement learning assisted co-evolutionary differential evolution for constrained optimization*. Swarm and Evolutionary Computation, 2023.
- T. Zhou et al. *Parameter Control Framework for Multiobjective Evolutionary Computation Based on Deep Reinforcement Learning*. International Journal of Intelligent Systems, 2024. doi:10.1155/2024/6740701.
- H. Zhao, X. Huang, G. Liu, Z. Li, F. Chen, G. Lu. *Learning-based multi-objective hyper-heuristic algorithm for reconfigurable assembly line scheduling problems*. PLoS One 21(5): e0348884, 2026. doi:10.1371/journal.pone.0348884.
- J. Demšar. *Statistical Comparisons of Classifiers over Multiple Data Sets*. Journal of Machine Learning Research 7:1–30, 2006.
- A. Benavoli, G. Corani, F. Mangili. *Should we really use post-hoc tests based on mean-ranks?* Journal of Machine Learning Research 17, 2016. arXiv:1505.02288.
- J. Carrasco, S. García, M. M. Rueda, S. Das, F. Herrera. *Recent trends in the use of statistical tests for comparing swarm and evolutionary computing algorithms: Practical guidelines and a critical review*. Swarm and Evolutionary Computation 54:100665, 2020. doi:10.1016/j.swevo.2020.100665.
- F. Campelo, E. F. Wanner. *Sample size calculations for the experimental comparison of multiple algorithms on multiple problem instances*. Journal of Heuristics 26:851–883, 2020. doi:10.1007/s10732-020-09454-w.
- S. Holm. *A Simple Sequentially Rejective Multiple Test Procedure*. Scandinavian Journal of Statistics 6:65–70, 1979.
- N. Hansen, A. Auger, D. Brockhoff, T. Tušar. *Anytime Performance Assessment in Blackbox Optimization Benchmarking*. IEEE Transactions on Evolutionary Computation 26:1293–1305, 2022. doi:10.1109/tevc.2022.3210897.
- M. López-Ibáñez, T. Stützle. *Automatically improving the anytime behaviour of optimisation algorithms*. European Journal of Operational Research 235(3), 2014.

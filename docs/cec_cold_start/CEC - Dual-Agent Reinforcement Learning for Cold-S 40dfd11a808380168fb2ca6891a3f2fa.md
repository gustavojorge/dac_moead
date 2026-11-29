# CEC - Dual-Agent Reinforcement Learning for Cold-Start Mitigation in Dynamic MOEA/D Configuration

Created: November 3, 2026 12:32 AM

### 1. Problema de Pesquisa & Hipótese Central

Na Configuração Dinâmica de Algoritmos (DAC) via Aprendizado por Reforço Profundo  em otimização evolutiva, as abordagens existentes sofrem com o **problema do cold-start** (o *Replay Buffer* inicia completamente vazio) [1-yousif.pdf, tian.pdf]. A literatura tradicional contorna isso usando **exploração aleatória inicial (random warm-up)**, o que desperdiça avaliações de função nas gerações iniciais com decisões cegas [1-yousif.pdf].

> **Pergunta de Pesquisa:** *"A mitigação do cold-start por meio de um controlador Dual-Agent melhora o desempenho de convergência e a qualidade da Fronteira de Pareto na Configuração Dinâmica de componentes estruturais do MOEA/D em comparação ao warm-up aleatório?"*
> 

**Hipótese:** A introdução do **Agente Tabular $O(1)$ na Geração 0** provê tomadas de decisão informadas desde o primeiro passo, eliminando o custo de oportunidade da exploração aleatória e alimentando o *Replay Buffer* com transições de qualidade antes da transição suave para a Dueling DDQN [1-yousif.pdf].

**Contribuição Inédita do CEC:** Somos os primeiros a investigar a contribuição causal da resolução do cold-start via controle Dual-Agent na Configuração Dinâmica de Algoritmos (DAC) para o MOEA/D [1-analise-arquitetural-yousif.md, 1-yousif.pdf, tian.pdf]. Além disso, seríamos os primeiros a fazer um estudo de ablação envolvendo a resolução do cold start.

### 2. Mapeamento da Literatura

**RQ1: Problema do Cold-Start em DAC Orientados por RL**
• **Pergunta:** *Como o problema do cold-start é formulado e abordado na Configuração Dinâmica de Algoritmos (DAC) orientada por Aprendizado por Reforço (RL) em Metaheurísticas e Algoritmos Evolutivos (EAs)?*
• **Resposta:** A literatura trata o *cold-start* predominantemente via exploração aleatória inicial (*random warm-up*) ou pré-treinamento *offline*. Ambos possuem limitações severas: o *warm-up* aleatório desperdiça uma parcela significativa do orçamento finito de Avaliações de Função (FEs)  com escolhas cegas no arranque, enquanto o pré-treinamento exige centenas de horas de computação prévia.

**RQ2: Arquiteturas Híbridas Dual-Agent (Tabular para Deep RL)**
• **Pergunta:** *Existem precedentes arquiteturais na literatura que empregam um esquema de controle cooperativo Dual-Agent ou RL híbrido para tomada de decisão instantânea no início da busca  para resolver o gargalo do cold-start?*
**• Resposta:** O único precedente formal da arquitetura Dual-Agent (Tabular Q-Learning + Deep RL) é o trabalho de Yousif et al. (2026) [1-yousif.pdf]. Contudo, sua aplicação foi estritamente restrita à otimização <u>mono-objetivo</u> e para a seleção dinâmica de metaheurísticas durante o processo evolutivo[1-yousif.pdf].

> Foi esse trabalho que apresentou inicialmente o conceito geral de Dual-Agent RL para resolver o cold start. O Yousif et al. (2026) usaram a combinação Tabular+DQN em um cenário mono-objetivo [1-yousif.pdf].
> 

**RQ3: Mitigação do Cold-Start em Algoritmos Evolutivos Multiobjetivo (MOEAs)**
• **Pergunta:** *Alguma das estratégias de mitigação do cold-start identificadas (como warm-up aleatório ou pré-treinamento offline) foi formalmente proposta, avaliada ou comparada em Algoritmos Evolutivos Multiobjetivo (MOEAs)?*
• **Resposta:** Nenhum trabalho em Algoritmos Evolutivos Multiobjetivo (MOEAs), como NSGA-II ou MOEA/D, utilizou um controlador Dual-Agent para mitigar o *cold-start*. Elas usam outras estratégias, *como warm-up aleatório ou pré-treinamento offline.*

**RQ4: Controle Dual-Agent Especificamente no MOEA/D Baseado em Decomposição**

- **Pergunta:** *Uma arquitetura de controle cooperativo Dual-Agent (com transição dinâmica de Q-Learning Tabular para Deep RL) já foi proposta ou implementada especificamente no MOEA/D?*
- Resposta: As abordagens de RL no MOEA/D utilizam apenas Single-DQN [tian.pdf], Q-Learning Tabular isolado ou *warm-up* cego [tian.pdf]. Não há registros da transição Tabular $\rightarrow$ Deep no MOEA/D.

**RQ5: Mitigação do Cold-Start na Configuração Dinâmica Estrutural (AAVS + AOS + AAFS)**
• **Pergunta:** *Algum framework de mitigação do cold-start foi aplicado à configuração dinâmica no MOEA/D — especificamente unindo a Adaptação Adaptativa de Vetores de Peso (AAVS), a Seleção Adaptativa de Operadores (AOS) e a Seleção Adaptativa de Funções de Agregação (AAFS)?*
• **Resposta:** O *warm-up* aleatório existente na literatura restringe-se à Seleção de Operadores (AOS). Não existe tratamento de *cold-start* para a Adaptação de Vetores de Peso (AAVS) nem para a atuação conjunta **AAVS + AOS**.

### O Quadro Comparativo dos Precedentes Mais Próximos

A tabela gerada pelo Consensus sintetiza o estado da arte e evidencia o *gap* exato que o seu artigo preenche:

| **Artigo** | **Framework Evolutivo** | **Mono vs. Multiobjetivo** | **Método de RL** | **Solução para *Cold-Start*** | ***Gap* / Lacuna vs. Nosso Dual-Agent MOEA/D** |
| --- | --- | --- | --- | --- | --- |
| **Yousif et al. (2026)** | Híbrido Walrus-Gazelle | Mono-objetivo | Tabular Q + DQN | Ênfase tabular inicial, transição gradual | **Não é MOEA/D; não atua sobre componentes estruturais (AOS-AAFS-AAVS).** |
| **Ming et al. (2024)** | CMOEAs (incluindo MOEA/D-DAE) | Multiobjetivo | DQN | Operadores aleatórios (*random warm-up*) | **Sem agente tabular; queima avaliações com escolhas aleatórias.** |
| **Zhou et al. (2024)** | Inclui R-MOEA/D | Multiobjetivo | Q-Learning Contínuo | Carrega política pré-treinada *offline* | **Conhecimento** **offline** **; sem transição de aprendizado** **online** **.** |
| **Sharma et al. (2019)** | Evolução Diferencial (DE) | Mono-objetivo | Double DQN | Treinamento *offline*, uso *online* | **Apenas AOS; sem MOEA/D.** |
| **Wang et al. (2024)** | MOEA Constrito | Multiobjetivo | Deep Q-Learning | Coleta de amostras em 2 estágios | **Sem transição entre aprendizado tabular e profundo.** |
| **Chu & Tian (2025)** | MOEA com Recomendação | Multiobjetivo | SARSA + Q-Learning | Transição de política por fases | **Ambos são algoritmos tabulares; sem Deep RL (DQN).** |

Selecionar vetores como operadores
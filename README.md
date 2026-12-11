# dac_moead — MOEA/D para o WFLOP offshore multiobjetivo

Implementação em C++17 do **MOEA/D** (Multi-Objective Evolutionary Algorithm based on Decomposition) para o **posicionamento de turbinas em parques eólicos offshore**, com dois objetivos: **minimizar o custo de fundação** e **maximizar a potência gerada**, com wake de Jensen/Park. As turbinas ocupam fundações discretas em zonas poligonais, ao lado de um parque já existente.

O código vem da branch [`moead-runner`](https://github.com/gustavojorge/MO_WFLOP-experiment-runner/tree/moead-runner) do MO_WFLOP-experiment-runner: só o MOEA/D, sem busca local e sem as versões híbridas.

> ### Nova fase: artigo do IEEE CEC
> Um agente de **Deep Reinforcement Learning** vai escolher, durante a execução, qual crossover e qual mutação aplicar (**Adaptive Operator Selection**). A contribuição central é a mitigação do **cold-start** por um controlador **Dual-Agent** (Q-learning tabular desde a geração 0, com transição suave para uma Dueling DDQN), validada por um estudo de ablação contra o warm-up aleatório.
> Plano completo: **[docs/cec_cold_start/roadmap_cec_drl_operators.md](docs/cec_cold_start/roadmap_cec_drl_operators.md)**.

---

## Início rápido

```bash
./makeall.sh                     # compila (g++ -std=c++17 -O2) → scripts/exe/moead

# instâncias: https://github.com/gustavojorge/MO_WFLOP-archive/tree/main/instances
# copie para <repo>/instances/ e crie o link que o código espera:
ln -s sites instances/site

cd scripts
./exe/moead A ../dataset/moead/A/1/                          # 30°, 10 m/s, onepoint, random
./exe/moead A ../dataset/moead/A/1/ 30 10 blockswap worst    # escolhe ângulo, vento e operadores
./batch.sh                                                   # lote: 299 instâncias × 6 configurações × 20 runs, em background
```

| Argumento | Valores |
|---|---|
| `<instância> <saída/>` | Pasta em `instances/site/`; prefixo de saída com barra final |
| `<ângulo> <vento>` | Graus e m/s (padrão 30 e 10) |
| `<crossover>` | `onepoint` (padrão), `blockswap`, `blockcopy` |
| `<mutação>` | `random` (padrão), `worst`, `movement` |
| `<semente>` | Inteiro; padrão: o relógio. Vai para o `log.txt` |
| `<controlador>` | `fixed` (padrão), `random` (sorteia um dos 9 pares a cada 2.000 avaliações), `dqn` (início aleatório + Double DQN) ou `dual` (Dual-Agent); os dois últimos precisam de Python com PyTorch ([guia_execucao.md](docs/guia_execucao.md#61-agente-em-python)) |

O resultado é o arquivo Pareto global, salvo em 25.000, a cada 50.000 avaliações até 300.000 e a cada 100.000 depois, em `dataset/result/<inst>/<configuração>/<run>/`, junto com o `decisions.csv` (estado, recompensa e par de cada decisão). Ao fim de cada instância, `dataset/result/<inst>/hv/` reúne o HV de cada execução a cada 2.000 avaliações, e `dataset/result/<inst>/igd/`, o IGD nos pontos de parada. O orçamento é de 1.000.000 avaliações (~4 min na instância A).

---

## Documentação

| Documento | Conteúdo |
|---|---|
| [docs/moead.md](docs/moead.md) | Decomposição, vetores de peso, Tchebycheff, vizinhança, $z^*$, substituição, arquivo Pareto e hiperparâmetros |
| [docs/wflop.md](docs/wflop.md) | Zonas e fundações, turbinas fixas e móveis, wake de Jensen/Park, invariantes de viabilidade e orçamento de avaliações |
| [docs/operadores_geneticos/operadores_geneticos.md](docs/operadores_geneticos/operadores_geneticos.md) | Os 3 crossovers e as 3 mutações do pool e as regras para operadores novos |
| [docs/guia_execucao.md](docs/guia_execucao.md) | Compilação, formato das instâncias, linha de comando, lotes, saídas e supercomputador |
| [docs/problemas_conhecidos.md](docs/problemas_conhecidos.md) | Bugs abertos e corrigidos, com o impacto de cada um sobre a fase DRL |
| [docs/cec_cold_start/roadmap_cec_drl_operators.md](docs/cec_cold_start/roadmap_cec_drl_operators.md) | MDP (estado, ação, recompensa), Dual-Agent, protocolo de ablação e roadmap técnico |
| [docs/discussao_reuniao.md](docs/discussao_reuniao.md) | Pontos em discussão: contagem de filhos idênticos e hiperparâmetros do Block Swap |

**Especificações dos operadores:** [Block Swap](docs/operadores_geneticos/block_swap_crossover/operador-block-swap-crossover.md) · [BlockCopy](docs/operadores_geneticos/block_copy_crossover/operador-blockcopy-crossover.md) · [Worst Turbine Mutation](docs/operadores_geneticos/worst_turbine_mutation/operador-worst-turbine-mutation.md) · [Movement Mutation](docs/operadores_geneticos/movement_mutation/operador-movement-mutation.md)

---

## Estrutura do repositório

```
.
├── makeall.sh                     # Compila src/moead e move o executável para scripts/exe/moead
├── scripts/
│   ├── batch.sh                   # Dispara lotes de instâncias em background (nohup)
│   ├── main.sh                    # Para cada instância do lote, roda as 6 configurações × 20 execuções
│   └── smaller_scripts/moead.sh   # Uma execução de uma configuração
├── dataset/
│   ├── result/<inst>/             # Saída dos lotes (não versionada): hv/, igd/, runs.csv e <configuração>/<run>/
│   └── reference/moead/           # Resultados de referência (A, 172, 240, 456), não comparáveis com o código atual
├── docs/                          # Documentação (tabela acima)
├── src/agent/agent.py             # Agente DRL (Double DQN, tabular e Dual-Agent) dos controladores dqn e dual
├── src/analysis/                  # Ferramentas em Python para rodar configurações, verificar o código e analisar os resultados
└── src/moead/
    ├── main.cpp                   # Ponto de entrada: lê a instância e chama moead()
    ├── instance_info.cpp          # Leitura da instância, curvas das turbinas, turbinas fixas
    ├── headers/                   # .h espelhando a árvore de src/
    └── src/
        ├── metaheuristics/moead/  # Laço principal e módulos (pesos, vizinhança, z*, Tchebycheff)
        ├── global_modules/        # Solução aleatória, funções objetivo, wake e operadores genéticos
        ├── adaptive_grid/         # Arquivo Pareto limitado com grid adaptativo
        └── instance_generation/   # Gerador de instâncias sintéticas (Python)
```

---

## Antes da fase DRL

Os problemas que bloqueavam o estudo de ablação já foram tratados: regra única para filhos idênticos ao pai (problema 10), cenários de vento do CEC 2026 (problema 1) e semente como argumento (problema 3). Para a normalização do Tchebycheff (problema 2), a proposta é manter o MOEA/D como está e normalizar só no agente (D5). Os detalhes e a ordem de correção estão em [docs/problemas_conhecidos.md](docs/problemas_conhecidos.md) e na fase 0 do [roadmap](docs/cec_cold_start/roadmap_cec_drl_operators.md#5-roadmap-técnico).

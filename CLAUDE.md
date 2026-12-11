# CLAUDE.md

Guia para trabalhar neste repositório. Detalhes completos do algoritmo, da modelagem e dos hiperparâmetros estão em [docs/](docs/) (índice no [README.md](README.md)); o plano da fase DRL está em [docs/cec_cold_start/roadmap_cec_drl_operators.md](docs/cec_cold_start/roadmap_cec_drl_operators.md).

## O que é

MOEA/D em C++17 para o WFLOP biobjetivo: posicionar turbinas eólicas offshore em fundações discretas, **maximizando** `fitness.first = −custo` e `fitness.second = potência`. O código fica em `src/moead/` (vindo da branch `moead-runner` do MO_WFLOP-experiment-runner) e não tem busca local nem versões híbridas.

## Comandos

```bash
./makeall.sh                                   # make rebuild em src/moead → scripts/exe/moead
make -C src/moead rebuild                      # só compila (gera src/moead/moead)

cd scripts
./exe/moead <inst> <saida/> [<angulo> <vento> [<onepoint|blockswap|blockcopy|uniform|windstrip> [<random|worst|movement> [<semente> [<fixed|random|dqn|dual>]]]]] # padrão: 30°, 10 m/s, onepoint, random, semente do relógio, controlador fixed
./batch.sh                                     # 299 instâncias × 6 configurações × 20 runs, lotes de 10 em nohup
```

Não há testes automatizados. Para validar uma mudança, compile e rode uma instância pequena (ex.: `A`) com orçamento reduzido.

## Entrada

O executável lê `../instances/` relativo ao **diretório de trabalho** (rodando de `scripts/`, é `<repo>/instances/`, que não é versionado). As instâncias estão em https://github.com/gustavojorge/MO_WFLOP-archive/tree/main/instances. Lá a pasta se chama `sites/`, mas o código lê `site/`; use `ln -s sites instances/site`.

- `instances/site/<inst>/availablePositions.txt` — `x y prof custo zona`: fundações candidatas num grid de ~160 m dentro dos polígonos das zonas (já sem buracos/estruturas), zona 1..3, ordenado por zona
- `instances/site/<inst>/fixed_wf.txt` — turbinas fixas (parque existente, "zona" seguinte às disponíveis)
- `instances/site/<inst>/turbines_per_zone.txt` — só para instâncias numéricas (A–J estão em `turbines_instace` em `instance_info.cpp`)
- `instances/wtg/NREL-15-240.txt` (móvel) e `NREL-10-179.txt` (fixa) — `vento potência Ct`
- `geometry.txt`, `info.json`, `plot.png` e `instances/wind/RVO_*.txt` existem, mas não são lidos pelo código

Os arquivos precisam terminar com quebra de linha: o loader faz `pop_back()` da última leitura duplicada.

## Arquitetura

- `main.cpp` — globais (`pareto`, `countRevalue`, `stop_criteria = 1000000`, `algorithm = "moead"`, `instance`, `root_folder`, `crossover_type`, `mutation_type`, `seed`, `controller_type`); lê `argv[1]`, `argv[2]`, `argv[5]` a `argv[8]` e chama `moead()`.
- `instance_info.cpp` — globais do problema: `foundations[z]`, `fixd`, `turbines_per_zone`, `num_zones`, `wind`, `angle`, `power`, `thrust_coef`. Lê `argv[3]`/`argv[4]` (ângulo/vento) só se `argc >= 5`.
- `src/global_modules/generate_initial_population/generate_random_solution/generate_rSolution.cpp` — solução aleatória, `calculate_cost`, `calculate_power` e `calculate_interference` (wake de Jensen com soma quadrática).
- `src/metaheuristics/moead/` — `moead.cpp` (laço principal) e `modules/` (pesos, vizinhança, z*, Tchebycheff, `controller.cpp` e `search_state.cpp`). O `search_state.cpp` calcula, a cada decisão, o HV do arquivo com os limites exatos da instância (D5), a recompensa (ΔHV) e as 5 features do estado (D22, com os contadores de janela de `evaluation.cpp`); o `moead.cpp` grava tudo em `decisions.csv`. A medição não usa números aleatórios: com a mesma semente, os resultados não mudam.
- `src/global_modules/genetic_operators/` — `crossover.cpp` (um ponto), `block_swap_crossover.cpp` (retângulo, Tran et al. 2013), `block_copy_crossover.cpp` (padrão do doador transladado, Mayo & Zheng 2015), `wind_strip_crossover.cpp` (Block Swap numa faixa paralela ao vento, D25), `uniform_crossover.cpp` (genes comuns aos pais, fora dos experimentos), `mutation.cpp`, `worst_turbine_mutation.cpp` e `movement_mutation.cpp` (os únicos compilados). A tabela `operators.cpp` numera os 5 crossovers e as 3 mutações (`CROSSOVER_NAMES`, `MUTATION_NAMES`) e os aplica por índice (`apply_crossover`, `apply_mutation`; as mutações recebem o peso do custo e só a `worst` o usa). O `moead.cpp` pede o par `(crossover, mutação)` ao controlador (`modules/controller.cpp`) no início da execução e a cada `DECISION_INTERVAL` = 2.000 avaliações (na primeira geração que completa o intervalo). Controladores (`argv[8]`): `fixed` (padrão; usa `crossover_type` de `argv[5]` e `mutation_type` de `argv[6]`), `random` (sorteio uniforme entre os 9 pares dos experimentos, D25; gerador próprio com semente `seed + 1`), `dqn` e `dual` (configurações 2 e 3: o `controller.cpp` abre `src/agent/agent.py` por fork/exec e troca uma linha por decisão pelo pipe; o agente devolve o índice do par em `experiment_pairs` e quem decidiu, gravado na coluna `decided_by` do `decisions.csv`). As mutações: `mutation.cpp` (turbina sorteada) ou `worst_turbine_mutation.cpp` (pior turbina em custo ou potência, Ju & Liu 2019), que recebe o peso do custo `lambda_vector[i].first` como probabilidade do foco, ou `movement_mutation.cpp` (passo local para uma das k = ⌊fundações / turbinas⌋ fundações livres mais próximas, Tran et al. 2013).
- `src/adaptive_grid/` — `BoundedParetoSet` (arquivo global, máx. 300, grid adaptativo).
- `src/utils/` não é compilado. O NSGA-II, a EP clássica (`updateEP`) e o `tch_vector`, que não eram usados, foram removidos. Os `.cpp` de `metafeatures/` foram removidos; restam os headers em `headers/metafeatures/` e os includes comentados em `headers/main.h`.
- Headers ficam em `headers/` espelhando `src/`. Um `.cpp` novo precisa entrar em `SRC_FILES` no `Makefile`.
- `src/agent/agent.py` — agente em Python (PyTorch): Double DQN, agente tabular, buffer compartilhado e transição β(t) para os controladores `dqn` e `dual` (decisões D7 a D16 e D22). Interpretador e caminho do script por `DAC_PYTHON` e `DAC_AGENT_SCRIPT` (padrão `python3` e `../src/agent/agent.py`, relativo a `scripts/`).
- `src/analysis/` — ferramentas em Python (não usadas na execução): `ablation.py` roda e analisa as configurações, `check_agent.py` e `check_search_state.py` verificam o agente e o estado, e `common.py` reúne compilação de cópias instrumentadas, limites da D5, HV a partir do `decisions.csv` e Wilcoxon pareado. Ver [src/analysis/README.md](src/analysis/README.md).
- Scripts: `batch.sh` → `main.sh` (6 configurações da D26 × 20 runs, pula as concluídas) → `smaller_scripts/moead.sh <inst> <run> <configuração>`, que grava em `dataset/result/<inst>/<configuração>/<run>/`. Ao fim de cada instância, `src/analysis/collect.py` gera `dataset/result/<inst>/hv/hv_<configuração>.csv` (linhas = execuções, colunas = HV a cada 2.000 avaliações) e `runs.csv`, e `src/analysis/igd.py` gera `dataset/result/<inst>/igd/igd_<configuração>.csv` (linhas = execuções, colunas = os 14 pontos de parada).

## Invariantes que precisam ser mantidas

- **Contagem de avaliações**: toda avaliação passa por `evaluate_and_register` (`src/global_modules/evaluation/evaluation.cpp`), que calcula custo e potência, chama `pareto->adicionarSol` (e devolve se a solução entrou), incrementa `countRevalue`, salva o snapshot em 25.000, a cada 50.000 avaliações até 300.000 e a cada 100.000 depois (`is_snapshot`) e o layout quando `countRevalue >= stop_criteria`. A população inicial, já avaliada por `generate_solution`, usa só `register_evaluation`. Operador novo chama essas funções em vez de repetir o bloco. Filho com o mesmo layout de um dos pais não é avaliado (D17).
- **Representação**: `grid[z][p]` guarda o id da turbina ou `0` (vazio); `turbines[z][k].index` aponta para a fundação `p`. Os dois precisam ficar consistentes. Ids das móveis começam em `fixd.size()` e precisam ser únicos na solução (o wake ignora pares com o mesmo id). `Turbine::generated_power` é preenchido pelo `calculate_power` e só vale para soluções avaliadas; a Worst Turbine Mutation depende dele.
- **Viabilidade por construção**: número exato de turbinas por zona, uma turbina por fundação, sem troca de zona. Novos operadores precisam preservar isso (não há penalização).
- **Sentido dos objetivos**: tudo é maximização; z* é o máximo e as saídas escrevem `abs(custo)`.
- **Memória**: soluções são `new`/`delete` manuais. `ParetoSet::adicionarSol` copia a solução recebida e o arquivo é dono das cópias. `population` é `vector<Solution>` (valores): substituir um vizinho copia o filho.

## Armadilhas conhecidas


- Vento: o sorteio da rosa dos ventos está comentado em `instance_info.cpp`, e o executável sem os argumentos 3 e 4 usa 10 m/s e 30°. Nos lotes, o `moead.sh` lê o cenário de cada (instância, run) em `scripts/wind_scenarios.txt`, extraído dos logs do MOEA/D do artigo do CEC 2026. Os resultados de referência em `dataset/reference/moead/` (A, 172, 240, 456) usaram vento sorteado.
- Tchebycheff sem normalização (custo ~10⁷ vs potência ~10⁶).
- Semente: `argv[7]` (global `seed` em `main.cpp`) alimenta o `srand` de `instance_info.cpp` e o `mt19937` de `moead.cpp`; sem argumento, usa o relógio. Ela vai para o `log.txt`, e o `moead.sh` usa semente = número da execução. Todo gerador novo (inclusive os do agente) precisa partir dela.

A lista completa está em [docs/problemas_conhecidos.md](docs/problemas_conhecidos.md).

## Estilo de código

- Não adicionar comentários ou docstrings em código que não os tem.
- Seguir o estilo existente: funções livres, globais `extern` declaradas nos headers, `using namespace std`.

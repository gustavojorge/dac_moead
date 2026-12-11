# Ferramentas de análise

Scripts em Python para rodar configurações do MOEA/D, verificar o código e analisar os resultados. Nenhum deles é necessário para executar o algoritmo: a execução usa só [src/moead/](../moead/), [src/agent/agent.py](../agent/agent.py) e os scripts de [scripts/](../../scripts/).

Cada script copia `src/moead/` para a pasta de trabalho (`--out`), aplica nessa cópia as alterações de que precisa (o código do repositório não muda), compila, roda as execuções em paralelo e imprime as tabelas. `--analyze-only` refaz só a análise sobre uma pasta já rodada.

## Requisitos

- `g++` e `make`, como para compilar o projeto ([guia_execucao.md](../../docs/guia_execucao.md)).
- Python 3.8 ou mais recente. `check_agent.py` e os controladores `dqn` e `dual` precisam de PyTorch e NumPy ([requirements.txt](../agent/requirements.txt)).
- As instâncias do [MO_WFLOP-archive](https://github.com/gustavojorge/MO_WFLOP-archive/tree/main/instances), indicadas por `--instances-dir` ou pela variável `WFLOP_INSTANCES` (padrão: `<repo>/instances`).

## Scripts

| Script | Para que serve |
|---|---|
| [common.py](common.py) | Funções compartilhadas: compilar uma cópia com alterações e rodar as execuções; ler a instância, a curva da turbina (como o C++) e os cenários de vento; limites da instância (D5); HV, área sob a curva e HV num ponto da execução a partir do `decisions.csv` (D6); teste de Wilcoxon pareado |
| [collect.py](collect.py) | A partir dos `decisions.csv` e `log.txt` das execuções de uma instância, gera `dataset/result/<instância>/hv_<configuração>.csv` (linhas = execuções, colunas = HV a cada 2.000 avaliações) e `runs.csv` (semente, vento, estado de saída e duração de cada execução). O `main.sh` o chama ao fim de cada instância |
| [igd.py](igd.py) | Calcula o IGD e o IGD+ das frentes salvas nos 14 pontos de parada e gera `igd_<configuração>.csv` e `igdplus_<configuração>.csv` (linhas = execuções, colunas = pontos). A referência de cada execução são as não dominadas das frentes das 6 configurações nessa execução; os objetivos são normalizados pelos limites da instância no vento da execução (D5, D27). O `main.sh` o chama ao fim de cada instância |
| [ablation.py](ablation.py) | Roda e analisa as configurações da ablação (D19, D24) com o vento do CEC e semente = número da execução: área sob a curva até 30%, HV por ponto, comparações pareadas, quem decidiu e pares escolhidos por fase. `--configs` escolhe quais rodar, e as execuções já concluídas são mantidas |
| [check_agent.py](check_agent.py) | Verificação dos controladores `dqn` e `dual`: a mesma semente repete o `decisions.csv`, e quem decide em cada fase segue as D8, D13, D14 e D24 |
| [check_search_state.py](check_search_state.py) | Verificação do estado e da recompensa: recalcula em Python o HV, a recompensa e as features gravadas no `decisions.csv` |
| [operator_headroom.py](operator_headroom.py) | Os pares fixos dos experimentos (9 desde a D25) contra o sorteio uniforme no início da busca. Sustenta a D24 |
| [crossover_candidates.py](crossover_candidates.py) | Crossovers candidatos (`uniform`, `windstrip`) contra `onepoint` e `blockswap`, conferindo a viabilidade de todo layout avaliado. Sustenta a D25 |

## Exemplos

```bash
cd src/analysis
export WFLOP_INSTANCES=/caminho/para/MO_WFLOP-archive/instances

python3 ablation.py --out ../../dataset/pilot_phase5 --instances A --configs 3r_dual 2r_aquecimento_5
python3 ablation.py --out ../../dataset/pilot_phase5 --instances A --analyze-only
python3 check_agent.py --out /tmp/check_agent --instances A
```

## Pilotos antigos

Os pilotos que sustentaram as decisões D1 a D22 (pares de operadores, intervalo de decisão, limites da normalização, filho idêntico, BlockCopy e features do estado) foram removidos daqui, porque essas decisões estão fechadas e registradas em [decisoes.md](../../docs/cec_cold_start/decisoes.md). Eles continuam no histórico do git, no commit `67e016131` (pasta `experiments/pilots/`):

```bash
git show 67e016131:experiments/pilots/d1_operator_pairs.py
```

# Testes pilotos das decisões

Scripts que refazem os testes pilotos citados em [decisoes.md](../../docs/cec_cold_start/decisoes.md). Cada script copia `src/moead/` para a pasta de trabalho (`--out`), aplica a instrumentação nessa cópia (o código do repositório não é alterado), compila, roda as execuções em paralelo e imprime as tabelas da decisão.

Os pilotos usam as **instâncias de desenvolvimento** A e 240 (D19) e o vento fixo de 10 m/s e 30°, como nos testes originais.

## Requisitos

- `g++` e `make`, como para compilar o projeto ([guia_execucao.md](../../docs/guia_execucao.md)).
- Python 3.8 ou mais recente, sem bibliotecas externas.
- As instâncias do [MO_WFLOP-archive](https://github.com/gustavojorge/MO_WFLOP-archive/tree/main/instances): uma pasta com `site/` (ou `sites/`) e `wtg/`, indicada por `--instances-dir` ou pela variável `WFLOP_INSTANCES` (padrão: `<repo>/instances`).

## Pilotos

| Script | Decisões | O que mede | Execuções padrão | Tempo aproximado (12 núcleos) |
|---|---|---|---|---|
| [d1_operator_pairs.py](d1_operator_pairs.py) | D1, D2, D18 | Para os 9 pares fixos: taxa de sucesso de cada operador (filho vence ≥ 1 vizinho de $B(i)$ no $g^{te}$) por faixa de $\lambda_{i1}$ e quartil do orçamento, e HV final | 9 pares × 2 instâncias × 5 | ~50 min |
| [d3_decision_interval.py](d3_decision_interval.py) | D3, D4, D16 | Em 11 pontos da execução, o processo é duplicado (`fork`) e cada cópia aplica um par por 50 gerações a partir do mesmo estado: % de janelas com ΔHV = 0, concordância entre repetições e viés por K; fração de janelas "paradas" por ε e escala log, com as duas normalizações | 2 instâncias × 2 | ~10 min |
| [d5_normalization_bounds.py](d5_normalization_bounds.py) | D5 | Limites exatos da instância contra as frentes finais do piloto da D1; alternativa da população inicial com o arquivo do piloto da D3 | Usa as saídas da D1 e da D3 | segundos |
| [d17_identical_child.py](d17_identical_child.py) | D17 | Gerações completadas com 30 mil avaliações, com os crossovers antes (commit `5305949b4`) e depois da regra do filho idêntico | 2 crossovers × 1 instância × 1, nas duas versões | ~1 min |
| [d18_blockcopy.py](d18_blockcopy.py) | D18 | Turbinas alteradas, filhos iguais a um pai, dominância sobre a base, sucesso e HV final do BlockCopy contra `onepoint` e `blockswap`, com `random` | 3 crossovers × 2 instâncias × 3 | ~15 min |
| [d22_state_features.py](d22_state_features.py) | D21, D22 | Diversidade dos layouts da população ao longo da execução; por janela de 2.000 avaliações, as features do estado e as candidatas à feature 5 (taxa de entrada no arquivo, desvio do ΔHV): variação por fase, separação entre pares (η²), correlações e ganho na previsão da próxima recompensa | 6 pares × 2 instâncias × 1, mais 2 execuções com o controlador `random` por instância | ~15 min |

## Exemplos

```bash
cd experiments/pilots
export WFLOP_INSTANCES=/caminho/para/MO_WFLOP-archive/instances

python3 d1_operator_pairs.py --out /tmp/piloto_d1
python3 d3_decision_interval.py --out /tmp/piloto_d3
python3 d5_normalization_bounds.py --d1 /tmp/piloto_d1 --d3 /tmp/piloto_d3
python3 d17_identical_child.py --out /tmp/piloto_d17
python3 d18_blockcopy.py --out /tmp/piloto_d18                              # BlockCopy atual
python3 d18_blockcopy.py --out /tmp/piloto_d18b --destination base-turbine  # tentativa de correção
python3 d22_state_features.py --out /tmp/piloto_d22
```

Opções comuns: `--instances`, `--runs`, `--workers`, `--angle`, `--wind`, `--budget` (orçamento menor, só para verificar os scripts; os snapshots são gravados a cada 50 mil avaliações até 300 mil e a cada 100 mil depois) e `--analyze-only` (refaz só a análise sobre uma pasta já rodada).

## Verificações

| Script | O que confere |
|---|---|
| [check_agent.py](check_agent.py) | Fase 4: roda os controladores `fixed`, `dqn` e `dual` duas vezes com a mesma semente e confere que o `decisions.csv` se repete, que cada fase é decidida por quem as D8, D13 e D14 mandam (sorteio até 30% na `dqn`; tabular até o início do treino e DQN depois de 30% na `dual`; pares nunca usados primeiro no tabular) e o tempo em relação ao `fixed`. Padrão: A, 200 mil avaliações; precisa de PyTorch |
| [check_search_state.py](check_search_state.py) | Fase 2 do roadmap: grava o arquivo Pareto em cada decisão e recalcula em Python o HV, a recompensa, o contador de estagnação e as features 1 a 4 do `decisions.csv`; a taxa de entrada (feature 5) é conferida pela compatibilidade com o tamanho da janela. Padrão: A e 240, `onepoint` + `random` e `blockswap` + `worst`, controladores `fixed` e `random`, 200 mil avaliações |

## Diferenças em relação aos testes originais

- **Código atual.** Os testes da D1, D3, D4, D5 e D16 rodaram antes da regra do filho idêntico (D17). Com o código atual, o `onepoint` deixa de gastar avaliações com cópias de um pai, e os números podem mudar um pouco. Para repetir as condições originais, use um checkout anterior ao commit `1ccbc504c`.
- **Aleatoriedade.** Os pilotos originais rodaram antes da semente como argumento (problema 3 de [problemas_conhecidos.md](../../docs/problemas_conhecidos.md)), e os scripts não fixam semente: cada execução usa o relógio, e os números variam entre rodadas. As conclusões das decisões se apoiam nos padrões, não nos valores exatos.
- **HV.** As tabelas usam a normalização indicada em cada decisão: extremos das frentes observadas com ponto de referência 1,1 (D1, D3, D16, D18), ou os limites da instância da D5 com ponto de referência 1 (recalibração da D4).

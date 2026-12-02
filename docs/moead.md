# MOEA/D: decomposição e implementação

Como o MOEA/D funciona e como está implementado em [moead.cpp](../src/moead/src/metaheuristics/moead/moead.cpp). A modelagem do problema está em [wflop.md](wflop.md) e os operadores em [operadores_geneticos.md](operadores_geneticos/operadores_geneticos.md).

---

## 1. Decomposição em subproblemas escalares

O MOEA/D (Zhang e Li, 2007) transforma o problema biobjetivo em **N subproblemas escalares**. Cada subproblema $i$ tem um vetor de pesos $\lambda_i = (\lambda_{i1}, \lambda_{i2})$ e guarda **uma** solução. A população é o conjunto dessas N soluções.

Subproblemas com pesos próximos têm soluções ótimas próximas. Por isso cada subproblema troca informação só com os seus $T$ vizinhos no espaço dos pesos.

### 1.1 Vetores de peso $\lambda$

Implementação: [generate_weight_vectors.cpp](../src/moead/src/metaheuristics/moead/modules/generate_weight_vectors.cpp) (`build_weight_vector`).

Os N vetores são uniformes, com $\lambda_{i1} + \lambda_{i2} = 1$:

$$
\lambda_i = \left(\frac{i}{N-1},\; 1 - \frac{i}{N-1}\right), \quad i = 0, \dots, N-1
$$

$\lambda_{i1}$ é o peso do **custo** e $\lambda_{i2}$ o da **potência**. Com $N = 100$, o subproblema 0 só olha a potência e o 99 só olha o custo.

---

## 2. Função de agregação de Tchebycheff

Implementação: [tchebycheff.cpp](../src/moead/src/metaheuristics/moead/modules/tchebycheff.cpp) (`calculate_gte`).

$$
g^{te}(x \mid \lambda_i, z^*) = \max_{k \in \{1,2\}} \; \lambda_{ik} \cdot \left| f_k(x) - z^*_k \right|
$$

Quanto **menor** o $g^{te}$, melhor a solução para o subproblema $i$.

### 2.1 Sinais dos objetivos

Os **dois objetivos são maximizados** no código:

| Objetivo | Valor guardado | Sinal |
|---|---|---|
| $f_1$ | `fitness.first = −custo` | negativo |
| $f_2$ | `fitness.second = potência` | positivo |

Por isso $z^*$ é o **máximo** de cada objetivo: $z^*_1 = -\min(\text{custo})$ e $z^*_2 = \max(\text{potência})$. Como $z^*$ domina todas as soluções conhecidas, $|f_k(x) - z^*_k| = z^*_k - f_k(x) \geq 0$. O valor absoluto só deixa a fórmula correta para os dois sinais. Na prática:

- termo do custo: $\lambda_{i1} \cdot (\text{custo}(x) - \text{custo}_{\min})$;
- termo da potência: $\lambda_{i2} \cdot (P_{\max} - P(x))$.

### 2.2 Sem normalização

Os objetivos **não são normalizados**. O custo fica na ordem de $10^7$ e a potência na de $10^6$, então o termo do custo domina o `max` na maior parte dos pesos, e os subproblemas não se espalham uniformemente pela frente. É o problema 2 de [problemas_conhecidos.md](problemas_conhecidos.md), e ele afeta diretamente qualquer recompensa baseada em $g^{te}$ ([roadmap_cec_drl_operators.md](cec_cold_start/roadmap_cec_drl_operators.md)).

---

## 3. Vizinhança, ponto ideal e substituição

### 3.1 Vizinhança euclidiana $B(i)$

Implementação: [generate_neighborhood.cpp](../src/moead/src/metaheuristics/moead/modules/generate_neighborhood.cpp).

Para cada $\lambda_i$, os demais vetores são ordenados pela distância euclidiana a $\lambda_i$, e $B(i)$ recebe os $T = 10$ primeiros. **O próprio $i$ não entra em $B(i)$** (no artigo original, entra). $B(i)$ guarda só índices: os pais vêm de `population[k]` com $k \in B(i)$.

### 3.2 Ponto de referência ideal $z^*$

Implementação: [get_best_z_point.cpp](../src/moead/src/metaheuristics/moead/modules/get_best_z_point.cpp).

- **Inicialização**: máximo de cada objetivo na população inicial.
- **Atualização**: antes da substituição de cada subproblema, $z^*$ recebe o máximo de cada objetivo no **arquivo Pareto global** (e não só nos filhos).

### 3.3 Protocolo de substituição

Para cada $j \in B(i)$, primeiro com o filho 1 e depois com o filho 2:

$$
g^{te}(y \mid \lambda_j, z^*) \leq g^{te}(x_j \mid \lambda_j, z^*) \;\Rightarrow\; x_j \leftarrow y
$$

- A comparação usa `<=`: empate também substitui.
- **Não há limite `nr`** de substituições. Um filho bom pode ocupar até 10 subproblemas.
- `population` é `vector<Solution>` (valores): substituir **copia** o filho para `population[j]`. A solução do subproblema $j$ muda, e o peso $\lambda_j$ continua o mesmo.

---

## 4. Fluxo do algoritmo

```
1. Inicialização
   1.1 População inicial: N = 100 soluções aleatórias (create_initial_population)
       → cada uma é avaliada (100 avaliações) e enviada ao arquivo Pareto global
   1.2 Vetores de peso λ uniformes
   1.3 Vizinhança B(i): os T = 10 vetores mais próximos de λᵢ (sem incluir i)
   1.4 z* = (max f1, max f2) da população inicial

2. Enquanto countRevalue < 1.000.000:
   A cada 2.000 avaliações (no início da geração que completa o intervalo):
     o controlador escolhe o par (crossover, mutação)
   Para cada subproblema i = 0..N−1 (para se o orçamento acabar):
     2.1 Sorteia dois pais distintos k, l ∈ B(i)
     2.2 Com prob. 0,5: filho1 = crossover(k, l), filho2 = crossover(l, k)
         Com prob. 0,5 (um sorteio para os dois): mutação em filho1 e filho2
         (sem operador aplicado, os filhos são cópias dos pais e não há avaliação)
     2.3 Atualiza z* com o máximo de cada objetivo no arquivo Pareto global
     2.4 Para cada j ∈ B(i): substitui xⱼ se g_te(filho | λⱼ, z*) ≤ g_te(xⱼ | λⱼ, z*)
```

O par é escolhido por um controlador ([controller.cpp](../src/moead/src/metaheuristics/moead/modules/controller.cpp)): o `fixed` (padrão) usa o crossover e a mutação dos argumentos 5 e 6 a execução inteira, e o `random` sorteia um dos 6 pares dos experimentos a cada decisão ([guia_execucao.md](guia_execucao.md#3-linha-de-comando)). O agente de RL entra como mais um controlador ([roadmap_cec_drl_operators.md](cec_cold_start/roadmap_cec_drl_operators.md)).

---

## 5. Arquivo Pareto global (`BoundedParetoSet`)

Implementação: [BoundedParetoSet.cpp](../src/moead/src/adaptive_grid/BoundedParetoSet.cpp), [ParetoSet.cpp](../src/moead/src/adaptive_grid/ParetoSet.cpp).

A variável global `BoundedParetoSet * pareto` ([main.cpp](../src/moead/main.cpp)) faz o papel da **população externa (EP)** do MOEA/D. A EP clássica em [updateEP.cpp](../src/moead/src/metaheuristics/moead/modules/updateEP.cpp) existe, mas não é usada.

- **Toda avaliação** (população inicial, crossover, mutação) chama `pareto->adicionarSol(...)`. O resultado salvo do algoritmo é esse arquivo, e não a população.
- `adicionarSol` **copia** a solução recebida (o arquivo é dono das cópias) e devolve `true` se ela entrou. Ela é rejeitada se for dominada por ou igual a alguma solução do arquivo. As que ela domina são removidas.
- **Limite de 300 soluções** (`MAXARCSIZE`). Se o arquivo estiver cheio e a nova solução não dominar nenhuma, sai uma solução da célula mais populosa de um **grid adaptativo** de 32×32 células (5 bits por objetivo, [param.h](../src/moead/headers/adaptative_grid/param.h)).
- O arquivo é salvo em disco a cada 50.000 avaliações até 300.000 e a cada 100.000 depois ([guia_execucao.md](guia_execucao.md#5-saídas)).

O valor de retorno de `adicionarSol` é hoje ignorado pelos operadores, mas é o sinal mais barato de "o operador gerou uma solução não dominada" para a recompensa do agente.

---

## 6. Busca local Pareto

**Este repositório não tem busca local.** O código vem da branch [`moead-runner`](https://github.com/gustavojorge/MO_WFLOP-experiment-runner/tree/moead-runner) do MO_WFLOP-experiment-runner, que contém só o MOEA/D, sem busca local Pareto (PLS, Anytime-PLS) e sem as versões híbridas. Não existe opção de linha de comando para busca local, nem o modo `none`: toda melhoria vem dos operadores genéticos e da substituição de vizinhos.

Isso simplifica o escopo do agente de RL: a única decisão a aprender é qual operador aplicar.

---

## 7. Hiperparâmetros

| Parâmetro | Valor | Onde |
|---|---|---|
| Nº de subproblemas / tamanho da população (N) | 100 | `SIZE_OF_POPULATION` em [globals.h](../src/moead/headers/globals.h) |
| Tamanho da vizinhança (T) | 10 | `number_of_neighbors` em [moead.cpp](../src/moead/src/metaheuristics/moead/moead.cpp) |
| Probabilidade de crossover | 0,5 | `input_cross_prob` |
| Probabilidade de mutação | 0,5 (um sorteio para os dois filhos) | `input_mutation_prob` |
| Vetores de peso | Uniformes, $\lambda_i = (i/(N-1),\, 1 - i/(N-1))$ | `build_weight_vector` |
| Função de agregação | Tchebycheff, sem normalização | `calculate_gte` |
| Ponto de referência $z^*$ | Máximo de cada objetivo no arquivo Pareto, atualizado a cada subproblema | Passo 2.3 |
| Seleção de pais | Só da vizinhança $B(i)$ (sem cruzamento global) | Passo 2.1 |
| Substituição | Todos os vizinhos em que o filho é melhor ou igual (sem limite `nr`) | Passo 2.4 |
| Orçamento | 1.000.000 avaliações | `stop_criteria` em [main.cpp](../src/moead/main.cpp) |
| Tamanho máximo do arquivo Pareto | 300 | `MAXARCSIZE` em [BoundedParetoSet.h](../src/moead/headers/adaptative_grid/BoundedParetoSet.h) |
| Profundidade do grid adaptativo | 5 bits por objetivo (32×32 células) | [param.h](../src/moead/headers/adaptative_grid/param.h) |

Os parâmetros dos operadores estão em [operadores_geneticos.md](operadores_geneticos/operadores_geneticos.md#6-hiperparâmetros-dos-operadores), e os do vento e das execuções em [guia_execucao.md](guia_execucao.md).

---

## 8. Desvios do MOEA/D original

Não são bugs, mas valem registro:

- $B(i)$ exclui o próprio $i$; no artigo original, $i$ faz parte da própria vizinhança.
- Não há limite `nr` de substituições: fiel ao MOEA/D de 2007, mas reduz a diversidade (um bom filho pode virar 10 cópias).
- A EP é o arquivo Pareto limitado com grid adaptativo, e não a EP ilimitada do artigo.
- O `tch_vector` é calculado antes do laço principal, mas não é usado (problema 7 de [problemas_conhecidos.md](problemas_conhecidos.md)).

---

## Referências

- Q. Zhang, H. Li. *MOEA/D: A Multiobjective Evolutionary Algorithm Based on Decomposition*. IEEE Transactions on Evolutionary Computation 11(6), 2007.

# Operadores genéticos

Os operadores compilados no executável e as regras que todo operador precisa seguir. Nos experimentos, as ações são os 9 pares de `onepoint`, `blockswap` e `windstrip` com as três mutações (D25 de [decisoes.md](../cec_cold_start/decisoes.md), provisória); o BlockCopy e o `uniform` ficam implementados, mas fora (D18 e D25; resumo em [roadmap_cec_drl_operators.md](../cec_cold_start/roadmap_cec_drl_operators.md#2-formulação-como-mdp)).

| Tipo | Valor do argumento | Operador | Arquivo | Escopo espacial |
|---|---|---|---|---|
| Crossover | `onepoint` (padrão) | Crossover de um ponto | [crossover.cpp](../../src/moead/src/global_modules/genetic_operators/crossover/crossover.cpp) | Faixa 1D do vetor de fundações |
| Crossover | `blockswap` | Block Swap | [block_swap_crossover.cpp](../../src/moead/src/global_modules/genetic_operators/crossover/block_swap_crossover.cpp) | Retângulo 2D, mesma região |
| Crossover | `blockcopy` | BlockCopy | [block_copy_crossover.cpp](../../src/moead/src/global_modules/genetic_operators/crossover/block_copy_crossover.cpp) | Retângulo 2D, transladado |
| Mutação | `random` (padrão) | Realocação aleatória | [mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/mutation.cpp) | Zona inteira |
| Mutação | `worst` | Worst Turbine Mutation | [worst_turbine_mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/worst_turbine_mutation.cpp) | Zona inteira, turbina dirigida |
| Mutação | `movement` | Movement Mutation | [movement_mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/movement_mutation.cpp) | Local (k fundações livres mais próximas) |

Os três crossovers têm a assinatura `Solution (Solution&, Solution&)`. O MOEA/D gera dois filhos, `crossover(A, B)` e `crossover(B, A)`, e o filho é numerado com ids únicos em todo o parque. Todos os operadores avaliam a solução gerada, inserem no arquivo Pareto global e incrementam o contador de avaliações ([wflop.md](../wflop.md#7-orçamento-e-contagem-de-avaliações)).

---

## 1. Baseline: crossover de um ponto (`onepoint`)

Para cada zona:

1. Sorteia um ponto de corte $c$ sobre o vetor de fundações.
2. Copia do pai A todas as turbinas das posições $0..c$.
3. Percorre o pai B **do fim para o começo** (preenchimento reverso), adicionando as turbinas cujas posições ainda estão livres no filho, até atingir `turbines_per_zone[z]`.

O resultado sempre tem o número correto de turbinas por zona. Como o `availablePositions.txt` lista as fundações em varredura do grid (por coluna na instância A, por linha nas instâncias 240 e 10), o corte $0..c$ separa uma **faixa contígua** do parque: o filho é, grosso modo, um lado de A colado ao outro lado de B. O operador é 1D, mas esse efeito espacial depende da ordem do arquivo.

Se o filho sair com o mesmo layout de um dos pais, o operador devolve esse pai sem avaliar e sem contar no orçamento. A regra é a mesma nos três crossovers (D17 de [decisoes.md](../cec_cold_start/decisoes.md)).

---

## 2. Baseline: mutação por realocação aleatória (`random`)

Sorteia uma zona, uma fundação ocupada e uma livre, e move a turbina para a livre. É a fonte principal de **saltos longos** (passo mediano de 3 a 7 km) e, sozinha, a melhor mutação medida até agora ([movement_mutation/](movement_mutation/operador-movement-mutation.md#52-experimento-cada-mutação-sozinha)).

Entra em **laço infinito** se a zona sorteada não tiver fundação livre (problema 4 de [problemas_conhecidos.md](../problemas_conhecidos.md)).

---

## 3. Crossovers espaciais 2D

### 3.1 Block Swap (`blockswap`)

Adaptado do Block Swap Crossover de **Tran et al. (GECCO 2013)**, que o usam com coordenadas contínuas e distância mínima entre turbinas. Li, Özcan e John (2017) reutilizam o operador e entram como fonte secundária. Troca um **retângulo** do parque, em vez de uma faixa. O primeiro pai é a base e o segundo é o doador. Para cada zona:

1. Sorteia um retângulo R centrado numa turbina do doador, com largura e altura entre 10% e 50% das dimensões da zona (retângulo envolvente das fundações).
2. Separa as turbinas da base fora de R ($O_A$), as da base dentro de R ($I_A$) e as do doador dentro de R ($I_B$).
3. Aceita R só se $|I_B| \geq |I_A|$; senão, sorteia outro R, até 10 tentativas. Se nenhuma servir, a zona fica igual à da base.
4. O filho recebe $O_A \cup I_B$. As fundações de dentro e de fora de R são disjuntas, então não há conflito.
5. O excesso ($|I_B| - |I_A|$ turbinas) é retirado ao acaso entre as de $O_A$, para manter o bloco do doador intacto e o número exato de turbinas.

Toda turbina do filho vem de um dos pais e fica na mesma fundação, com o mesmo custo. Se o filho sair com o mesmo layout da base, ela é devolvida **sem nova avaliação**. Não há distância mínima, porque o problema não tem essa restrição. Especificação completa: [block_swap_crossover/](block_swap_crossover/operador-block-swap-crossover.md).

### 3.2 BlockCopy (`blockcopy`)

Adaptado do BlockCopy de **Mayo e Zheng (IEEE, 2015)**, que é mono-objetivo, contínuo e usa blocos fixos de 1 km × 1 km. **Copia um padrão de turbinas do doador para outro lugar** da base, mantendo a arrumação relativa entre elas. O primeiro pai é a base e o segundo é o doador. Para cada zona:

1. Sorteia a origem: um retângulo no doador, centrado numa turbina do doador, com largura e altura entre 10% e 50% das dimensões da zona.
2. Sorteia o destino: uma fundação qualquer da zona, diferente do centro da origem. O deslocamento é $\Delta$ = destino − centro da origem, em x e em y.
3. Remove da base as turbinas dentro do retângulo de destino (mesmo tamanho, centrado no destino).
4. Cola as turbinas do doador que estão na origem, cada uma deslocada por $\Delta$. As fundações formam um grid regular, então a posição deslocada cai exatamente sobre uma fundação. Se ela não existir (fora da zona) ou estiver ocupada, a turbina é descartada.
5. Acerta a quantidade como Mayo e Zheng: o excesso é removido ao acaso entre as turbinas que vieram da base (o padrão colado fica intacto); o déficit é preenchido em fundações livres sorteadas na zona.

$\Delta \neq 0$ garante que o BlockCopy nunca repete o Block Swap. O filho pode ter turbinas em fundações que não estavam em nenhum dos pais e, como o custo depende da fundação, o padrão colado preserva a configuração de wake, mas não o custo. Se o filho sair com o mesmo layout da base, ela é devolvida sem nova avaliação. Especificação completa: [block_copy_crossover/](block_copy_crossover/operador-blockcopy-crossover.md).

### 3.3 Faixa ao longo do vento (`windstrip`)

Variante do Block Swap (seção 3.1) em que a região trocada é uma **faixa paralela à direção do vento**, em vez de um retângulo alinhado aos eixos. O wake se propaga na direção do vento, então as turbinas que se afetam ficam na mesma faixa, e o filho herda de um só pai cada grupo que interage. A orientação pelo vento é adaptação nossa (D25). O primeiro pai é a base e o segundo é o doador. Para cada zona:

1. Sorteia uma turbina do doador e uma largura entre 10% e 50% da extensão da zona na direção perpendicular ao vento (ângulo do cenário da execução).
2. A faixa reúne as posições cuja distância à reta do vento que passa por essa turbina é no máximo metade da largura.
3. Aceita a faixa só se o doador tem pelo menos tantas turbinas dentro dela quanto a base; senão, sorteia outra, até 10 tentativas. Se nenhuma servir, a zona fica igual à da base.
4. O filho recebe as turbinas da base fora da faixa e as do doador dentro dela; o excesso é retirado ao acaso entre as de fora.

Como no Block Swap, toda turbina do filho fica na mesma fundação que tinha no pai, o número de turbinas por zona se mantém e o filho igual a um dos pais é devolvido sem nova avaliação (D17). Código: [wind_strip_crossover.cpp](../../src/moead/src/global_modules/genetic_operators/crossover/wind_strip_crossover.cpp).

### 3.4 Uniforme com genes comuns (`uniform`), fora dos experimentos

Mantém no filho as fundações ocupadas nos dois pais e sorteia as vagas restantes entre as que só um deles ocupa, como a *random respectful recombination* de Radcliffe para conjuntos de tamanho fixo. No piloto da D25 (instância A), perdeu para o `onepoint` com `random` (4 de 20 execuções, p = 0,004): gera muitos filhos diferentes, mas mistura turbinas sem respeitar a vizinhança espacial. Fica implementado ([uniform_crossover.cpp](../../src/moead/src/global_modules/genetic_operators/crossover/uniform_crossover.cpp)), mas fora das ações.

---

## 4. Mutações dirigidas e locais

As três mutações movem **uma** turbina de uma zona sorteada para uma fundação livre da mesma zona, o que preserva a cardinalidade. A diferença está em qual turbina é movida e até onde ela pode ir.

| | Passo mediano | Passo máximo | Papel |
|---|---|---|---|
| `random` | 3 a 7 km | Zona inteira | Exploração |
| `worst` | Zona inteira | Zona inteira | Exploração dirigida à pior turbina |
| `movement` | 0,5 a 0,7 km | ~2 a 4 km | Ajuste fino |

### 4.1 Por que não há mutação gaussiana

A mutação local implementada é a **Movement Mutation**, e não uma perturbação gaussiana ("jiggle"). Três variantes gaussianas foram avaliadas como candidatas ($\sigma$ = 100 m de Da Silva et al. 2025, $\sigma$ escalado pelo rotor e $\sigma$ proporcional ao raio das k fundações mais próximas), e nenhuma foi adotada: a de $\sigma$ = 100 m foi a pior na instância A, e a melhor delas depende de um fator escolhido à mão. Os dados estão em [movement_mutation/](movement_mutation/operador-movement-mutation.md#5-alternativas-avaliadas).

### 4.2 Movement Mutation (`movement`)

Adaptada da *Movement Mutation* de **Tran et al. (GECCO 2013)**, que desloca turbinas em coordenadas contínuas até a vizinha mais próxima no eixo. É a mutação **local**, que complementa a `random`:

1. Sorteia uma zona $z$ e calcula $k = \lfloor \text{fundações de } z / \text{turbinas de } z \rfloor$, a parcela de fundações de cada turbina.
2. Sorteia uma turbina da zona.
3. Move a turbina para uma fundação livre sorteada entre as $k$ fundações livres mais próximas dela.

O $k$ vem da instância (84 e 126 nas zonas da A, 51 na 240), então não há hiperparâmetro novo, e a mutação sempre move a turbina. Em soluções evoluídas, ela melhora o pai cerca de 3 vezes mais que a `random`, mas não a supera quando a substitui: por isso ela entra no pool como complemento. Especificação completa: [movement_mutation/](movement_mutation/operador-movement-mutation.md).

### 4.3 Worst Turbine Mutation (`worst`)

Adaptada da *relocation of the worst turbines* do AGA de **Ju e Liu (Applied Energy, 2019)**, que é mono-objetivo e move a turbina de menor potência. Na iteração do subproblema $i$:

1. Sorteia uma zona.
2. Com probabilidade $\lambda_{i1}$ (o peso do custo no subproblema), o foco é o **custo**; caso contrário, é a **potência**. Não há hiperparâmetro novo.
3. Escolhe a pior turbina da zona: a de fundação mais cara (custo) ou a de menor potência gerada com wake (potência). Se a pior em potência não sofrer wake, o foco passa para o custo.
4. Move essa turbina para uma fundação livre sorteada na mesma zona, mantendo o id.

A potência de cada turbina móvel fica em `Turbine::generated_power` depois do `calculate_power`, então achar a pior turbina não custa avaliação extra. Isso exige que a solução de entrada esteja avaliada, o que vale para os filhos do MOEA/D: ou vieram de um crossover avaliado, ou são cópias de pais avaliados. Especificação completa: [worst_turbine_mutation/](worst_turbine_mutation/operador-worst-turbine-mutation.md).

O "wake-deficit relocation" é este operador no foco em potência: a pior turbina em potência é a que mais sofre déficit de velocidade, porque todas as móveis têm a mesma curva.

---

## 5. Regras de preservação da viabilidade

Não há penalização: a viabilidade vem da construção ([wflop.md](../wflop.md#4-invariantes-de-viabilidade)). Um operador novo precisa:

1. **Manter a cota exata** `turbines_per_zone[z]` em cada zona. Os crossovers corrigem excesso ou déficit no fim (preenchimento reverso no `onepoint`, remoção aleatória no Block Swap, remoção e preenchimento no BlockCopy). As mutações movem, nunca criam ou removem.
2. **Agir zona a zona**, sem trocar turbinas de zona.
3. **Ocupar só fundações candidatas** e no máximo uma turbina por fundação.
4. **Manter `grid[z][p]` e `turbines[z][k].index` consistentes**, com ids únicos a partir de `fixd.size()`.
5. **Avaliar por `evaluate_and_register`**: a função ([evaluation.cpp](../../src/moead/src/global_modules/evaluation/evaluation.cpp)) calcula os objetivos, registra no arquivo, conta a avaliação e salva os snapshots. Filho com o mesmo layout de um dos pais não deve ser avaliado (D17). Um operador novo também precisa entrar na tabela de [operators.cpp](../../src/moead/src/global_modules/genetic_operators/operators.cpp).
6. **Gerenciar a memória** como o resto do código: soluções são `new`/`delete` manuais, e o arquivo Pareto é dono das cópias que recebe.
7. **Entrar no `Makefile`** (`SRC_FILES`), com o header em `headers/` espelhando `src/`.

---

## 6. Hiperparâmetros dos operadores

| Parâmetro | Valor | Onde |
|---|---|---|
| Operador de crossover | `onepoint` (padrão), `blockswap` ou `blockcopy` | 5º argumento, `crossover_type` em [main.cpp](../../src/moead/main.cpp) |
| Operador de mutação | `random` (padrão), `worst` ou `movement` | 6º argumento, `mutation_type` em [main.cpp](../../src/moead/main.cpp) |
| Block Swap: tamanho do retângulo | 10% a 50% da largura e da altura da zona | `BLOCK_SWAP_MIN_FRACTION`, `BLOCK_SWAP_MAX_FRACTION` |
| Block Swap: tentativas por zona | 10 | `BLOCK_SWAP_MAX_ATTEMPTS` |
| BlockCopy: tamanho do retângulo | 10% a 50% da largura e da altura da zona | `BLOCK_COPY_MIN_FRACTION`, `BLOCK_COPY_MAX_FRACTION` |
| Worst Turbine Mutation | 1 turbina; foco em custo com probabilidade $\lambda_{i1}$ | [worst_turbine_mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/worst_turbine_mutation.cpp) |
| Movement Mutation: alcance | As $k = \lfloor$fundações / turbinas$\rfloor$ fundações livres mais próximas, por zona | [movement_mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/movement_mutation.cpp) |

As faixas do Block Swap e do BlockCopy foram escolhidas sem calibração ([discussao_reuniao.md](../discussao_reuniao.md#2-o-block-swap-cria-hiperparâmetros-a-calibrar)).

---

## Referências

- R. Tran, J. Wu, C. Denison, T. Ackling, M. Wagner, F. Neumann. *Fast and effective multi-objective optimisation of wind turbine placement*. GECCO 2013. https://doi.org/10.1145/2463372.2463541
- W. Li, E. Özcan, R. John. *Multi-objective evolutionary algorithms and hyper-heuristics for wind farm layout optimisation*. Renewable Energy 105, 2017. https://doi.org/10.1016/j.renene.2016.12.022
- M. Mayo, C. Zheng. *BlockCopy-based operators for evolving efficient wind farm layouts*. IEEE, 2015 (evento, páginas e DOI a confirmar).
- X. Ju, F. Liu. *Wind farm layout optimization using self-informed genetic algorithm with information guided exploitation*. Applied Energy 248, 2019. https://doi.org/10.1016/j.apenergy.2019.04.084
- P. J. Clark, F. C. Evans. *Distance to nearest neighbor as a measure of spatial relationships in populations*. Ecology 35(4), 1954. Base do alcance da Movement Mutation (DOI a confirmar).
- Da Silva et al. *IEEE Access* 13, 2025. https://doi.org/10.1109/ACCESS.2025.3614516 (candidata gaussiana avaliada e descartada).

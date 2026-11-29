# Operador Movement Mutation no MoWFLOP

Este documento descreve o operador **Movement Mutation** como foi implementado neste repositório: de onde ele vem, o que mudou na adaptação, as decisões tomadas, as alternativas comparadas e como ele foi validado.

Implementação: [movement_mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/movement_mutation.cpp).

> **Base bibliográfica.** O operador é baseado na **Movement Mutation de Tran et al. (2013) [1]**, seção 3.1 e Algoritmo 2, cujo PDF é [tran.pdf](tran.pdf). É o mesmo artigo do Block Swap Crossover. O que foi mantido do artigo e o que foi adaptado está na seção 2, e a referência completa está na seção 11.

---

## 1. O que Tran et al. (2013) propuseram [1]

### 1.1 Motivação

> *"Mutation operators should do local changes to the current solution, i.e. the placement of the turbines on the given area of land."* (seção 3.1)

A mutação do Tran é uma perturbação **local**: a turbina se desloca pouco, e o resto do layout fica como está.

### 1.2 O operador no artigo

As turbinas têm coordenadas contínuas, e há uma distância mínima de segurança entre elas. Para cada turbina sorteada (Algoritmo 2):

1. Sorteia o eixo do movimento, horizontal ou vertical.
2. Procura, numa faixa em torno desse eixo, as turbinas mais próximas nos dois sentidos.
3. O alcance do movimento vai até essas vizinhas, descontada a distância de segurança.
4. Move a turbina para uma posição sorteada dentro desse alcance.

> *"The distance and direction of the movement is determined randomly, subject to constraints. In order to ensure that the solution remains feasible, the maximum distance that the wind turbine can move in each direction is computed."* (seção 3.1)

### 1.3 Cenário e parâmetros do artigo

- Problema com três objetivos (produção, árvore geradora mínima dos cabos e área do fecho convexo), com NSGA-II, SPEA2 e IBEA.
- A mutação é aplicada com pm = 0,7 e move **5% das turbinas** a cada aplicação. Os autores dizem que os dois valores foram "chosen based on initial testing".
- O artigo **não compara a Movement Mutation com outra mutação**. Os resultados avaliam o algoritmo inteiro, não o efeito isolado do operador.

---

## 2. Adaptação ao nosso problema

### 2.1 O que mantemos do Tran

- **Movimento local:** uma turbina sorteada vai para uma posição sorteada dentro de um alcance limitado.
- **O resto do layout fica intacto.**
- **Viabilidade por construção:** o operador nunca gera uma solução inviável, então não precisa de reparo nem de penalidade.

### 2.2 O que adaptamos

| | Tran et al. (2013) | Nossa versão |
|---|---|---|
| Espaço | Contínuo | Fundações discretas |
| Turbinas movidas | 5% das turbinas | **1**, como as mutações `random` e `worst` |
| Direção | Eixo X ou Y | Qualquer direção |
| Alcance | Até a vizinha mais próxima no eixo, descontada a distância mínima | As **k fundações livres mais próximas**, com k = ⌊fundações da zona / turbinas da zona⌋ |
| Zonas | Uma área única | Uma zona sorteada; a turbina não troca de zona |

### 2.3 Por que o alcance não segue o artigo

O alcance do Tran depende da distância mínima entre turbinas. Como as turbinas nunca ficam coladas, sempre sobra espaço para mover. **No nosso problema não há distância mínima:** o grid de fundações tem ~160 m, menos que o rotor de 240 m, e duas fundações vizinhas podem receber turbinas.

Antes da regra do k, testamos um alcance que depende da vizinha, o mais próximo do artigo: a turbina ia para uma fundação livre sorteada a até a distância da turbina mais próxima (regra `nn`, versão que esteve no commit `89e69d8da`). Ela falhou nos layouts evoluídos, em que as turbinas ficam coladas, porque as fundações baratas são vizinhas entre si:

| Arquivo Pareto gerado com a regra `nn` (50 mil avaliações) | Raio típico | Mutações sem destino |
|---|---|---|
| A, terço mais barato | 132 m | 31% |
| A, terço mais potente | 355 m | 18% |
| 240, terço mais barato | 320 m | 43% |
| 240, terço mais potente | 358 m | 20% |

- Turbina colada tem raio de 1 fundação: ou não se move, ou anda ~160 m, menos que o rotor, e continua na esteira.
- O operador aproximava turbinas com facilidade, mas quase não as afastava. Com o tempo, o layout ficava mais agrupado que com a `random`.

Com a regra do k, o alcance depende só da instância. A turbina colada anda o mesmo que as outras, e a mutação sempre acha destino.

### 2.4 Inconsistências corrigidas da versão anterior deste documento

- A versão anterior verificava uma distância mínima σ entre turbinas. **Ela não existe no nosso código**, conforme o README.
- O raio `R_local = 2,5σ a 3,5σ` não vem do Tran e criaria um parâmetro a calibrar.
- O código C++ de referência usava estruturas (`foundation_idx`, `InstanceInfo`, `min_distance_sigma`) que não são as do repositório.
- O documento citava Li et al. (2016) e Manikowski et al. (2021) sem os PDFs na pasta. As citações foram retiradas.

---

## 3. Algoritmo

Interface: `void movement_mutation(Solution &solution)`. Ela altera a solução no lugar, avalia e conta, como o [mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/mutation.cpp). No MOEA/D, é chamada nos dois filhos, como as outras mutações.

1. **Zona:** sorteia uma zona z com τ_z turbinas e n_z fundações. Se não houver turbina ou fundação livre, a solução fica como está.
2. **k:** `k = min(⌊n_z / τ_z⌋, n_z − τ_z)`. O segundo termo só pesa numa zona com uma turbina, em que há menos de n_z fundações livres.
3. **Turbina:** sorteia uma turbina T da zona.
4. **Alcance:** calcula a distância r de T até a k-ésima fundação livre mais próxima.
5. **Destino:** sorteia uma fundação livre a até r de T. Empates na distância r podem deixar o conjunto um pouco maior que k.
6. **Movimento:** libera a fundação de origem, ocupa o destino com o mesmo id e atualiza `index`, `x` e `y` da turbina.
7. **Avaliação:** calcula custo e potência, insere no arquivo Pareto, incrementa `countRevalue` e salva os snapshots.

### 3.1 Exemplo (k = 8)

```
 antes              8 livres mais próximas (x)      depois
 . . . . . .        . . . . . .                     . . . . . .
 . . . . . .        . x x x . .                     . . . . . .
 . . T A . .        . x T A . .                     . . . A . .
 . . . . . .        . x x x . .                     . . . T . .
 . . . . . .        . . x . . .                     . . . . . .
```

A fundação de A está ocupada e não entra na lista. A lista pula para a próxima livre.

### 3.2 Garantias

- **Cardinalidade:** uma turbina sai e uma entra na mesma zona.
- **Uma turbina por fundação:** o destino está sempre livre.
- **Ids:** a turbina mantém o id, então não há repetição.
- **Sempre move:** toda zona com fundação livre tem pelo menos k fundações livres, porque n_z − τ_z ≥ k.
- **1 avaliação por chamada.**

---

## 4. Por que k = fundações / turbinas

A regra do k é uma adaptação nossa. Não conhecemos trabalho de WFLOP que defina o alcance da mutação dessa forma. A justificativa tem três partes:

1. **O princípio vem do Tran.** No artigo, o alcance do movimento é limitado pela turbina vizinha. Mantemos esse princípio.
2. **Trocamos a distância observada até a vizinha pela distância esperada.** A distância observada degenera quando não há distância mínima (seção 2.3). Para pontos distribuídos ao acaso com densidade ρ, a distância média ao vizinho mais próximo é 1 / (2√ρ) (Clark e Evans, 1954 [4]). Numa zona de área A_z com τ_z turbinas, ρ = τ_z / A_z.
3. **O k traduz essa escala em fundações.** Se as turbinas fossem espalhadas por igual, cada uma ficaria com a área A_z / τ_z, ou seja, com ⌊n_z / τ_z⌋ fundações. O raio do círculo com essa área é √(A_z / (π·τ_z)) = 1/√(πρ), cerca de 1,13 vez a distância de Clark e Evans. O passo da mutação fica, então, da ordem da distância esperada até a vizinha na densidade da instância.

Para que o raio fosse exatamente o de Clark e Evans, bastaria usar k = ⌊(π/4) · n_z / τ_z⌋. Mantivemos n_z / τ_z, que é a parcela de fundações de cada turbina e foi a versão testada.

| Zona | Fundações | Turbinas | k |
|---|---|---|---|
| A, zona 1 | 2187 | 26 | 84 |
| A, zona 2 | 1009 | 8 | 126 |
| 240 | 3972 | 77 | 51 |

| Instância | Passo mediano (layouts aleatórios) | Passo mediano (layouts evoluídos) | Passo máximo observado |
|---|---|---|---|
| A | 660 m | 723 m | 3,8 km |
| 240 | 506 m | 578 m | 2,4 km |

O que dá para defender: o alcance não depende do layout atual, nenhum número foi escolhido à mão e a mutação nunca fica sem efeito. O que não dá para dizer: que esse é o alcance ótimo.

---

## 5. Alternativas avaliadas

### 5.1 Candidatas

| Candidata | Fonte | Por que não foi escolhida |
|---|---|---|
| Gaussiana com σ = 100 m | Da Silva et al. (2025), [da_silva.pdf](da_silva.pdf) e [descrição](operador-gaussian-mutation-dasilva.md) | O σ foi escolhido por busca em grade (50, 100 ou 150 m) num problema mono-objetivo e contínuo, com rotor de 130 m. No nosso grid de 160 m, a turbina quase sempre anda 1 fundação. O artigo afirma que a mutação gaussiana é melhor que a padrão, mas não compara as duas. |
| BlockCopy Mutation | Mayo e Zheng (2015), [mayo_zheng.pdf](mayo_zheng.pdf) e [descrição](operador-blockcopy-mutation.md) | Mexe num bloco inteiro e repara o resto, então não é local. Sobrepõe-se ao BlockCopy Crossover, que já está implementado. |
| Movement com raio até a vizinha (`nn`) | Tran et al. (2013), mais próxima do artigo | Falhou nos layouts evoluídos (seção 2.3). |

### 5.2 Experimento: cada mutação sozinha

MOEA/D com crossover `onepoint`, 1 milhão de avaliações, 10 execuções por variante e vento padrão (10 m/s, 30°). O hipervolume foi normalizado pelas fronteiras finais de todas as execuções de cada instância, com ponto de referência 1,1. Maior é melhor.

| Variante | O que é | HV na A | HV na 240 |
|---|---|---|---|
| `random` | Mutação atual | **1,089** | **0,894** |
| `nn` | Movement com raio até a vizinha | 1,058 | 0,786 |
| `k` | **Movement com as k mais próximas (implementada)** | 1,077 | 0,787 |
| `g100` | Gaussiana com σ = 100 m (Da Silva literal) | 1,033 | 0,766 |
| `g185` | Gaussiana com σ = 100 × 240/130 m (escalado pelo rotor) | 1,038 | 0,774 |
| `gk` | Gaussiana com σ = 0,6 × raio das k mais próximas | 1,086 | 0,800 |

Com o teste de Mann-Whitney bilateral:

- **Nenhuma mutação local superou a `random` quando a substitui.** Na 240, todas perderam (p = 0,0002): pararam em ~160 M de custo, contra 151,5 M da `random`. Na A, só a `gk` empatou (p = 0,38).
- **O σ do Da Silva (`g100`) foi o pior** na A, abaixo da `k` (p = 0,0002). Escalar pelo rotor (`g185`) não resolveu.
- **A `gk` ganhou da `k` na A** (p = 0,045) e empatou na 240 (p = 0,16). Mas o fator 0,6 foi escolhido para igualar o passo mediano das duas, então ele é um parâmetro, e a cauda da normal produz saltos de até ~5 km, que é o papel da `random`.
- **A `k` ganhou da `nn` na A** (p = 0,014) e empatou na 240.

O resultado é esperado: no nosso MOEA/D, a mutação é quase a única fonte de saltos longos. Por isso a `movement` não deve substituir a `random`, e sim complementá-la (seção 6).

### 5.3 Efeito por mutação em soluções evoluídas

Cada variante foi aplicada às soluções de um arquivo Pareto gerado com a `random` (200 mil avaliações):

| Variante | Filho domina o pai (A) | Filho domina o pai (240) | Filho entra na fronteira (240) |
|---|---|---|---|
| `random` | 0,44% | 1,0% | 12,4% |
| `k` | 1,41% | 3,4% | 14,2% |
| `g100` | 3,51% | 8,7% | 21,2% |

Passos curtos melhoram o pai com mais frequência, mas pouco. A variação mediana da potência foi de 0,15% na `g100`, contra 0,42% na `k` e 1,8% na `random` (240). Esse número sozinho não prediz o hipervolume final (seção 5.2).

---

## 6. Papel no seletor adaptativo

O objetivo não é substituir a `random`. Um modelo de aprendizado vai alternar entre os operadores de mutação e de crossover ao longo das gerações. A `movement` foi escolhida por complementar bem a `random`:

| | Passo mediano | Passo máximo | Papel |
|---|---|---|---|
| `random` | 3 a 7 km | Zona inteira | Exploração |
| `worst` | Zona inteira | Zona inteira | Exploração dirigida à pior turbina |
| `movement` | 0,5 a 0,7 km | ~2 a 4 km | Ajuste fino |

- Os papéis são distintos, o que facilita o aprendizado do seletor.
- Em soluções evoluídas, ela melhora o pai cerca de 3 vezes mais que a `random` (seção 5.3).
- Nunca deixa de mover a turbina, então toda chamada dá sinal de recompensa ao seletor.

### 6.1 Experimento: mistura fixa com a `random`

Antes do seletor, testamos uma mistura fixa (`mix`): a cada chamada de mutação, sorteia-se a `random` ou a `movement`, com 50% cada. A configuração foi a mesma da seção 5.2, com 10 execuções por variante. O hipervolume foi normalizado pelas fronteiras finais destas 30 execuções de cada instância, então os valores não são comparáveis com os da seção 5.2.

| Variante | HV na A, 100 mil | HV na A, 1 milhão | HV na 240, 100 mil | HV na 240, 1 milhão |
|---|---|---|---|---|
| `random` | 1,026 | 1,091 | 0,782 | 0,899 |
| `movement` | 0,995 | 1,073 | 0,726 | 0,810 |
| `mix` | 1,025 | **1,096** | 0,777 | 0,898 |

Teste de Mann-Whitney bilateral, com o hipervolume ao fim de 1 milhão de avaliações:

| Comparação | A | 240 |
|---|---|---|
| `mix` vs `random` | p = 0,16 (mediana 1,097 vs 1,089) | p = 0,91 (mediana 0,898 vs 0,898) |
| `mix` vs `movement` | p = 0,0002 | p = 0,0002 |
| `movement` vs `random` | p = 0,0002 | p = 0,0002 |

- **Trocar metade das mutações pela `movement` não custou nada.** A `mix` empatou com a `random` nas duas instâncias, embora a `movement` sozinha perca dela com folga.
- **Na A, a mistura tende a ser melhor no fim da busca** (mediana 1,097 contra 1,089 com 1 milhão de avaliações), mas não no começo (1,023 contra 1,028 com 100 mil). Isso combina com o papel de ajuste fino, mas a diferença não é significativa com 10 execuções.
- **A mistura alcançou os mesmos extremos da `random`:** custo mínimo de 50,57 M na A e 151,4 M na 240, contra ~51,0 M e ~159,6 M da `movement` sozinha. A metade `random` preserva a exploração.

Com uma proporção fixa, não houve ganho significativo. A complementaridade, se existir, deve aparecer quando o seletor puder usar a `movement` na fase em que ela ajuda.

---

## 7. Hiperparâmetros

| Parâmetro | Valor | Observação |
|---|---|---|
| Turbinas movidas | 1 | Como a `random` e a `worst` |
| Alcance | As k = ⌊n_z / τ_z⌋ fundações livres mais próximas | Vem da instância; não é calibrado |
| Probabilidade de mutação | 0,5, a do MOEA/D | A mesma das outras mutações |
| Escolha do operador | 6º argumento, `movement` | As três mutações rodam no mesmo binário |

---

## 8. Implementação

### 8.1 Arquivos

| Arquivo | Mudança |
|---|---|
| [movement_mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/movement_mutation.cpp) | Operador (novo) |
| [movement_mutation.h](../../src/moead/headers/global_modules/genetic_operators/movement_mutation.h) | Header (novo) |
| [Makefile](../../src/moead/Makefile) | Novo arquivo em `SRC_FILES` |
| [main.cpp](../../src/moead/main.cpp) | Aceita `movement` no 6º argumento |
| [headers/main.h](../../src/moead/headers/main.h) | Include do header |
| [moead.cpp](../../src/moead/src/metaheuristics/moead/moead.cpp) | Chama `movement_mutation` quando `mutation_type == "movement"` |

### 8.2 Uso

```bash
cd scripts
./exe/moead A ../dataset/moead/A/1/ 30 10 onepoint movement
```

O `moead.sh` ainda passa só os dois primeiros argumentos, então os experimentos em lote usam a `random`.

### 8.3 Validação

Nas instâncias A e 240:

| Verificação | A | 240 |
|---|---|---|
| Cadeias de 1, 5, 50 e 200 mutações em soluções aleatórias | 2.000 soluções, 128.000 mutações | 2.000 soluções, 128.000 mutações |
| Mutações em soluções evoluídas (arquivo de um MOEA/D com 50 mil avaliações) | 2.610 | 1.700 |
| População final e arquivo Pareto do MOEA/D com `movement` | 361 soluções | 270 soluções |
| Falhas | 0 | 0 |

Em cada mutação, foi verificado que:
- exatamente uma turbina se moveu, com o mesmo id, para uma fundação que estava livre;
- o destino está entre as k fundações livres mais próximas;
- houve exatamente 1 avaliação;
- nenhuma chamada ficou sem efeito.

Em cada solução final, foram verificados o número de turbinas por zona, a consistência entre `grid` e `turbines`, a unicidade dos ids, as coordenadas das fundações, `generated_power` e o custo e a potência recalculados. As turbinas fixas não mudaram.

---

## 9. Próximos passos

- Integrar o operador ao seletor adaptativo.
- Repetir as comparações nas demais instâncias, com o vento sorteado e com os outros crossovers.

---

## 10. Texto sugerido para a metodologia

> *"Como mutação local, complementar à realocação aleatória, foi implementada uma adaptação da Movement Mutation de Tran et al. (2013). No trabalho original, uma turbina sorteada é deslocada em coordenadas contínuas ao longo de um eixo, com alcance limitado pelas turbinas vizinhas e pela distância mínima de segurança. Como o problema aqui considerado não impõe distância mínima e as posições candidatas formam um grid discreto, o alcance é definido pela própria instância: em uma zona com n fundações e τ turbinas, a turbina sorteada é movida para uma fundação livre sorteada entre as k = ⌊n/τ⌋ fundações livres mais próximas. O valor de k corresponde à parcela de fundações de cada turbina se a zona fosse ocupada uniformemente. Assim, o alcance passa a ser da ordem da distância esperada até a turbina vizinha na densidade da instância (Clark e Evans, 1954), em vez da distância observada, que degenera na ausência de distância mínima, e nenhum parâmetro adicional é introduzido. O operador preserva a cardinalidade de cada zona e a unicidade das fundações por construção."*

---

## 11. Referências

**[1]** R. Tran, J. Wu, C. Denison, T. Ackling, M. Wagner, F. Neumann. *Fast and effective multi-objective optimisation of wind turbine placement*. Proceedings of the 15th Annual Conference on Genetic and Evolutionary Computation (GECCO 2013), pp. 1381–1388. https://doi.org/10.1145/2463372.2463541. **Fonte do operador** (seção 3.1, Algoritmo 2). PDF: [tran.pdf](tran.pdf).

**[2]** I. F. da Silva, T. B. Lazzarin, L. Schmitz, A. R. Panisson. *Genetic Algorithm-Based Optimization Framework for Offshore Wind Farm Layout Design*. IEEE Access, vol. 13, pp. 170081–170094, 2025. https://doi.org/10.1109/ACCESS.2025.3614516. Alternativa comparada (seção 5). PDF: [da_silva.pdf](da_silva.pdf).

**[3]** M. Mayo, C. Zheng. *BlockCopy-based operators for evolving efficient wind farm layouts*. IEEE, 2015. Alternativa considerada (seção 5). PDF: [mayo_zheng.pdf](mayo_zheng.pdf).

**[4]** P. J. Clark, F. C. Evans. *Distance to nearest neighbor as a measure of spatial relationships in populations*. Ecology, vol. 35, no. 4, pp. 445–453, 1954. Base da escala do alcance (seção 4). O DOI (provavelmente 10.2307/1931034) precisa ser confirmado antes de citar.

```bibtex
@inproceedings{tran2013fast,
  author    = {Tran, Raymond and Wu, Junhua and Denison, Christopher and Ackling, Thomas and Wagner, Markus and Neumann, Frank},
  title     = {Fast and effective multi-objective optimisation of wind turbine placement},
  booktitle = {Proceedings of the 15th Annual Conference on Genetic and Evolutionary Computation},
  series    = {GECCO '13},
  pages     = {1381--1388},
  year      = {2013},
  doi       = {10.1145/2463372.2463541}
}
```

# WFLOP offshore: modelagem do parque eólico

Modelagem física e matemática do problema. Código: [generate_rSolution.cpp](../src/moead/src/global_modules/generate_initial_population/generate_random_solution/generate_rSolution.cpp), [instance_info.cpp](../src/moead/instance_info.cpp) e [headers/wind_farm_entities/](../src/moead/headers/wind_farm_entities/). O formato dos arquivos de entrada está em [guia_execucao.md](guia_execucao.md#2-instâncias).

O problema é biobjetivo: **minimizar o custo de fundação** e **maximizar a potência gerada**, posicionando um número fixo de turbinas em fundações discretas.

---

## 1. Zonas e fundações candidatas

Uma instância descreve um sítio offshore com **até 3 zonas**. As coordenadas estão em metros, numa faixa de ~100–150 km. Há dois tipos de zona:

- **Zonas disponíveis** (1, 2, …): polígonos disjuntos onde o algoritmo instala turbinas novas.
- **Zona fixa** (o número seguinte, ex.: 3): um parque já existente, fora dos polígonos. Suas turbinas não se movem, mas entram no cálculo do wake e da potência.

![Instância 10](https://raw.githubusercontent.com/gustavojorge/MO_WFLOP-archive/main/instances/sites/10/plot.png)

*Instância 10: duas zonas disponíveis (contorno magenta, cor = profundidade em m) e o parque fixo (pontos laranja).*

### 1.1 Como uma zona é construída

Gerador: [script.py](../src/moead/src/instance_generation/script.py) e [gen_layout.py](../src/moead/src/instance_generation/gen_layout.py).

1. **Polígono**: de 3 a 9 vértices aleatórios, escalado para ter entre 20 e 550 km² (a soma das zonas fica entre 100 e 1500 km²). Zonas que se sobrepõem são reposicionadas. O contorno vai para `geometry.txt`.
2. **Áreas proibidas**: de 2 a 5 **buracos** (polígonos convexos dentro da zona) e **estruturas** (faixas que cortam a zona a partir da borda, como cabos ou dutos), num total de 5 a 8 recortes.
3. **Fundações candidatas**: a zona recortada é coberta por um **grid regular de ~160 m**. Cada centro de célula dentro da zona vira uma fundação em `availablePositions.txt`.
4. **Profundidade**: gerada por Perlin noise, em torno de −25 m (−32 a −19 m na instância 10).
5. **Custo da fundação**: linear na profundidade, `custo = 659934 − 72606.6 · profundidade`. Quanto mais fundo, mais caro (~2,0 M a ~3,0 M por fundação na instância 10).
6. **Turbinas a instalar por zona**: `int(U(0.005, 0.02) · nº de fundações da zona)`, salvo em `turbines_per_zone.txt`.
7. **Parque fixo**: de 5 a 75 turbinas num grid retangular com **1440 m** entre turbinas, colado a uma aresta de uma zona sorteada e sem invadir nenhuma zona. Fica em `fixed_wf.txt`.

### 1.2 Exemplos

| Instância | Zona 1 | Zona 2 | Turbinas fixas |
|---|---|---|---|
| `10` | 11.182 fundações, 63 turbinas | 8.335 fundações, 82 turbinas | 64 |
| `A` | 50,4 km², 2 buracos, 2.187 fundações, 26 turbinas | 26,8 km², 4 buracos, 1.009 fundações, 8 turbinas | 42 |

As instâncias A–J têm um `info.json` com área, número de buracos e opções de quantidade de turbinas para densidades de potência de 4, 6 e 8 MW/km² (ex.: zona 1 de A: 13, 20 ou 26 turbinas de 15 MW). As quantidades usadas estão fixas em `turbines_instace` ([instance_info.cpp](../src/moead/instance_info.cpp)).

### 1.3 Como o código usa esses dados

- `availablePositions.txt` → `foundations[z]` (`Foundation {x, y, cost}`). A posição da fundação no arquivo, dentro da zona, é o índice `p` usado em `grid[z][p]`.
- `fixed_wf.txt` → `fixd` (turbinas NREL 10 MW).
- `geometry.txt`, `info.json` e `plot.png` **não** são lidos: os polígonos já estão representados pelas fundações que sobraram dentro deles.
- O grid de 160 m é menor que o diâmetro do rotor (240 m), então duas fundações vizinhas podem receber turbinas. Não há distância mínima, e a proximidade só é penalizada pelo wake.

---

## 2. Turbinas e vento

| | Turbinas móveis | Turbinas fixas (`fixd`) |
|---|---|---|
| Papel | Posicionadas pelo algoritmo | Parque existente, imóvel |
| Modelo | NREL 15 MW | NREL 10 MW |
| Diâmetro do rotor | 240 m | 179 m |
| Altura do cubo | 150 m | 119 m |
| Curva | `wtg/NREL-15-240.txt` | `wtg/NREL-10-179.txt` |

- **Curvas** (`vento potência Ct`): para a velocidade do vento livre $U$, o código lê a potência $P_{\text{curva}}$ (MW) e o coeficiente de empuxo $C_t$ de cada modelo. A velocidade é comparada com tolerância de 0,001 m/s; se $U$ não estiver na tabela, os valores são interpolados linearmente entre as linhas vizinhas, e fora da tabela (abaixo de 3 m/s ou acima de 25 m/s) valem os da primeira ou da última linha (problema 5 de [problemas_conhecidos.md](problemas_conhecidos.md)). Os valores são os mesmos para todas as turbinas do mesmo modelo, porque são lidos com o vento livre, antes do wake.
- **Vento**: um único cenário por execução, com velocidade `wind` (m/s) e direção `angle` (graus; o vetor do vento é $(\cos\theta, \sin\theta)$). Vem da linha de comando ou dos valores padrão, **10 m/s e 30°**. Os arquivos `wind/RVO_*.txt` (rosas dos ventos de sítios offshore holandeses, ex.: HKN = Hollandse Kust Noord) têm a distribuição `ângulo velocidade probabilidade`, mas o sorteio a partir deles está comentado em `instance_info.cpp` (problema 1 de [problemas_conhecidos.md](problemas_conhecidos.md)).

---

## 3. Representação da solução

```cpp
struct Solution {
    vector<vector<int>> grid;          // grid[z][p] = id da turbina na fundação p da zona z, 0 = vazia
    vector<vector<Turbine>> turbines;  // turbines[z] = turbinas da zona z (com x, y, índice da fundação)
    pair<double,double> fitness;       // (−custo, potência)
};
```

- `grid[z][p]` e `turbines[z][k].index` precisam ficar consistentes.
- Os ids das turbinas móveis começam em `fixd.size()`, para não colidir com os ids das fixas ($0..F-1$) nem com o 0 usado como "vazio". Os ids precisam ser **únicos na solução**, porque o wake ignora pares com o mesmo id.
- `Turbine::generated_power` é preenchido pelo `calculate_power` e só vale para soluções avaliadas. A Worst Turbine Mutation depende dele ([operadores_geneticos.md](operadores_geneticos/operadores_geneticos.md#43-worst-turbine-mutation-worst)).
- A solução inicial é aleatória: para cada zona, sorteia `turbines_per_zone[z]` fundações distintas.

---

## 4. Invariantes de viabilidade

Todas são garantidas **pela representação e pelos operadores**. Não há penalização nem soluções inviáveis:

1. Turbinas só ficam em **fundações candidatas** da sua zona (posições discretas; buracos e estruturas já foram removidos na geração da instância).
2. **Cota exata por zona**: a zona $z$ tem exatamente $N_{\text{turb}}(z)$ = `turbines_per_zone[z]` turbinas.
3. **No máximo uma turbina por fundação**.
4. **Sem migração entre zonas**: os operadores agem zona a zona, e uma turbina nunca muda de zona.
5. Turbinas fixas não podem ser alteradas.

Não existe restrição explícita de distância mínima entre turbinas: a proximidade é penalizada indiretamente pelo efeito esteira. Qualquer operador novo, inclusive os que o agente de RL vier a escolher, precisa preservar essas invariantes ([operadores_geneticos.md](operadores_geneticos/operadores_geneticos.md#5-regras-de-preservação-da-viabilidade)).

---

## 5. Funções objetivo

**$f_1$ — custo** (`calculate_cost`): soma do custo das fundações ocupadas, guardada negativa para ser maximizada.

$$
f_1(x) = -\sum_{\text{turbina móvel } t} \text{custo}(\text{fundação}(t))
$$

**$f_2$ — potência** (`calculate_power`): soma da potência de **todas** as turbinas (móveis e fixas), cada uma com o vento reduzido pelas esteiras das demais:

$$
P_b = 0{,}6127 \cdot P_{\text{curva}} \cdot v_b^3, \qquad f_2(x) = \sum_b P_b
$$

---

## 6. Modelo de esteira Jensen/Park

Implementação: `calculate_interference` em [generate_rSolution.cpp](../src/moead/src/global_modules/generate_initial_population/generate_random_solution/generate_rSolution.cpp). Para a turbina $a$ gerando esteira sobre a turbina $b$:

1. **Projeção a jusante**: projeta $b - a$ na direção do vento $(\cos\theta, \sin\theta)$. Se a projeção $s \leq 0$, $b$ está atrás de $a$ em relação ao vento, e não há interferência.
2. **Decaimento**: $\alpha = 0{,}5 / \ln(h_a / z_0)$, com $z_0 = 0{,}0005$ (rugosidade offshore) e $h_a$ a altura do cubo de $a$.
3. **Diâmetro da esteira** a uma distância $s$ a jusante: $D_w = D_a + \alpha \cdot s$.
4. **Dentro da esteira?** Se $(D_w + D_b)/2 \leq$ distância de $b$ ao eixo da esteira, não há interferência.
5. **Déficit de velocidade**, com $d_{ab}$ a distância euclidiana entre as turbinas:
   $$
   \delta_{ab} = \frac{1 - \sqrt{1 - C_{t,a}}}{\left(1 + \alpha \cdot d_{ab} / (D_b/2)\right)^2}
   $$
6. **Combinação quadrática** de todas as esteiras sobre $b$, vindas de móveis e fixas:
   $$
   v_b = U \cdot \left(1 - \min\left(\sqrt{\textstyle\sum_a \delta_{ab}^2},\; 1\right)\right)
   $$

**Custo computacional**: todos os pares de turbinas são comparados, $O((n + F)^2)$ por avaliação, com $n$ turbinas móveis e $F$ fixas. Na instância A ($n = 34$, $F = 42$), uma execução de 1.000.000 avaliações leva cerca de 4 minutos (~230 µs por avaliação, medido nos `log.txt` de `dataset/reference/moead/`).

---

## 7. Orçamento e contagem de avaliações

- **Máximo**: `stop_criteria = 1.000.000` avaliações ([main.cpp](../src/moead/main.cpp)). O contador global é `countRevalue`.
- **O que conta como 1 avaliação**: cada chamada de `calculate_cost` + `calculate_power` sobre uma solução nova, isto é, cada solução da população inicial, cada filho de crossover e cada mutação. Nos três crossovers, o filho que sai com o mesmo layout de um dos pais não é avaliado nem contado (D17 de [decisoes.md](cec_cold_start/decisoes.md)).
- **Quem avalia também registra**: chama `pareto->adicionarSol`, incrementa `countRevalue`, salva o snapshot a cada 50.000 avaliações até 300.000 e a cada 100.000 depois e o layout quando `countRevalue >= stop_criteria`. Esse bloco fica numa função só, `evaluate_and_register` ([evaluation.cpp](../src/moead/src/global_modules/evaluation/evaluation.cpp)), chamada pela população inicial e por todos os operadores.
- **Como é gasto**:
  - 100 avaliações na população inicial;
  - por subproblema: 0, 2 ou 4 avaliações (crossover com prob. 0,5 gera 2 filhos; mutação com prob. 0,5 muta os 2) → em média **~200 avaliações por geração**, ou cerca de **5.000 gerações**.
- **Parada**: o critério é verificado no início de cada geração e antes de cada subproblema. Um subproblema já iniciado termina, então a execução passa no máximo 4 avaliações do orçamento; o arquivo final é gravado exatamente na avaliação 1.000.000 (problema 6 de [problemas_conhecidos.md](problemas_conhecidos.md)).

---

## Referências

- S. Rodrigues, P. Bauer, P. A. N. Bosman. *Multi-objective optimization of wind farm layouts – Complexity, constraint handling and scalability*.
- Y. Chen, H. Li, B. He, P. Wang, K. Jin. *Multi-objective genetic algorithm based innovative wind farm layout optimization method*.

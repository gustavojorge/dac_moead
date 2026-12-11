# Problemas conhecidos

Pontos encontrados na leitura do código, com o impacto de cada um sobre a próxima fase ([roadmap_cec_drl_operators.md](cec_cold_start/roadmap_cec_drl_operators.md)). Serve de checklist de correção antes de acoplar o agente de RL.

Legenda da coluna **DRL**: 🔴 bloqueia o estudo de ablação; 🟡 deve ser resolvido junto com a integração; ⚪ não interfere.

---

## 1. Status

| # | Problema | Categoria | DRL | Status |
|---|---|---|---|---|
| 1 | Vento fixo em 10 m/s e 30° | Invalida a comparação | 🟡 | ✅ Corrigido nos lotes (D20 de [decisoes.md](cec_cold_start/decisoes.md)) |
| 2 | Tchebycheff sem normalização | Escolha de projeto | ⚪ | ✅ Mantido e declarado (normalizar foi testado e estreitou a frente) |
| 3 | Sementes não reprodutíveis | Qualidade dos resultados | 🔴 | ✅ Corrigido |
| 4 | Laço infinito da mutação `random` em zona sem fundação livre | Menor | ⚪ | ✅ Corrigido (proteção; não ocorria nas 516 instâncias) |
| 5 | Leitura da curva da turbina: potência das fixas pela metade em 1, 2, 17, 19 e 21–24 m/s, e das móveis +5,7% em 6 m/s | Qualidade dos resultados | ⚪ | ✅ Corrigido (tolerância e interpolação linear) |
| 6 | Orçamento ultrapassado em até ~400 avaliações | Menor | ⚪ | ✅ Corrigido (fase 1) |
| 7 | Código morto (`tch_vector`, `updateEP`, `nsga2.cpp`) | Menor | ⚪ | ✅ Corrigido (removido) |
| 8 | `cout << argc` no topo do `log.txt` | Menor | ⚪ | ✅ Corrigido |
| 9 | `__pycache__/*.pyc` versionado | Menor | ⚪ | ✅ Corrigido (removido e no `.gitignore`) |
| 10 | Filho idêntico ao pai é contado no `onepoint`, mas não no Block Swap e no BlockCopy | Qualidade dos resultados | 🔴 | ✅ Corrigido (D17 de [decisoes.md](cec_cold_start/decisoes.md)) |
| 11 | Vento depois do wake sem limite nas turbinas fixas | Menor | ⚪ | ✅ Corrigido (limite igual ao das móveis; não ocorria nos casos medidos) |
| C1 | `makeall.sh` falhava (binário `nsga2`) e os `.sh` estavam sem permissão de execução | Impediam os experimentos | — | ✅ Corrigido (`02a50f2fc`) |
| C2 | `scripts/logs/` não existia e nenhum lote rodava | Impediam os experimentos | — | ✅ Corrigido (`02a50f2fc`) |
| C3 | Rodar o lote sobrescrevia os resultados de referência em `dataset/moead/` | Qualidade dos resultados | — | ✅ Corrigido (`de4bb2b85`) |
| C4 | Typo na dominância de `dominatesP` (`s2.fitness.second > s2.fitness.second`) | Qualidade dos resultados | — | ✅ Corrigido (`4a774c913`) |
| C5 | Ids de turbina repetidos entre zonas superestimavam a potência | Erravam os objetivos | — | ✅ Corrigido (`ae245d2c0`) |

---

## 2. Problemas abertos

### Invalidam a comparação dos experimentos

**1. Vento fixo em 10 m/s e 30°.** O `moead.sh` passa só instância e pasta, e o sorteio pela rosa dos ventos está comentado em `instance_info.cpp`. Todas as instâncias e execuções usam o mesmo cenário, diferente dos resultados de referência em `dataset/reference/moead/`, que têm ventos sorteados.
*DRL:* as três configurações da ablação precisam do mesmo cenário de vento por (instância, run). Tanto faz fixar ou sortear, desde que o cenário seja registrado e repetido entre as configurações.
*Correção:* o `moead.sh` lê o ângulo e o vento de cada (instância, run) em `scripts/wind_scenarios.txt`, que reproduz os cenários do artigo do CEC 2026 (D20 de [decisoes.md](cec_cold_start/decisoes.md)). O executável, chamado sem os argumentos 3 e 4, continua usando 10 m/s e 30°.

### Afetam a qualidade ou a validade dos resultados

**2. Tchebycheff sem normalização.** O custo (~10⁷) e a potência (~10⁶) estão em escalas diferentes. O termo do custo domina o `max` na maior parte dos pesos, e os subproblemas não se espalham uniformemente pela frente ([moead.md](moead.md#22-sem-normalização)).
*DRL:* a melhoria de $g^{te}$ é um componente da recompensa e $\text{dist}(x_i, z^*)$ é uma feature de estado. Sem normalização, as duas ficam dominadas pelo custo e variam de escala entre instâncias, o que impede uma política comum. A recompensa e o estado devem usar objetivos normalizados por limites fixos calculados pela instância, como definido na [D5 de decisoes.md](cec_cold_start/decisoes.md#d5-normalização-dos-objetivos-limites-exatos-pela-instância), mesmo que o $g^{te}$ do MOEA/D continue como está.
*Decisão (2026-12-11):* manter sem normalização. É o Tchebycheff do MOEA/D original (Zhang & Li, 2007), que trata a normalização como variante opcional, e o mesmo do artigo do CEC 2026. Sem normalizar, a função equivale a usar pesos λᵢ × (faixa do objetivo i): os subproblemas se concentram no lado barato da frente, mas o cálculo está correto e o arquivo de 300 soluções guarda uma frente larga. O agente não depende disso, porque a recompensa e o estado usam o HV com os limites da D5, e as quatro configurações usam o mesmo MOEA/D. *Teste:* na instância A (3 sementes, 200 mil avaliações, `onepoint` + `random`, vento de 13 m/s), as duas normalizações estreitaram a frente sem ganho de HV:

| Versão | Custo coberto (normalizado) | Potência coberta (fração do máximo) | HV final |
|---|---|---|---|
| Sem normalização (mantida) | 0,001 a 0,36–0,43 | 0,76 a 0,99 | 0,980–0,982 |
| Normalizada pelos limites da instância (D5) | 0,009 a 0,13–0,26 | 0,85 a 0,99 | 0,975–0,978 |
| Normalizada pelo ideal e nadir da população | 0,008 a 0,14 | 0,83 a 0,99 | 0,977–0,980 |

No artigo, a escolha é declarada com esse teste.

**3. Sementes não reprodutíveis** (`srand(time(nullptr))`, `random_device`): não dá para repetir uma execução específica.
*DRL:* sem semente, não há execuções pareadas entre as configurações nem como depurar a política. A semente precisa virar argumento, alimentar todos os geradores (inclusive os do agente) e ir para o `log.txt`.
*Correção:* a semente é o argumento 7 do executável (global `seed` em `main.cpp`) e alimenta o `srand` de `instance_info.cpp` e o `mt19937` de `moead.cpp`; sem o argumento, usa o relógio. A semente usada vai sempre para o `log.txt` (`Seed`), e o `moead.sh` passa semente = número da execução. Verificado: duas execuções com a semente 7 (A, `onepoint` + `worst`, 100 mil avaliações) geraram arquivos Pareto idênticos, e a semente 8 gerou outro. Os geradores do agente, quando existirem, também precisam partir dela.

**10. Regra do filho idêntico diferente entre operadores.** O `onepoint` avalia e conta o filho que sai igual a um pai; o Block Swap e o BlockCopy devolvem a base sem avaliar. Nas medições de [discussao_reuniao.md](discussao_reuniao.md), 24–36% (A) dos filhos do `onepoint` e 46–48% dos do `blockswap` saíram iguais a um pai.
*DRL:* com regras diferentes, cada ação tem um custo diferente em avaliações, e o agente aprende a preferir as ações que não gastam orçamento. A regra precisa ser única antes da ablação (a proposta da reunião é não contar nos dois).
*Correção:* os três crossovers devolvem o pai, sem avaliar e sem contar, quando o filho tem o mesmo layout de qualquer um dos dois pais (D17 de [decisoes.md](cec_cold_start/decisoes.md)). Com 30 mil avaliações na instância A, o `onepoint` passou de 150 para 232 gerações, e o `blockswap` ficou em ~220.

### Menores

**4.** A mutação `random` sorteia duas fundações da zona até achar uma ocupada e uma livre, e entra em laço infinito se a zona não tiver fundação livre ou não tiver turbina. A `worst` e a `movement` deixam a solução como está nesse caso. *Verificação:* nenhuma das 516 instâncias do MO_WFLOP-archive (incluindo as 299 do experimento, D19) tem zona cheia ou sem turbinas; a zona com menos folga tem 457 fundações livres, e as turbinas ocupam de 0,5% a 2% das fundações. *Correção (2026-12-11):* a `random` ganhou a mesma proteção da `worst`: se a zona sorteada não tem turbinas ou não tem fundação livre, a solução fica como está e não é avaliada, como na D17. A checagem vem depois do sorteio da zona e não faz sorteios extras, então os resultados não mudam: na A e na 342, com `random` e `worst` (100 mil avaliações, semente 1), os arquivos de saída ficaram idênticos aos do código anterior.

**5.** A leitura das curvas em `instance_info.cpp` procura o vento na tabela com igualdade exata em `float` e, quando não acha, usa a média da linha anterior com a seguinte. Isso tem dois efeitos nos ventos dos cenários do CEC (D20):
- **Turbinas fixas (`NREL-10-179.txt`):** a tabela não tem 1, 2, 17, 19 e 21 a 24 m/s. Nesses ventos, a média usa `power` (o coeficiente da turbina móvel, ainda 0) em vez da linha anterior, e o coeficiente fica **pela metade** (5,3 em vez de 10,6 acima de 11 m/s).
- **Turbinas móveis (`NREL-15-240.txt`):** algumas velocidades da tabela não são exatas em `float` (6 m/s está como 5.999999663). Em 6 m/s, o coeficiente vira a média com a linha de 6,2 m/s, **5,7% acima** do valor da tabela. Em 12 e 21–24 m/s a diferença é menor que 0,01%, e em 1–3 m/s a potência é praticamente nula.

Nas 299 instâncias × 20 execuções do experimento (D19), 484 cenários (8%) têm as fixas pela metade e 457 (8%) têm as móveis em 6 m/s.
*Correção (2026-12-11):* a leitura das duas curvas passou para uma função só (`read_turbine_curve` em `instance_info.cpp`), que compara a velocidade com tolerância de 0,001 m/s, interpola linearmente entre as linhas vizinhas quando o vento não está na tabela e usa a primeira ou a última linha fora dela (abaixo de 3 m/s, com potência praticamente nula, ou acima de 25 m/s). Com isso, as fixas voltam a 10,6 em 17, 19 e 21–24 m/s, e a móvel a 2,6563 em 6 m/s. *Verificado:* na instância A (50 mil avaliações, semente 1), o resultado com vento de 10 m/s, que está na tabela, ficou idêntico ao do código anterior, e com 6 e 21 m/s mudou; nos três ventos, o HV do C++ bate com o recalculado em Python, cujo leitor (`curve_values` em `src/analysis/common.py`) segue a mesma regra. A correção muda os objetivos nos ventos afetados em relação ao artigo do CEC 2026. Os pilotos já feitos compararam configurações com a mesma curva, então as conclusões deles continuam válidas; os lotes finais usam a curva corrigida.

**6.** O orçamento pode ser ultrapassado em até ~400 avaliações (critério checado só no início da geração). O resultado salvo não é afetado: o arquivo `<inst>_moead_1000000.txt` e o layout são gravados no instante em que o contador chega a exatamente 1.000.000, dentro do operador que fez a avaliação, e as avaliações extras ficam fora deles. O excesso só gasta CPU (no máximo ~0,04% do orçamento). *DRL:* a última decisão da execução pode ter uma janela menor que 2.000 avaliações (uma em ~500). Checar o critério por decisão resolve, e a mudança entra na fase 1 do [roadmap](cec_cold_start/roadmap_cec_drl_operators.md#5-roadmap-técnico), quando o laço do MOEA/D for reorganizado para o agente.
*Correção:* o `moead.cpp` confere o orçamento também antes de cada subproblema, e a execução passa no máximo 4 avaliações do limite (um subproblema já iniciado termina).

**7.** Código morto: `tch_vector` e `updateEP` são calculados ou declarados, mas não usados; `nsga2.cpp` é compilado, mas não chamado. *Correção (2026-12-11):* removidos o cálculo do `tch_vector` em `moead.cpp`, o `updateEP` e o NSGA-II (fontes, headers, includes em `main.h` e entradas do `Makefile`).

**8.** `instance_info.cpp` imprime `argc` (`cout << argc`) no início de todo `log.txt`. *Correção (2026-12-11):* a linha foi removida.

**9.** `src/instance_generation/__pycache__/*.pyc` está versionado. *Correção (2026-12-11):* o arquivo saiu do repositório, e o novo `.gitignore` ignora `__pycache__/`, `*.pyc`, os `.o`, o executável e as saídas dos lotes e pilotos (`scripts/exe/`, `scripts/logs/`, `dataset/result/`, `dataset/pilot_*`).

As três correções não mudam resultados: na A, 342 e 240 (50 mil avaliações, semente 1), os arquivos de saída ficaram idênticos aos do código anterior, exceto o `9` que saía no início do `log.txt`.

**11.** No `calculate_power`, o vento que chega a uma turbina móvel é `wind * (1 - min(sqrt(deficit), 1.0))`, mas o das fixas é `wind * (1 - sqrt(deficit))`, sem o limite. Se a soma quadrática dos déficits passar de 1, o vento da turbina fixa fica negativo e, como a potência é proporcional a v³, ela soma potência negativa à solução. Para isso, muitas esteiras precisam se sobrepor na mesma turbina fixa, então deve ser raro, mas não foi medido. *Correção (2026-12-11):* as turbinas fixas passaram a usar o mesmo limite das móveis, `wind * (1 - min(sqrt(deficit), 1.0))`. *Medido antes da correção:* nas instâncias A, 342, 344 e 240, com ventos de 4, 8 e 13 m/s e direções de 0° e 330° (24 casos, 30 mil avaliações, semente 1), nenhuma turbina fixa teve déficit acima de 1. O maior foi 0,104 (vento reduzido em cerca de 32%), e os resultados com e sem o limite ficaram idênticos. A correção só protege contra layouts muito densos.

---

## 3. Problemas corrigidos

- **C1. Build** (`02a50f2fc`): o `Makefile` gerava `nsga2`, mas o `makeall.sh` movia `moead`, e o `mv` falhava. Os `.sh` estavam versionados com modo 100644, então o `nohup ./main.sh` falhava com *Permission denied*. Agora `OUTPUT = moead` e os scripts têm bit de execução.
- **C2. Pasta de logs** (`02a50f2fc`): o `batch.sh` redirecionava para `./logs/batch_*.txt` sem a pasta existir, e nenhum lote rodava. Agora ele faz `mkdir -p ./logs`.
- **C3. Sobrescrita dos resultados de referência** (`de4bb2b85`): os resultados de A, 172, 240 e 456 ficavam em `dataset/moead/`, a mesma pasta em que o lote grava, e o `create_folders.sh` não criava nada porque a pasta já existia. Agora eles ficam em `dataset/reference/moead/`.
- **C4. Typo na dominância** (`4a774c913`): `dominatesP` comparava `s2.fitness.second > s2.fitness.second`, sempre falso, e o arquivo Pareto guardava soluções dominadas de mesmo custo (284 nos arquivos finais de referência). Agora compara `s1.fitness.second > s2.fitness.second`, como a função `dominates` de `dominates.cpp`.
- **C5. Ids de turbina repetidos entre zonas** (`ae245d2c0`): o crossover reiniciava o contador de ids em cada zona (`int id_new = fixd.size();` dentro de `crossoverAux`), e turbinas de zonas diferentes recebiam os mesmos ids. Como o `calculate_interference` devolve 0 para ids iguais, o wake entre elas era ignorado e a potência saía superestimada em toda instância com mais de uma zona. O mesmo layout chegava a ter potências diferentes (no teste com a instância A, 386.025,6 no pai e 386.071,5 no filho idêntico). Nos resultados de referência, os empates de custo aparecem quase só nas instâncias de 2 zonas (A: 15, 172: 189; 240 e 456, de 1 zona: 1 cada). Agora `id_new` é declarado em `crossover` e passado por referência a `crossoverAux`, com um contador único para todas as zonas. No mesmo teste, 0 de 200 filhos têm ids repetidos e as cópias do layout do pai têm a mesma potência. **Os resultados de referência em `dataset/reference/moead/` foram gerados antes desta correção.**

---

## 4. Desvios do MOEA/D original

Não são bugs. Estão em [moead.md](moead.md#8-desvios-do-moead-original): $B(i)$ sem o próprio $i$, ausência do limite `nr` e EP substituída pelo arquivo limitado.

# Operador BlockCopy Mutation no MoWFLOP (proposta)

Este documento descreve como seria o operador **BlockCopy Mutation** neste repositório. **Ele ainda não foi implementado.** A proposta parte do [BlockCopy Crossover](../block_copy_crossover/operador-blockcopy-crossover.md), que já está implementado, e reaproveita as mesmas decisões sempre que possível.

> **Base bibliográfica.** O operador é baseado na **BlockCopy Mutation de Mayo e Zheng [1]**, seção III.A, cujo PDF é [mayo_zheng.pdf](../block_copy_crossover/mayo_zheng.pdf). Nenhuma outra fonte foi usada. O que seria mantido do artigo e o que seria adaptado está na seção 1.2, e a referência completa está na seção 8.

---

## 1. Origem na literatura

### 1.1 Mayo e Zheng, a base do operador [1]

O artigo *BlockCopy-based operators for evolving efficient wind farm layouts* ([mayo_zheng.pdf](../block_copy_crossover/mayo_zheng.pdf)) propõe o BlockCopy em duas versões: como mutação (seção III.A) e como crossover (seção III.B). Este documento trata da mutação.

A premissa é a mesma do crossover: "it is the relative configurations of turbines rather than their individual absolute positions on the layouts that count" (Resumo). A diferença é que, na mutação, a origem e o destino do padrão estão **no mesmo layout**: um trecho bom do parque é copiado para outro trecho do mesmo parque.

A motivação dos autores (seção I) é que um layout não é otimizado de forma uniforme: algumas partes melhoram antes das outras. Copiar um padrão de uma parte "boa" para uma parte "ruim" tende a aumentar a aptidão do layout inteiro, e a seleção faz com que as regiões boas sejam copiadas com mais frequência.

O operador do artigo (seção III.A):

1. Divide o parque em blocos aproximadamente quadrados, de ~1 km × 1 km.
2. Sorteia um bloco de origem e um bloco de destino.
3. Apaga as turbinas do destino ("so that source pattern is maintained") e copia para ele as turbinas da origem. Só a posição absoluta muda: "essentially a copy/translate of the source block to a new position".
4. Uma turbina copiada que colida com um obstáculo ou fique perto demais de outra não é colocada.
5. Correção global: turbinas são colocadas ou removidas ao acaso até o total voltar ao valor fixo.

A origem não é apagada: o padrão passa a existir em **dois lugares** do layout.

### 1.2 O que manteríamos do Mayo e Zheng e o que adaptaríamos

**Mantido do artigo:**
- **Copiar e transladar um padrão dentro do mesmo layout**, com o mesmo deslocamento para todas as turbinas.
- **A origem continua no lugar:** é uma cópia, não um movimento.
- **Limpar o destino antes de colar.**
- **Turbina que não cabe é descartada.**
- **Correção global ao acaso:** excesso removido e déficit preenchido em fundações livres sorteadas.

**Adaptado (as mesmas escolhas do BlockCopy Crossover):**
- **Bloco sorteado, e não um grid fixo de blocos de 1 km:** a origem é um retângulo centrado numa turbina da própria solução, com largura e altura entre 10% e 50% das dimensões da zona.
- **Destino:** uma fundação qualquer da zona, diferente do centro da origem (deslocamento nunca zero).
- **Translação exata no grid de fundações**, pelo mesmo mapa `(coluna, linha) → fundação` do crossover.
- **Excesso removido só entre as turbinas que não foram coladas:** o padrão colado fica intacto.
- **Sem distância mínima e sem obstáculos:** a turbina só é descartada quando cai fora da zona ou numa fundação já ocupada.
- **Uma zona por mutação:** como as outras mutações do repositório, a BlockCopy Mutation sortearia uma zona e mexeria só nela.

### 1.3 O que o artigo mostra e o que não mostra

- **A evidência favorável do artigo é desta versão.** Numa (1+1)-ES com 2.000 avaliações, a BlockCopy Mutation superou o TDA (*Turbine Displacement Algorithm*) e a perturbação aleatória nos quatro cenários, com 30 execuções e teste de Wilcoxon unilateral, com p-valores abaixo de 0,01 (seção V, Tabela III).
- **Mais mutações aceitas:** a ES com BlockCopy encontrou bem mais mutações que melhoram o custo; num dos cenários, quatro vezes mais que a perturbação aleatória (Fig. 9).
- **Numa ES com população, o resultado não se repetiu.** A (5,10)-ES só com a BlockCopy Mutation também não superou a (1+1)-ES (seção VI). Os autores atribuem isso ao orçamento de 2.000 avaliações.
- **O artigo é mono-objetivo**, com posições contínuas e sem zonas.
- **No nosso problema, a cópia preserva só a parte de wake.** O custo depende da fundação, então o padrão copiado tem outro custo.
- **Ela é muito mais forte que as mutações atuais.** A `random` e a `worst` movem **uma** turbina; a BlockCopy Mutation mexe em um bloco inteiro mais o reparo. No crossover, um bloco teve em média 7,5 turbinas na instância A e 16,9 na 240.

---

## 2. Diferença em relação às outras variações do repositório

| | Mutação `random` | Mutação `worst` | BlockCopy Crossover | BlockCopy Mutation (proposta) |
|---|---|---|---|---|
| Soluções envolvidas | 1 | 1 | 2 (base e doador) | 1 |
| Turbinas alteradas | 1 | 1 | Um bloco, mais o reparo | Um bloco, mais o reparo |
| Origem do padrão | — | — | O doador | A própria solução |
| Zonas alteradas | 1, sorteada | 1, sorteada | Todas | 1, sorteada |
| Usa o peso λ do subproblema | Não | Sim | Não | Não |

```
 BlockCopy Crossover                   BlockCopy Mutation
 doador        base → filho            solução → solução mutada
 [B B] . .     . . . .                 [A A] . .     [A A] . .
 [. B] . .     . . . .                 [. A] . .     [. A] . .
 . . . .       . [B B] .               . . . .       . [A A] .
 . . . .       . [. B] .               . . . .       . [. A] .
```

No crossover, o padrão vem de outra solução. Na mutação, o padrão é duplicado dentro da mesma solução, e a origem continua onde estava.

---

## 3. Algoritmo proposto

A interface seria a mesma das outras mutações: `void block_copy_mutation(Solution &solution)`, que altera a solução no lugar, avalia e conta, como o [mutation.cpp](../../src/moead/src/global_modules/genetic_operators/mutation/mutation.cpp). No MOEA/D, ela seria chamada nos dois filhos, como as outras mutações.

1. **Zona:** sorteia uma zona `z` da solução, com τ_z turbinas. Se ela não tiver turbinas, a solução fica como está.
2. **Origem:** calcula o retângulo envolvente das fundações da zona (largura W e altura H), escolhe ao acaso uma turbina da solução como centro e sorteia a largura `W · U(0,1; 0,5)` e a altura `H · U(0,1; 0,5)`.
3. **Padrão:** guarda as posições das turbinas dentro da origem. Isso é feito **antes** de qualquer remoção, porque origem e destino podem se sobrepor.
4. **Destino:** sorteia uma fundação qualquer da zona, diferente da fundação do centro. O retângulo de destino tem o mesmo tamanho da origem e é centrado nela.
5. **Deslocamento:** `Δx = x_destino − x_centro` e `Δy = y_destino − y_centro`.
6. **Limpeza:** remove as turbinas que estão dentro do destino. As de fora, incluindo as da origem que não estão no destino, ficam.
7. **Colagem:** cada posição do padrão vai para `(x + Δx, y + Δy)`, procurada no mapa do grid. Se não houver fundação ali (fora da zona) ou ela já estiver ocupada, a turbina é descartada.
8. **Excesso:** enquanto o total passar de τ_z, remove ao acaso uma turbina que não foi colada.
9. **Déficit:** enquanto faltar turbina, coloca uma turbina numa fundação livre sorteada da zona.
10. **Ids:** as turbinas da zona são renumeradas sem repetir nenhum id já usado na solução, com o mesmo cuidado do crossover (o wake ignora pares com o mesmo id).
11. **Avaliação:** calcula custo e potência, insere no arquivo Pareto, incrementa `countRevalue` e salva os snapshots, como as outras mutações.

### Exemplo (τ_z = 6)

```
 solução                       solução mutada
 ┌─────┐ . . . .               ┌─────┐ . . . .
 │ A A │ . . . .               │ A A │ . . . .
 │ . A │ . . A .               │ . A │ . . . .
 └─────┘ . A ┌─────┐           └─────┘ . . ┌─────┐
 . . . . . . │ A . │           . . . . . . │ A A │
 . . . . . . │ . . │           . . . . . . │ . A │
             └─────┘                       └─────┘
   origem      destino           origem      destino
```

Neste exemplo:
- A origem tem 3 turbinas, que formam o padrão. O destino tem 1 turbina, que é removida; ficam 5 turbinas (as 3 da origem e 2 de fora).
- O padrão é colado no destino. A zona teria 5 + 3 = 8 turbinas.
- As 2 excedentes saem ao acaso entre as que não foram coladas. Aqui saíram as duas que estavam à direita da origem. A zona termina com 6 turbinas, e o padrão agora existe em dois lugares.

---

## 4. Decisões

Já definidas, por coerência com o BlockCopy Crossover:

| Decisão | Escolha | Motivo |
|---|---|---|
| Tamanho e centro da origem | Centrada numa turbina da solução, com 10% a 50% da largura e da altura da zona | Mesmo critério dos crossovers: a origem nunca sai vazia e não há parâmetro novo. |
| Destino | Fundação qualquer da zona, sorteada, diferente do centro | Garante o destino dentro da zona e um deslocamento inteiro em passos do grid. |
| Translação | Exata, pelo mapa `(coluna, linha) → fundação` | O mesmo mapa do crossover. |
| Turbina que não cabe | Descartada | Como no artigo. |
| Excesso | Removido ao acaso entre as turbinas não coladas | Mantém o padrão colado intacto. |
| Déficit | Preenchido em fundações livres sorteadas | Como no artigo e no BlockCopy Crossover. |
| Zonas | Uma zona sorteada por mutação | Como as mutações `random` e `worst`. |
| Escolha do operador | 6º argumento da linha de comando, `blockcopy` | As três mutações rodariam no mesmo binário. |

Ainda em aberto:

| Decisão | Opções | Observação |
|---|---|---|
| Tamanho do bloco | O mesmo do crossover (10% a 50%), ou menor | A mutação seria muito mais forte que as atuais, que movem uma turbina. Um bloco menor reduziria a perturbação, mas criaria um parâmetro novo. |
| Mutação sem efeito | Contar como as outras mutações, ou devolver sem avaliar | Raro: só ocorre se o padrão colado coincidir com o que já existia no destino. As mutações atuais sempre contam. Depende do que for decidido em [discussao_reuniao.md](../discussao_reuniao.md). |
| Probabilidade | A do MOEA/D (0,5), aplicada aos dois filhos | A mesma das outras mutações. |

---

## 5. Implementação prevista

| Arquivo | Mudança |
|---|---|
| `src/global_modules/genetic_operators/mutation/block_copy_mutation.cpp` | Operador (novo) |
| `headers/global_modules/genetic_operators/block_copy_mutation.h` | Header (novo) |
| `Makefile` | Novo arquivo em `SRC_FILES` |
| `main.cpp` | Aceitar `blockcopy` no 6º argumento |
| `headers/main.h` | Include do header |
| `src/metaheuristics/moead/moead.cpp` | Chamar `block_copy_mutation` quando `mutation_type == "blockcopy"` |

O mapa do grid e o sorteio do retângulo são os mesmos do [block_copy_crossover.cpp](../../src/moead/src/global_modules/genetic_operators/crossover/block_copy_crossover.cpp). Hoje essas funções são `static` no arquivo do crossover; para reaproveitá-las, seria preciso movê-las para um arquivo comum ou duplicá-las.

Uso previsto:

```bash
cd scripts
./exe/moead A ../dataset/moead/A/1/ 30 10 onepoint blockcopy
```

A validação seguiria a do BlockCopy Crossover: número de turbinas por zona, consistência entre `grid` e `turbines`, ids únicos, fitness recalculado e contagem de avaliações.

---

## 6. Próximos passos

- Fechar as decisões em aberto da seção 4.
- Implementar e validar.
- Comparar `random`, `worst` e `blockcopy`, com 20 execuções por instância, pelo hipervolume.

---

## 7. Texto sugerido para a metodologia

> *"Como terceiro operador de mutação, propõe-se a BlockCopy Mutation, adaptada de Mayo e Zheng [1]. O operador parte da premissa de que a configuração relativa entre turbinas determina as interações de esteira e de que partes diferentes do layout são otimizadas em ritmos diferentes. Em uma zona sorteada, um retângulo centrado numa turbina da solução define um padrão, que é copiado para uma fundação de destino sorteada na mesma zona: as turbinas dentro do retângulo de destino são removidas e o padrão é transladado para lá, preservando sua configuração relativa, enquanto a origem permanece inalterada. Como as fundações candidatas formam um grid regular, a translação mapeia exatamente fundações em fundações; turbinas que deixariam a zona são descartadas. O número de turbinas da zona é restaurado como no trabalho original, removendo aleatoriamente turbinas que não pertencem ao padrão copiado ou preenchendo fundações livres sorteadas."*

---

## 8. Referências

**[1]** M. Mayo, C. Zheng. *BlockCopy-based operators for evolving efficient wind farm layouts*. IEEE, 2015. **Fonte do operador** (seção III.A). PDF: [mayo_zheng.pdf](../block_copy_crossover/mayo_zheng.pdf).

O PDF traz no rodapé `978-1-4799-8697-2/15 ©2015 IEEE`, mas não informa o nome do evento, as páginas nem o DOI. Esses dados precisam ser confirmados antes de citar o artigo.

```bibtex
@inproceedings{mayo2015blockcopy,
  author    = {Mayo, Michael and Zheng, Chen},
  title     = {BlockCopy-based operators for evolving efficient wind farm layouts},
  publisher = {IEEE},
  year      = {2015},
  isbn      = {978-1-4799-8697-2},
  note      = {Evento, páginas e DOI a confirmar}
}
```

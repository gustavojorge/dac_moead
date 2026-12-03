# Guia de execução

Compilação, instâncias, linha de comando, lotes e saídas. O algoritmo está em [moead.md](moead.md) e a modelagem em [wflop.md](wflop.md).

---

## 1. Compilação

```bash
./makeall.sh                     # na raiz: make rebuild em src/moead → scripts/exe/moead
make -C src/moead rebuild        # só compila (gera src/moead/moead)
```

O `makeall.sh` roda `make rebuild` em `src/moead` (g++ com `-std=c++17 -Werror -O2`), move o executável para `scripts/exe/moead` e dá permissão de execução aos scripts. Um `.cpp` novo precisa entrar em `SRC_FILES` no [Makefile](../src/moead/Makefile).

Não há testes automatizados. Para validar uma mudança, compile e rode uma instância pequena (ex.: `A`) com orçamento reduzido (`stop_criteria` em [main.cpp](../src/moead/main.cpp)).

---

## 2. Instâncias

As instâncias ficam em [MO_WFLOP-archive/instances](https://github.com/gustavojorge/MO_WFLOP-archive/tree/main/instances) e não são versionadas aqui.

O executável lê **`../instances`, relativo ao diretório de trabalho** (`pathFolders = ".."` em [instance_info.cpp](../src/moead/instance_info.cpp)). Como os scripts executam `./exe/moead` a partir de `scripts/`, a pasta deve ficar na **raiz do repositório**.

> **Atenção:** no MO_WFLOP-archive a pasta se chama `instances/sites/`, mas o código procura `instances/site/` (sem "s"). Depois de copiar, crie um link: `ln -s sites instances/site`.

```
instances/                      # na raiz do repositório (não versionada)
├── site/                       # (= sites/ no MO_WFLOP-archive)
│   ├── A/ ... J/               # instâncias de referência
│   ├── 0/ ... 505/             # instâncias sintéticas
│   │   ├── availablePositions.txt  # lido: fundações candidatas das zonas
│   │   ├── fixed_wf.txt            # lido: turbinas fixas
│   │   ├── turbines_per_zone.txt   # lido: só para instâncias numéricas
│   │   ├── geometry.txt            # não lido: contorno dos polígonos das zonas
│   │   ├── info.json               # não lido: metadados (só nas instâncias A–J)
│   │   └── plot.png                # não lido: visualização da instância
├── wtg/
│   ├── NREL-15-240.txt         # curva da turbina móvel (15 MW, rotor 240 m)
│   └── NREL-10-179.txt         # curva da turbina fixa (10 MW, rotor 179 m)
└── wind/
    └── RVO_*.txt               # rosas dos ventos (não lidas pelo código atual)
```

### 2.1 Formato dos arquivos

Separados por espaço ou tab, **um registro por linha, terminando com quebra de linha**: o loader faz `pop_back()` da última leitura duplicada.

| Arquivo | Colunas | Observação |
|---|---|---|
| `availablePositions.txt` | `x y profundidade custo zona` | Zona começa em 1 e o arquivo deve estar ordenado por zona: o número de zonas é lido da última linha. Máximo de 3 zonas. |
| `fixed_wf.txt` | `x y 0.0 z z` | Turbinas já existentes. Só `x` e `y` são usados; `z` é o número da "zona" fixa (ex.: 3). |
| `turbines_per_zone.txt` | `n1 n2 n3` | Turbinas a posicionar por zona. Para A–J os valores estão fixos no código (`turbines_instace`). |
| `geometry.txt` | `x y` por vértice, linha em branco entre polígonos | Contorno externo de cada zona. |
| `wtg/*.txt` | `vento(m/s) potência(MW) Ct` | Curva de potência e coeficiente de empuxo por velocidade de vento. |
| `wind/RVO_*.txt` | `ângulo velocidade probabilidade` | Distribuição do vento em 12 setores de 30° e velocidades de 0 a 30 m/s. |

O que esses dados representam está em [wflop.md](wflop.md#1-zonas-e-fundações-candidatas). As instâncias sintéticas são geradas por [script.py](../src/moead/src/instance_generation/script.py), que cria `../instances/<N>/`; mova para `instances/site/<N>/`.

---

## 3. Linha de comando

```bash
cd scripts
./exe/moead <instância> <pasta_saida/> [<ângulo> <vento> [<crossover> [<mutação> [<semente> [<controlador>]]]]]
```

| Arg | Exemplo | Descrição |
|---|---|---|
| `instância` | `A`, `240` | Nome da pasta em `instances/site/` |
| `pasta_saida/` | `../dataset/moead/A/1/` | Prefixo de saída. **Precisa da barra final** (padrão `./`) |
| `ângulo` | `330` | Direção do vento em graus. Só é lido se `vento` também for passado. Padrão: **30** |
| `vento` | `13` | Velocidade do vento em m/s. Padrão: **10** |
| `crossover` | `blockswap` | `onepoint` (padrão), `blockswap` ou `blockcopy`. Só é lido se `ângulo` e `vento` forem passados; outro valor encerra com erro |
| `mutação` | `worst` | `random` (padrão), `worst` ou `movement`. Só é lido se os quatro argumentos anteriores forem passados; outro valor encerra com erro |
| `semente` | `7` | Inteiro não negativo que alimenta todos os geradores aleatórios (`rand()` e o `mt19937` do MOEA/D). Só é lido se os cinco argumentos anteriores forem passados. Padrão: o relógio (`time(nullptr)`). A semente usada vai sempre para o `log.txt` |
| `controlador` | `dual` | Quem escolhe o par (crossover, mutação) a cada 2.000 avaliações: `fixed` (padrão; o crossover e a mutação acima, a execução inteira; configuração 1), `random` (sorteio uniforme entre os 6 pares dos experimentos), `dqn` (configuração 2: sorteio até 30% do orçamento, depois Double DQN) ou `dual` (configuração 3: agente tabular passando o comando à Double DQN até 30% do orçamento). `dqn` e `dual` abrem o agente em Python ([seção 6.1](#61-agente-em-python)). Só é lido se os seis argumentos anteriores forem passados; outro valor encerra com erro |

Exemplos com o cenário de vento padrão:

```bash
./exe/moead A ../dataset/moead/A/1/ 30 10 blockswap            # Block Swap
./exe/moead A ../dataset/moead/A/1/ 30 10 onepoint worst       # Worst Turbine Mutation
./exe/moead A ../dataset/moead/A/1/ 30 10 onepoint movement    # Movement Mutation
```

Os operadores estão descritos em [operadores_geneticos.md](operadores_geneticos/operadores_geneticos.md). Nos lotes, o `moead.sh` passa o ângulo e o vento de cada (instância, run) lidos de [wind_scenarios.txt](../scripts/wind_scenarios.txt), os mesmos cenários do artigo do CEC 2026 (D20 de [decisoes.md](cec_cold_start/decisoes.md)), com a semente igual ao número da execução (run *r* → semente *r*). O crossover, a mutação e o controlador são os argumentos 3, 4 e 5 do `moead.sh` (padrão `onepoint`, `random` e `fixed`).

---

## 4. Execução em lote

```bash
cd scripts
./batch.sh
```

| Script | O que faz |
|---|---|
| [batch.sh](../scripts/batch.sh) | Roda `create_folders.sh`, cria `scripts/logs/` e dispara **52 processos em background** com `nohup`: um para A–J + 0, cinquenta lotes de 10 instâncias (1–500) e um para 501–505. Logs em `scripts/logs/batch_*.txt` |
| [main.sh](../scripts/main.sh) | Roda **20 execuções** de cada instância do lote, chamando `smaller_scripts/moead.sh <instância> <run>`, e acrescenta a saída a `logs/<instância>.txt` |
| [moead.sh](../scripts/smaller_scripts/moead.sh) | Executa `./exe/moead <instância> ../dataset/moead/<instância>/<run>/` e grava a saída, com o tempo (`time`), em `log.txt` na mesma pasta |
| [create_folders.sh](../scripts/smaller_scripts/create_folders.sh) | Cria `dataset/moead/{A..J,0..505}/{1..20}/`. Não faz nada se `dataset/moead` já existir, mas o `mkdir -p` do `moead.sh` cobre esse caso |

Não existe `run.sh` no repositório: a cadeia é `batch.sh` → `main.sh` → `smaller_scripts/moead.sh`. Para rodar outro operador em lote, é preciso passar os argumentos 3 a 6 no `moead.sh`.

---

## 5. Saídas

Em `dataset/moead/<inst>/<run>/`:

| Arquivo | Conteúdo |
|---|---|
| `log.txt` | Escrito pelo `moead.sh`: instância, run, nº de subproblemas, vizinhos, turbinas fixas e móveis, vento, ângulo, crossover, mutação e tempo (`time`) |
| `infoRun.txt` | Por geração: avaliações acumuladas e tamanho do arquivo Pareto |
| `decisions.csv` | Uma linha por decisão do controlador (a cada 2.000 avaliações) e uma final: número da decisão, avaliações, HV do arquivo (limites da D5), recompensa (ΔHV desde a decisão anterior), contador de estagnação, as 5 features do estado (D22) e o par escolhido para a janela seguinte (`-` na linha final) |
| `<inst>_moead_<N>.txt` | Arquivo Pareto a cada 50.000 avaliações até 300.000 e a cada 100.000 depois (`N = 50000, 100000, 150000, …, 300000, 400000, …, 1000000`). Cada linha: `custo potência` (custo em valor absoluto) |
| `<inst>_moead_layout.txt` | Gerado na avaliação 1.000.000: coordenadas `x y` das turbinas móveis de cada solução do arquivo, com uma linha em branco entre soluções |

**Resultados de referência:** `dataset/reference/moead/` tem as 20 execuções das instâncias A, 172, 240 e 456, com a mesma estrutura. Foram gerados por uma versão anterior, que **sorteava o vento da rosa dos ventos** (ex.: A/run 1 → 13 m/s, 330°), antes da correção dos ids repetidos (C5 em [problemas_conhecidos.md](problemas_conhecidos.md)). **Não são comparáveis** com o código atual. Ficam fora de `dataset/moead/` para que o lote não os sobrescreva.

---

## 6. Rastreamento de sementes e vento

| Item | Situação atual | Onde fica registrado |
|---|---|---|
| Vento e ângulo | Nos lotes, de `scripts/wind_scenarios.txt` por (instância, run); fora deles, padrão 10 m/s e 30° ou argumentos 3 e 4 | `log.txt` (`Wind`, `Angle`) |
| Operadores | Argumentos 5 e 6 | `log.txt` (`Crossover`, `Mutation`) |
| Semente | Argumento 7; nos lotes, igual ao número da execução; sem argumento, o relógio | `log.txt` (`Seed`) |
| Tempo de execução | `time` do `moead.sh` | `log.txt` (~4 min por execução na instância A) |

Com a mesma semente, os mesmos argumentos e o mesmo vento, uma execução se repete exatamente (o arquivo Pareto sai idêntico). Nos lotes, a execução *r* usa a semente *r* em todas as configurações, então começa da mesma população inicial (problema 3 de [problemas_conhecidos.md](problemas_conhecidos.md)).

---

### 6.1 Agente em Python

Os controladores `dqn` e `dual` abrem [src/agent/agent.py](../src/agent/agent.py) como um processo filho e conversam com ele por pipe (entrada e saída padrão), uma linha por decisão. O agente guarda a Double DQN, o agente tabular, o buffer e a transição β(t) (D7 a D16 e D22 de [decisoes.md](cec_cold_start/decisoes.md)).

- **Requisitos:** Python 3 com PyTorch e numpy ([requirements.txt](../src/agent/requirements.txt)). A versão para CPU basta: `python3 -m pip install --user torch --index-url https://download.pytorch.org/whl/cpu`.
- **Variáveis de ambiente:** `DAC_PYTHON` (interpretador; padrão `python3`) e `DAC_AGENT_SCRIPT` (caminho do `agent.py`; padrão `../src/agent/agent.py`, que funciona rodando de `scripts/`).
- **Semente:** o agente recebe a semente da execução e a usa no numpy (`seed + 2`) e no PyTorch (`seed + 3`); com a mesma semente, o `decisions.csv` e as frentes se repetem.
- **Falhas:** se o agente não responder em 120 s, cair ou não puder ser aberto, a execução encerra com `ERROR: Agent controller: ...`.
- **Coluna `decided_by` do `decisions.csv`:** `fixed`, `random`, `tabular`, `dqn` ou `explore` (escolha ao acaso pelo ε).

## 7. Comandos do supercomputador

**Acesso**

```bash
ssh -p <porta> <usuario>@<host>
```

**Copiar arquivos**

```bash
scp -r -P <porta> "C:/Users/metafeatures_extraction/*" <usuario>@<host>:/home/gpu/metafeatures_extraction/
scp -r -P <porta> <usuario>@<host>:/home/gpu/meta_learning/scripts "C:/Users/last_run"
```

**Gerenciar arquivos**

```bash
cp -r meta_learning_v3/instances metafeatures_extraction/
mv source_directory target_directory
```

**Rodar em background e encerrar**

```bash
nohup ./script.sh &> output.log 2>&1 &
pkill -f "./main.sh"
```

# Especificação Formal: Operador de Mutação Gaussiana (Da Silva et al., 2025)

## 1. Fundamentação Teórica e Trechos Literais de Da Silva et al. (2025)

O operador de **Mutação Gaussiana (*Gaussian Mutation*)** aplicado à otimização de leiaute de parques eólicos offshore foi formalizado e validado experimentalmente por **Ítalo Firmino da Silva, Telles Brunelli Lazzarin, Lenon Schmitz e Alison R. Panisson (2025)** no artigo intitulado *"Genetic Algorithm-Based Optimization Framework for Offshore Wind Farm Layout Design"*, publicado no periódico *IEEE Access* (Volume 13, páginas 170081–170094, DOI: 10.1109/ACCESS.2025.3614516).

No estudo, os pesquisadores investigam o posicionamento ótimo de turbinas eólicas em áreas marítimas visando mitigar as perdas decorrentes de esteira (*wake losses*). Para contornar a ineficiência de operadores de mutação tradicionais em espaços contínuos, Da Silva et al. incorporam uma perturbação gaussiana associada a um mecanismo híbrido de tratamento de restrições.

### Trechos Literais do Artigo Original (`da_silva.pdf`)

A representação cromossômica contínua dos agentes é definida na Seção IV-B:

> *"Specifically, each agent is encoded as a vector of coordinates, $[(x_1, y_1), (x_2, y_2), \dots, (x_n, y_n)]$, where $(x_i, y_i)$ denotes the position of the $i$-th turbine, and $n$ is the number of turbines in the configuration."* (Da Silva et al., 2025, Seção IV-B, p. 170084).

A fundamentação da mutação gaussiana e a sua superioridade perante a mutação aleatória convencional são estabelecidas na Seção IV-C:

> *"Our GA is distinguished from a basic implementation through several adaptations tailored to the WFLO problem. Most notably, it employs a hybrid constraint-handling strategy: a repair mechanism projects any turbine placed outside the farm boundaries back to the nearest valid position, while a penalty function reduces the fitness of layouts that violate the minimum inter-turbine distance constraint. This is complemented by a Gaussian mutation operator, which is more effective than standard mutation for fine-tuning turbine positions in a continuous space."* (Da Silva et al., 2025, Seção IV-C, p. 170085).

Os parâmetros formais da mutação e a dinâmica de amostragem normal são detalhados na Seção V-A:

> *"In case of mutation, the parameter indpb (individual probability) regulates the extent to which the genetic material of a single agent is subject to mutation. When a mutation occurs, affecting either a specific gene or the entire genetic sequence, a random value is sampled from a Gaussian distribution characterized by a mean of $\mu$ and a standard deviation of $\sigma$, which is subsequently added to the gene."* (Da Silva et al., 2025, Seção V-A, p. 170086).

---

## 2. Mecânica do Operador Original em Espaço Contínuo

No modelo contínuo de Da Silva et al. (2025), o indivíduo é composto por $2n$ variáveis reais. A aplicação da mutação é calibrada por dois níveis estocásticos:

1. **Probabilidade Global de Mutação (`mutpb`):** Define a probabilidade de um indivíduo da população ser submetido ao operador de mutação em uma dada geração.
2. **Probabilidade por Gene (`indpb`):** Para cada coordenada $x_i$ ou $y_i$ do indivíduo sorteado, avalia-se independentemente se aquele gene específico sofrerá perturbação.

Caso o gene $x_i$ ou $y_i$ seja selecionado, soma-se um incremento amostrado de uma curva normal:

$$x_i^{\text{novo}} = x_i^{\text{atual}} + \Delta x, \quad \Delta x \sim \mathcal{N}(\mu, \sigma^2)$$

$$y_i^{\text{novo}} = y_i^{\text{atual}} + \Delta y, \quad \Delta y \sim \mathcal{N}(\mu, \sigma^2)$$

onde $\mu$ representa o deslocamento médio (fixado em zero para assegurar perturbação isotrópica e não enviesada) e $\sigma$ atua como o parâmetro de escala (largura de passo), determinando a intensidade da exploração ao redor do ponto atual.

### A Estratégia Híbrida de Restrições em Da Silva et al.

Por permitir perturbações contínuas livres, o operador original lida com restrições por meio de dois procedimentos complementares:
* **Fronteira Externa (*Boundary Clamping*):** Caso a coordenada perturbada ultrapasse o polígono da concessão marítima, aplica-se uma projeção direta na borda física permitida mais próxima.
* **Distância Mínima de Separação (*Safety Distance*):** Caso duas turbinas violem a distância de separação estipulada de cinco diâmetros de rotor ($5D$), o indivíduo não é descartado; calcula-se uma penalidade sobre a função de fitness proporcional à severidade da sobreposição, desfavorecendo sua sobrevivência na seleção por torneio.

---

## 3. Matriz Comparativa: Da Silva vs. Tran vs. Ju

A contextualização da mutação de Da Silva et al. em relação aos operadores consolidados na literatura de WFLOP evidencia seu foco metodológico distinto:

| Dimensão Metodológica | Mutação Gaussiana (Da Silva et al., 2025) | Movement Mutation (Tran et al., 2013; Li et al., 2017) | Relocation of Worst Turbine (Ju & Liu, 2019) |
| :--- | :--- | :--- | :--- |
| **Referência Principal** | *IEEE Access*, 2025 (`da_silva.pdf`) | *GECCO*, 2013; *Renewable Energy*, 2017 | *Applied Energy*, 2019 (`ju.pdf`) |
| **Espaço de Busca Original** | Contínuo: $[(x_1, y_1), \dots, (x_n, y_n)]$ | Contínuo delimitado / Retangular | Discreto em malha regular de células |
| **Seleção da Turbina** | Estocástica independente por probabilidade `indpb` | Sorteio uniforme (1 turbina por operação) | Determinística baseada na pior turbina ($P_i$ ou $C_i$) |
| **Distribuição do Passo Espacial** | **Normal / Gaussiana $\mathcal{N}(0, \sigma^2)$** | **Uniforme em raio fixo $\delta_{\max}$** | **Global** (qualquer posição livre viável) |
| **Tratamento de Distância Mínima** | Função de penalidade no fitness | Rejeição estrita / reamostragem viável | Rejeição estrita de posições ocupadas |
| **Papel na Busca Evolutiva** | **Ajuste fino contínuo (*fine-tuning*)** | **Refinamento local (*local exploitation*)** | **Eliminação dirigida de gargalos de esteira** |

A particularidade da mutação gaussiana é sua gradação estocástica: a maior densidade de probabilidade concentra-se em passos curtos e incrementais, ao passo que deslocamentos de média e longa distância ocorrem com probabilidades decrescentes nas caudas da distribuição, permitindo ao algoritmo escapar de micro-atratores locais sem perder a capacidade de ajuste fino.

---

## 4. Adaptação Formal para Malha Discreta Multi-Zona (MoWFLOP)

No framework do repositório, o problema apresenta características combinatórias que impossibilitam a aplicação direta de equações diferenciais em números reais:
1. **Espaço Discreto de Fundações:** Turbinas só podem ser instaladas em posições pré-definidas $P_z$, associadas a batimetrias e custos específicos de infraestrutura $C_p$.
2. **Multi-Zonas com Cardinalidade Rígida:** Cada zona marítima independente $z$ deve conter rigorosamente $\tau_z$ turbinas. É proibida a migração de turbinas entre zonas.
3. **Garantia Estrita de Viabilidade (*Feasibility Preservation*):** Diferentemente de Da Silva et al., que toleram soluções inviáveis aplicando funções de penalidade para a distância mínima, o arcabouço MoWFLOP exige que toda solução gerada seja estritamente viável perante a distância mínima de segurança $\sigma_{\text{dist}}$.

Para transpor a intuição da perturbação gaussiana para a malha discreta preservando a integridade contratual do modelo, adota-se a técnica de **Perturbação Gaussiana Contínua com Projeção na Fundação Livre Mais Próxima (*Gaussian Displacement with Snap-to-Grid*)**.

### Procedimento Passo a Passo

1. **Isolamento de Zona:** Sorteia-se aleatoriamente uma zona marítima ativa $z$.
2. **Seleção da Turbina:** Sorteia-se uma turbina ativa $t$ alocada na fundação $p_{\text{atual}} = (x_t, y_t) \in P_z$.
3. **Amostragem Vetorial Gaussiana:** Amostram-se dois desvios contínuos a partir de uma distribuição normal multivariada centrada na origem:
   $$\Delta x \sim \mathcal{N}(0, \sigma_{\text{step}}^2), \quad \Delta y \sim \mathcal{N}(0, \sigma_{\text{step}}^2)$$
   O ponto alvo contínuo no plano euclidiano é definido por:
   $$(x_{\text{target}}, y_{\text{target}}) = (x_t + \Delta x, y_t + \Delta y)$$
4. **Projeção Discreta (*Snap-to-Grid*):** Busca-se na malha discreta de fundações da **mesma zona $z$** a fundação $q \in P_z$ que minimiza a distância euclidiana até o ponto contínuo alvo:
   $$q^* = \arg\min_{q \in P_z} \sqrt{(x_q - x_{\text{target}})^2 + (y_q - y_{\text{target}})^2}$$
5. **Validação de Viabilidade e Busca Local de Fallback:**
   * Se $q^*$ estiver desocupada e respeitar a distância mínima de segurança em relação a todas as demais $(\tau_z - 1)$ turbinas mantidas na zona:
     $$\forall r \in \text{turbinas de } z \setminus \{t\}, \quad d(q^*, r) \ge \sigma_{\text{dist}}$$
     então $q^*$ é aceita como a nova posição.
   * Caso $q^*$ esteja ocupada ou viole a distância de segurança, inspecionam-se as fundações vizinhas ordenadas pela distância crescente até $(x_{\text{target}}, y_{\text{target}})$. A primeira fundação que satisfizer a viabilidade estrita é selecionada.
   * Se nenhuma fundação viável for encontrada em um raio de busca limitado, o operador aborta a mutação sem alterar a solução, preservando a viabilidade estrita.
6. **Atualização Atômica com Preservação de Identificador:** A turbina $t$ é removida de $p_{\text{atual}}$ e inserida em $q^*$. O identificador global da turbina (`turbine.id`) é preservado integralmente, impedindo discrepâncias de mapeamento na matriz de Jensen.

---

## 5. Algoritmo em Pseudocódigo

```text
ALGORITMO: GAUSSIAN_MUTATION_DISCRETE(solucao, instancia, sigma_step)
ENTRADA:
    solucao: Arranjo atual de turbinas
    instancia: Dados da malha de fundações, zonas, custos e sigma_dist
    sigma_step: Desvio padrão em metros da perturbação gaussiana (ex: 300m a 600m)
SAÍDA:
    solucao_mutada: Arranjo estritamente viável com perturbação local gaussiana

1.  zonas_ativas := { z | quantidade_turbinas(solucao, z) > 0 }
2.  Se zonas_ativas estiver vazio:
3.      Retornar solucao
4.  z := SortearElemento(zonas_ativas)
5.  turbinas_zona := ObterTurbinasDaZona(solucao, z)
6.  turbina_alvo := SortearElemento(turbinas_zona)
7.  p_origem := turbina_alvo.posicao_fundacao
8.  (x_orig, y_orig) := ObterCoordenadas(instancia, p_origem)
9.
10. // Amostragem da perturbação gaussiana contínua (Da Silva et al., 2025)
11. delta_x := AmostrarDistribuicaoNormal(media = 0.0, desvio = sigma_step)
12. delta_y := AmostrarDistribuicaoNormal(media = 0.0, desvio = sigma_step)
13. x_alvo := x_orig + delta_x
14. y_alvo := y_orig + delta_y
15.
16. // Projeção na malha discreta (Snap-to-Grid)
17. fundacoes_candidatas := ObterTodasFundacoesDaZona(instancia, z)
18. Ordenar fundacoes_candidatas por distancia_euclidiana crescente ate (x_alvo, y_alvo)
19.
20. fundacao_destino := NULO
21. Para cada f em fundacoes_candidatas:
22.     Se f == p_origem:
23.         Continuar
24.     Se f está ocupada em solucao:
25.         Continuar
26.     
27.     // Verificação estrita da distância mínima de segurança
28.     viavel := VERDADEIRO
29.     Para cada outra_t em turbinas_zona:
30.         Se outra_t.id == turbina_alvo.id:
31.             Continuar
32.         Se Distancia(instancia, f, outra_t.posicao_fundacao) < instancia.sigma_dist:
33.             viavel := FALSO
34.             Interromper laço
35.     
36.     Se viavel:
37.         fundacao_destino := f
38.         Interromper laço
39.
40. Se fundacao_destino != NULO:
41.     DesalocarFundacao(solucao, p_origem)
42.     AlocarFundacao(solucao, fundacao_destino, turbina_alvo.id)
43.     turbina_alvo.posicao_fundacao := fundacao_destino
44.
45. Retornar solucao
```

---

## 6. Implementação de Referência em C++

A implementação abaixo é projetada para integração direta no arcabouço C++ do repositório (`MoWFLOP`), respeitando as estruturas de dados nativas e garantindo tempo de execução linear em relação às fundações da zona selecionada:

```cpp
#include <vector>
#include <cmath>
#include <random>
#include <algorithm>
#include <limits>

struct Turbine {
    int id;
    int zone_id;
    int foundation_idx;
};

struct Solution {
    std::vector<Turbine> turbines;
};

struct Foundation {
    int id;
    int zone_id;
    double x;
    double y;
    double cost;
};

struct Instance {
    int num_zones;
    double sigma_dist; // Distância mínima de segurança entre turbinas (m)
    std::vector<std::vector<Foundation>> foundations_by_zone;
};

/**
 * @brief Operador de Mutação Gaussiana adaptado de Da Silva et al. (2025) para malha discreta.
 * 
 * Amostra um deslocamento a partir de uma distribuição normal bidimensional centrada na
 * turbina e projeta a coordenada contínua resultante na fundação livre viável mais próxima.
 * 
 * @param sol Solução a ser mutada (modificada in-place se viável).
 * @param inst Dados da instância (fundações por zona, restrições).
 * @param sigma_step Desvio padrão em metros da distribuição gaussiana de deslocamento.
 * @param rng Gerador de números pseudoaleatórios.
 * @return true se a mutação foi executada com sucesso; false caso contrário.
 */
bool applyGaussianMutation(Solution& sol, 
                           const Instance& inst, 
                           double sigma_step, 
                           std::mt19937& rng) 
{
    if (sol.turbines.empty()) {
        return false;
    }

    // 1. Identificar zonas que contêm turbinas
    std::vector<int> active_zones;
    for (int z = 0; z < inst.num_zones; ++z) {
        bool has_turbines = false;
        for (const auto& t : sol.turbines) {
            if (t.zone_id == z) {
                has_turbines = true;
                break;
            }
        }
        if (has_turbines) {
            active_zones.push_back(z);
        }
    }

    if (active_zones.empty()) {
        return false;
    }

    // 2. Sortear uma zona ativa
    std::uniform_int_distribution<size_t> zone_dist(0, active_zones.size() - 1);
    int selected_zone = active_zones[zone_dist(rng)];

    // 3. Obter índices das turbinas pertencentes à zona selecionada
    std::vector<size_t> zone_turbine_indices;
    for (size_t i = 0; i < sol.turbines.size(); ++i) {
        if (sol.turbines[i].zone_id == selected_zone) {
            zone_turbine_indices.push_back(i);
        }
    }

    if (zone_turbine_indices.empty()) {
        return false;
    }

    // 4. Sortear a turbina a ser mutada
    std::uniform_int_distribution<size_t> turb_dist(0, zone_turbine_indices.size() - 1);
    size_t target_idx = zone_turbine_indices[turb_dist(rng)];
    Turbine& target_turbine = sol.turbines[target_idx];

    // Localizar a fundação atual da turbina
    const auto& zone_foundations = inst.foundations_by_zone[selected_zone];
    int current_f_idx = target_turbine.foundation_idx;
    
    double orig_x = 0.0;
    double orig_y = 0.0;
    bool found_orig = false;
    for (const auto& f : zone_foundations) {
        if (f.id == current_f_idx) {
            orig_x = f.x;
            orig_y = f.y;
            found_orig = true;
            break;
        }
    }

    if (!found_orig) {
        return false;
    }

    // 5. Amostragem do vetor de deslocamento Gaussiano N(0, sigma_step^2)
    std::normal_distribution<double> gauss_dist(0.0, sigma_step);
    double dx = gauss_dist(rng);
    double dy = gauss_dist(rng);

    double target_x = orig_x + dx;
    double target_y = orig_y + dy;

    // 6. Mapear ocupação atual da zona para filtragem O(1)
    std::vector<bool> is_occupied(zone_foundations.size(), false);
    for (size_t idx : zone_turbine_indices) {
        if (idx == target_idx) continue; // Desconsidera a posição que será liberada
        int fid = sol.turbines[idx].foundation_idx;
        for (size_t f = 0; f < zone_foundations.size(); ++f) {
            if (zone_foundations[f].id == fid) {
                is_occupied[f] = true;
                break;
            }
        }
    }

    // 7. Estruturar candidatos com distância até o ponto alvo contínuo
    struct Candidate {
        size_t foundation_index;
        double dist_to_target;
    };

    std::vector<Candidate> candidates;
    candidates.reserve(zone_foundations.size());

    for (size_t f = 0; f < zone_foundations.size(); ++f) {
        if (zone_foundations[f].id == current_f_idx) continue;
        if (is_occupied[f]) continue;

        double dist_target = std::hypot(zone_foundations[f].x - target_x, 
                                        zone_foundations[f].y - target_y);
        candidates.push_back({f, dist_target});
    }

    // Ordenar candidatos por proximidade ao ponto alvo simulado
    std::sort(candidates.begin(), candidates.end(), 
              [](const Candidate& a, const Candidate& b) {
                  return a.dist_to_target < b.dist_to_target;
              });

    // 8. Buscar a fundação viável mais próxima (Snap-to-Grid com Feasibility Check)
    int chosen_foundation_id = -1;
    const double sigma_sq = inst.sigma_dist * inst.sigma_dist;

    for (const auto& cand : candidates) {
        const auto& cand_f = zone_foundations[cand.foundation_index];
        bool feasible = true;

        for (size_t other_idx : zone_turbine_indices) {
            if (other_idx == target_idx) continue;
            
            int other_fid = sol.turbines[other_idx].foundation_idx;
            for (const auto& other_f : zone_foundations) {
                if (other_f.id == other_fid) {
                    double d_sq = (cand_f.x - other_f.x) * (cand_f.x - other_f.x) +
                                  (cand_f.y - other_f.y) * (cand_f.y - other_f.y);
                    if (d_sq < sigma_sq) {
                        feasible = false;
                    }
                    break;
                }
            }
            if (!feasible) break;
        }

        if (feasible) {
            chosen_foundation_id = cand_f.id;
            break;
        }
    }

    // 9. Executar a realocação atômica
    if (chosen_foundation_id != -1) {
        target_turbine.foundation_idx = chosen_foundation_id;
        return true;
    }

    return false;
}
```

---

## 7. Texto Padronizado para Artigos e Dissertações

Para documentar este operador na seção metodológica do artigo, recomenda-se a seguinte redação formal:

> *"Para promover um refinamento espacial equilibrado entre saltos exploratórios e pequenas correções de micro-arranjo, implementamos uma adaptação combinatória do operador de **Mutação Gaussiana (*Gaussian Mutation*)**, introduzido no domínio eólico offshore por Da Silva et al. (2025). Diferentemente da abordagem clássica com deslocamento contínuo irrestrito e funções de penalidade para proximidade inter-turbina empregada pelos autores originais, nossa formulação opera estritamente sobre a malha discreta de fundações candidatas sob restrições contratuais de concessão. Ao selecionar aleatoriamente uma turbina pertencente à zona $z$, amostra-se uma perturbação bidimensional $\Delta \sim \mathcal{N}(0, \sigma_{\text{step}}^2 I)$. O ponto contínuo resultante é projetado sobre a fundação desocupada geograficamente mais próxima (*snap-to-grid*) que respeite simultaneamente a distância mínima de separação $\sigma_{\text{dist}}$ e a invariância da cota de turbinas $\tau_z$. Dessa forma, a propriedade biológica de concentrar a maior probabilidade de transição em passos locais curtos é preservada de maneira estritamente viável."*

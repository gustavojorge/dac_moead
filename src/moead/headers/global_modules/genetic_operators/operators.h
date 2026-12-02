#ifndef OPERATORS_H
#define OPERATORS_H

#include <string>
#include <vector>
#include "../generate_initial_population/population.h"

extern const std::vector<std::string> CROSSOVER_NAMES;
extern const std::vector<std::string> MUTATION_NAMES;

int crossover_index(const std::string &name);
int mutation_index(const std::string &name);
Solution apply_crossover(int crossover_id, Solution &base_solution, Solution &donor_solution);
void apply_mutation(int mutation_id, Solution &solution, double cost_weight);

#endif

#ifndef UNIFORM_CROSSOVER_H
#define UNIFORM_CROSSOVER_H

#include "../generate_initial_population/population.h"
#include "../../adaptative_grid/BoundedParetoSet.h"

Solution uniform_crossover(Solution &base_solution, Solution &donor_solution);

#endif

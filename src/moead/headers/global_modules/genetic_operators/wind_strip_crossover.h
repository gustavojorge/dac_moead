#ifndef WIND_STRIP_CROSSOVER_H
#define WIND_STRIP_CROSSOVER_H

#include "../generate_initial_population/population.h"
#include "../../adaptative_grid/BoundedParetoSet.h"

Solution wind_strip_crossover(Solution &base_solution, Solution &donor_solution);

#endif

#ifndef EVALUATION_H
#define EVALUATION_H

#include "generate_initial_population/population.h"

bool register_evaluation(Solution &solution);
bool evaluate_and_register(Solution &solution);
void reset_evaluation_window();
long long evaluation_window_size();
long long evaluation_window_accepted();

#endif

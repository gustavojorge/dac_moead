#include "../../../../headers/global_modules/generate_initial_population/population.h"
#include "../../../../headers/global_modules/generate_initial_population/generate_rSolution.h"
#include "../../../../headers/global_modules/evaluation.h"

#include <iostream>
#include <time.h>
using namespace std;

vector<Solution> create_initial_population(int size_population) {

  vector<Solution> population;

  for (int i = 0; i < size_population; i++) {
    Solution sol = generate_solution();
    population.push_back(sol);
    register_evaluation(sol);
  }

  return population;
}
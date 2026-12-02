#include "../../../../headers/metaheuristics/moead/modules/controller.h"
#include "../../../../headers/global_modules/genetic_operators/operators.h"
#include <random>
#include <vector>

using namespace std;

static const vector<string> EXPERIMENT_CROSSOVERS = {"onepoint", "blockswap"};

static vector<pair<int, int>> experiment_pairs;
static mt19937 controller_gen;

void controller_init(){
  controller_gen.seed(seed + 1);

  experiment_pairs.clear();
  for(const string &crossover_name : EXPERIMENT_CROSSOVERS){
    for(const string &mutation_name : MUTATION_NAMES){
      experiment_pairs.push_back({crossover_index(crossover_name), mutation_index(mutation_name)});
    }
  }
}

pair<int, int> controller_decide(){
  if(controller_type == "random"){
    uniform_int_distribution<> dis(0, experiment_pairs.size() - 1);
    return experiment_pairs[dis(controller_gen)];
  }

  return {crossover_index(crossover_type), mutation_index(mutation_type)};
}

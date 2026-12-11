#include "../../../headers/global_modules/genetic_operators/operators.h"
#include "../../../headers/global_modules/genetic_operators/crossover.h"
#include "../../../headers/global_modules/genetic_operators/block_swap_crossover.h"
#include "../../../headers/global_modules/genetic_operators/block_copy_crossover.h"
#include "../../../headers/global_modules/genetic_operators/uniform_crossover.h"
#include "../../../headers/global_modules/genetic_operators/wind_strip_crossover.h"
#include "../../../headers/global_modules/genetic_operators/mutation.h"
#include "../../../headers/global_modules/genetic_operators/worst_turbine_mutation.h"
#include "../../../headers/global_modules/genetic_operators/movement_mutation.h"

using namespace std;

const vector<string> CROSSOVER_NAMES = {"onepoint", "blockswap", "blockcopy", "uniform", "windstrip"};
const vector<string> MUTATION_NAMES = {"random", "worst", "movement"};

static void random_mutation_adapter(Solution &solution, double){
  mutation(solution);
}

static void movement_mutation_adapter(Solution &solution, double){
  movement_mutation(solution);
}

static Solution (*const crossover_operators[])(Solution&, Solution&) = {crossover, block_swap_crossover, block_copy_crossover, uniform_crossover, wind_strip_crossover};
static void (*const mutation_operators[])(Solution&, double) = {random_mutation_adapter, worst_turbine_mutation, movement_mutation_adapter};

static int find_name(const vector<string> &names, const string &name){
  for(int i = 0; i < (int) names.size(); i++){
    if(names[i] == name){
      return i;
    }
  }
  return -1;
}

int crossover_index(const string &name){
  return find_name(CROSSOVER_NAMES, name);
}

int mutation_index(const string &name){
  return find_name(MUTATION_NAMES, name);
}

Solution apply_crossover(int crossover_id, Solution &base_solution, Solution &donor_solution){
  return crossover_operators[crossover_id](base_solution, donor_solution);
}

void apply_mutation(int mutation_id, Solution &solution, double cost_weight){
  mutation_operators[mutation_id](solution, cost_weight);
}

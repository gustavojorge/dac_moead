#include <utility>
#include <vector>
#include <iostream>
#include <ctime> 
#include <algorithm>
#include <random>
#include <fstream>
#include <iomanip>
#include <cmath>

#include "../../../headers/global_modules/generate_initial_population/population.h"
#include "../../../headers/global_modules/generate_initial_population/generate_rSolution.h"

#include "../../../headers/metaheuristics/moead/modules/generate_weight_vectors.h"
#include "../../../headers/metaheuristics/moead/modules/generate_neighborhood.h"
#include "../../../headers/metaheuristics/moead/modules/get_best_z_point.h"
#include "../../../headers/metaheuristics/moead/modules/tchebycheff.h"
#include "../../../headers/metaheuristics/moead/modules/controller.h"
#include "../../../headers/metaheuristics/moead/modules/search_state.h"

#include "../../../headers/global_modules/genetic_operators/mutation.h"
#include "../../../headers/global_modules/genetic_operators/worst_turbine_mutation.h"
#include "../../../headers/global_modules/genetic_operators/movement_mutation.h"
#include "../../../headers/global_modules/genetic_operators/crossover.h"
#include "../../../headers/global_modules/genetic_operators/block_swap_crossover.h"
#include "../../../headers/global_modules/genetic_operators/block_copy_crossover.h"
#include "../../../headers/global_modules/genetic_operators/operators.h"

#include "../../../headers/global_modules/dominates.h"
#include "../../../headers/global_modules/isEqual.h"

#include "../../../headers/metaheuristics/moead/moead.h"

using namespace std;

static void log_decision(ofstream &decisions, int decision, const SearchState &state, double agent_reward, const string &crossover_name, const string &mutation_name, const string &source){
  decisions << decision << "," << countRevalue << "," << state.hypervolume << "," << state.reward << ",";
  if(!isnan(agent_reward)){
    decisions << agent_reward;
  }
  decisions << "," << state.stagnation;
  for(double feature : state.features){
    decisions << "," << feature;
  }
  decisions << "," << crossover_name << "," << mutation_name << "," << source << "\n";
}

void moead(vector<Solution>& population){

  //Initializing the random number generator 
  mt19937 gen(seed);

  //MOAED parameters 
  int size_population = population.size();
  double input_cross_prob = 0.5;
  double input_mutation_prob = 0.5;
  int number_of_neighbors = 10;

  // Step 1.1: Initialize EP (External Population)
  //The EP vector will contain only the non-dominated and not equal solutions from the initial population

  //Building the lambda vector, ie, the vector of weights to each subproblem i
  vector<pair<double, double>> lambda_vector = build_weight_vector(size_population); 

  //Step 1.2: Building the neighborhood (B) of each lambda vector i (or each subproblem i)
  vector<vector<int>> neighborhood = build_neighborhood(number_of_neighbors, lambda_vector, size_population);
  
  //Step 1.4: z_point
  pair<double, double> z_point = get_best_z_point(population);

  /*Step 1.3: tch_vector = vector with the value of tchebycheff function to each subproblem (weight vector) i 
  Each index i of tch_vector (to reference the lambda vector i, neighborhood i of a subproblem i) contains the TCH of the subproblem i*/
  vector<double> tch_vector(size_population);

  for(int i = 0; i < tch_vector.size(); i++){
    tch_vector[i] = calculate_gte(population[i].fitness, lambda_vector[i], z_point);
  }
  
  //Step 2: Update

  int generation = 0;

  ofstream infoRun(root_folder + "infoRun.txt");

  // Step 2.0: The controller chooses the (crossover, mutation) pair every DECISION_INTERVAL evaluations
  ofstream decisions(root_folder + "decisions.csv");
  decisions << setprecision(12) << "decision,evaluations,hypervolume,reward,agent_reward,stagnation_count";
  for(const string &name : STATE_FEATURE_NAMES){
    decisions << "," << name;
  }
  decisions << ",crossover,mutation,decided_by\n";

  controller_init();
  search_state_init();
  int decision = 0;
  SearchState state = search_state_measure(true);
  ControllerChoice choice = controller_decide(state);
  pair<int, int> action = choice.pair;
  log_decision(decisions, decision, state, choice.agent_reward, CROSSOVER_NAMES[action.first], MUTATION_NAMES[action.second], choice.source);
  int last_decision = countRevalue;

  while (countRevalue < stop_criteria) {

    if (countRevalue - last_decision >= DECISION_INTERVAL) {
      decision++;
      state = search_state_measure(false);
      choice = controller_decide(state);
      action = choice.pair;
      log_decision(decisions, decision, state, choice.agent_reward, CROSSOVER_NAMES[action.first], MUTATION_NAMES[action.second], choice.source);
      last_decision = countRevalue;
    }

    infoRun << "Generation " << generation << " | Revalues: " << countRevalue << " | GridSize: " << pareto->getSize() << endl;

    for (int i = 0; i < size_population; i++) {

      if (countRevalue >= stop_criteria) {
        break;
      }

      // Step 2.1: Reproduction
      // Randomly select two indices k and l from the neighborhood B(i)
      uniform_int_distribution<> dis(0, number_of_neighbors - 1);
      int k = neighborhood[i][dis(gen)];
      int l = neighborhood[i][dis(gen)];

      while (k == l) {
        l = neighborhood[i][dis(gen)];
      }

      Solution * parentA = new Solution;
      Solution * parentB = new Solution;
      *parentA = population[k];
      *parentB = population[l];

      Solution * child1 = new Solution;
      Solution * child2 = new Solution;
      *child1 = *parentA;
      *child2 = *parentB;

      // Generate new solution y using genetic operators

      //CROSSOVER

      if((static_cast<double>(rand()) / RAND_MAX) < input_cross_prob){ 
        *child1 = apply_crossover(action.first, *parentA, *parentB);
        *child2 = apply_crossover(action.first, *parentB, *parentA);
      }

      if((static_cast<double>(rand()) / RAND_MAX) < input_mutation_prob){
        apply_mutation(action.second, *child1, lambda_vector[i].first);
        apply_mutation(action.second, *child2, lambda_vector[i].first);
      }

      delete parentA;
      delete parentB;
      
      // Step 2.3: Update of z point
      for(const auto sol : pareto->getElementos()){
        z_point.first = max(z_point.first, sol->fitness.first);
        z_point.second = max(z_point.second, sol->fitness.second);
      }

      // Step 2.4: Neighboring solutions update
      for (int j : neighborhood[i]) {
        double child1_tch = calculate_gte(child1->fitness, lambda_vector[j], z_point);
        double sol1_pop = calculate_gte(population[j].fitness, lambda_vector[j], z_point);
        if (child1_tch <= sol1_pop) {
          population[j] = *child1;
        }
        
        double child2_tch = calculate_gte(child2->fitness, lambda_vector[j], z_point);
        double sol2_pop = calculate_gte(population[j].fitness, lambda_vector[j], z_point);
        if (child2_tch <= sol2_pop) {
          population[j] = *child2;
        }
      }
      delete child1;
      delete child2;
    }
    generation++;
  }
  
  infoRun.close();

  decision++;
  state = search_state_measure(false);
  double final_reward = controller_finish(state);
  log_decision(decisions, decision, state, final_reward, "-", "-", "-");
  decisions.close();

}
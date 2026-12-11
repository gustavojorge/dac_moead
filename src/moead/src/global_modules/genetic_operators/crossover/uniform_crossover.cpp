#include "../../../../headers/global_modules/generate_initial_population/population.h"
#include "../../../../headers/global_modules/genetic_operators/uniform_crossover.h"
#include "../../../../headers/global_modules/evaluation.h"
#include <cstdlib>
#include <vector>

using namespace std;

static void add_turbine(Solution &offspring_solution, Turbine turbine, int zone, int &id_new){
  turbine.id = id_new;
  offspring_solution.grid[zone][turbine.index] = id_new;
  offspring_solution.turbines[zone].push_back(turbine);
  id_new++;
}

static void uniform_zone(Solution &base_solution, Solution &donor_solution, Solution &offspring_solution, int zone, int &id_new){
  offspring_solution.grid[zone].assign(foundations[zone].size(), 0);

  vector<Turbine> candidates;
  for(const Turbine &t : base_solution.turbines[zone]){
    if(donor_solution.grid[zone][t.index] != 0){
      add_turbine(offspring_solution, t, zone, id_new);
    } else {
      candidates.push_back(t);
    }
  }
  for(const Turbine &t : donor_solution.turbines[zone]){
    if(base_solution.grid[zone][t.index] == 0){
      candidates.push_back(t);
    }
  }

  while(offspring_solution.turbines[zone].size() < base_solution.turbines[zone].size() && !candidates.empty()){
    int k = rand() % candidates.size();
    add_turbine(offspring_solution, candidates[k], zone, id_new);
    candidates[k] = candidates.back();
    candidates.pop_back();
  }
}

static bool same_layout(Solution &a, Solution &b){
  for(int z = 0; z < num_zones; z++){
    for(int p = 0; p < (int) a.grid[z].size(); p++){
      if((a.grid[z][p] != 0) != (b.grid[z][p] != 0)){
        return false;
      }
    }
  }
  return true;
}

Solution uniform_crossover(Solution &base_solution, Solution &donor_solution){

  Solution offspring_solution;
  offspring_solution.grid.resize(num_zones);
  offspring_solution.turbines.resize(num_zones);

  int id_new = fixd.size();

  for(int z = 0; z < num_zones; z++){
    uniform_zone(base_solution, donor_solution, offspring_solution, z, id_new);
  }

  if(same_layout(offspring_solution, base_solution)){
    return base_solution;
  }

  if(same_layout(offspring_solution, donor_solution)){
    return donor_solution;
  }

  evaluate_and_register(offspring_solution);

  return offspring_solution;
}

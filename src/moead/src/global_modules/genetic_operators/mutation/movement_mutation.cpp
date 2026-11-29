#include "../../../../headers/global_modules/generate_initial_population/population.h"
#include "../../../../headers/global_modules/genetic_operators/movement_mutation.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <string>
#include <vector>

using namespace std;

static double kth_free_distance(Solution &solution, int zone, Turbine &turbine, int k){
  vector<double> distances;
  for(int p = 0; p < (int) solution.grid[zone].size(); p++){
    if(solution.grid[zone][p] == 0){
      distances.push_back(hypot(foundations[zone][p].x - turbine.x, foundations[zone][p].y - turbine.y));
    }
  }
  nth_element(distances.begin(), distances.begin() + (k - 1), distances.end());
  return distances[k - 1];
}

void movement_mutation(Solution &solution){

  int zone = rand() % solution.turbines.size();
  vector<Turbine> &zone_turbines = solution.turbines[zone];
  int zone_size = solution.grid[zone].size();
  int num_turbines = zone_turbines.size();

  if(num_turbines == 0 || num_turbines >= zone_size){
    return;
  }

  int k = min(zone_size / num_turbines, zone_size - num_turbines);
  Turbine &turbine = zone_turbines[rand() % num_turbines];
  double radius = kth_free_distance(solution, zone, turbine, k);

  vector<int> candidates;
  for(int p = 0; p < zone_size; p++){
    if(solution.grid[zone][p] == 0 && hypot(foundations[zone][p].x - turbine.x, foundations[zone][p].y - turbine.y) <= radius){
      candidates.push_back(p);
    }
  }

  int destination = candidates[rand() % candidates.size()];

  solution.grid[zone][turbine.index] = 0;
  solution.grid[zone][destination] = turbine.id;
  turbine.index = destination;
  turbine.x = foundations[zone][destination].x;
  turbine.y = foundations[zone][destination].y;

  calculate_cost(solution);
  calculate_power(solution);

  Solution *sol = new Solution(solution);
  pareto->adicionarSol(sol);

  countRevalue++;

  if(countRevalue % 100000 == 0){
    string path = instance + "_" + algorithm + "_" + to_string(countRevalue) + ".txt";

    pareto->printAllSolutions(root_folder + path);

    if(countRevalue >= stop_criteria){
      pareto->printAllSolutionsLayout(root_folder + instance + "_" + algorithm + "_layout.txt");
    }
  }

  delete sol;
}

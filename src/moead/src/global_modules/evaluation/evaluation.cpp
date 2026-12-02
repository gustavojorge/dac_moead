#include "../../../headers/global_modules/evaluation.h"
#include <string>

using namespace std;

bool register_evaluation(Solution &solution){

  Solution * sol = new Solution(solution);
  bool accepted = pareto->adicionarSol(sol);

  delete sol;

  countRevalue++;

  if(countRevalue % 100000 == 0){
    string path = instance + "_" + algorithm + "_" + to_string(countRevalue) + ".txt";
    pareto->printAllSolutions(root_folder + path);

    if(countRevalue >= stop_criteria){
      pareto->printAllSolutionsLayout(root_folder + instance + "_" + algorithm + "_layout.txt");
    }
  }

  return accepted;
}

bool evaluate_and_register(Solution &solution){

  calculate_cost(solution);
  calculate_power(solution);

  return register_evaluation(solution);
}

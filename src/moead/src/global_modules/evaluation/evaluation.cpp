#include "../../../headers/global_modules/evaluation.h"
#include <string>

using namespace std;

static long long window_size = 0;
static long long window_accepted = 0;

static bool is_snapshot(int evaluations){
  return evaluations == 25000 || evaluations % 100000 == 0 || (evaluations <= 300000 && evaluations % 50000 == 0);
}

bool register_evaluation(Solution &solution){

  Solution * sol = new Solution(solution);
  bool accepted = pareto->adicionarSol(sol);

  delete sol;

  window_size++;
  if(accepted){
    window_accepted++;
  }

  countRevalue++;

  if(is_snapshot(countRevalue)){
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

void reset_evaluation_window(){
  window_size = 0;
  window_accepted = 0;
}

long long evaluation_window_size(){
  return window_size;
}

long long evaluation_window_accepted(){
  return window_accepted;
}

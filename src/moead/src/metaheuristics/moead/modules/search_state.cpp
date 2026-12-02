#include "../../../../headers/metaheuristics/moead/modules/search_state.h"
#include "../../../../headers/global_modules/evaluation.h"
#include <algorithm>
#include <cmath>
#include <utility>

using namespace std;

const vector<string> STATE_FEATURE_NAMES = {"fe", "stagnation", "log_dhv", "spacing", "entry_rate"};

static double cost_min, cost_max, power_max;
static double last_hypervolume = 0.0;
static int stagnation_counter = 0;

static void compute_bounds(){
  cost_min = 0.0;
  cost_max = 0.0;
  for(int z = 0; z < num_zones; z++){
    vector<double> costs;
    for(const Foundation &f : foundations[z]){
      costs.push_back(f.cost);
    }
    sort(costs.begin(), costs.end());
    int n = turbines_per_zone[z];
    for(int k = 0; k < n; k++){
      cost_min += costs[k];
      cost_max += costs[costs.size() - 1 - k];
    }
  }

  double cube = (double) wind * wind * wind;
  int mobile = 0;
  for(int z = 0; z < num_zones; z++){
    mobile += turbines_per_zone[z];
  }
  power_max = 0.6127 * cube * mobile * power;
  for(const Turbine &t : fixd){
    power_max += 0.6127 * cube * t.power;
  }
}

static vector<pair<double, double>> normalized_archive(){
  vector<pair<double, double>> points;
  for(const Solution *s : pareto->getElementos()){
    double cost = -s->fitness.first;
    double pw = s->fitness.second;
    points.push_back({(cost - cost_min) / (cost_max - cost_min), (power_max - pw) / power_max});
  }
  sort(points.begin(), points.end());
  return points;
}

double archive_hypervolume(){
  double area = 0.0, previous = 1.0, best = INFINITY;
  for(const auto &p : normalized_archive()){
    if(p.second < best && p.first < 1.0 && p.second < 1.0){
      area += (1.0 - p.first) * (previous - p.second);
      previous = p.second;
      best = p.second;
    }
  }
  return area;
}

static double spacing_feature(){
  vector<pair<double, double>> points = normalized_archive();
  int n = points.size();
  if(n < 3){
    return 0.0;
  }

  vector<double> nearest(n, INFINITY);
  for(int i = 0; i < n; i++){
    for(int j = 0; j < n; j++){
      if(i != j){
        double d = fabs(points[i].first - points[j].first) + fabs(points[i].second - points[j].second);
        nearest[i] = min(nearest[i], d);
      }
    }
  }

  double mean = 0.0;
  for(double d : nearest){
    mean += d;
  }
  mean /= n;
  if(mean <= 0.0){
    return 0.0;
  }

  double sum = 0.0;
  for(double d : nearest){
    sum += (mean - d) * (mean - d);
  }
  double ratio = sqrt(sum / (n - 1)) / mean;
  return ratio / (1.0 + ratio);
}

void search_state_init(){
  compute_bounds();
  last_hypervolume = archive_hypervolume();
  stagnation_counter = 0;
}

SearchState search_state_measure(bool first_decision){
  SearchState state;
  state.hypervolume = archive_hypervolume();
  state.reward = first_decision ? 0.0 : state.hypervolume - last_hypervolume;

  if(!first_decision){
    bool stalled = state.reward / max(state.hypervolume, 1e-12) < STAGNATION_EPSILON;
    stagnation_counter = stalled ? stagnation_counter + 1 : 0;
  }
  state.stagnation = stagnation_counter;

  double log_dhv = log10(max(state.reward, pow(10.0, LOG_DHV_FLOOR)));
  double scaled_log = (log_dhv - LOG_DHV_FLOOR) / (LOG_DHV_CEILING - LOG_DHV_FLOOR);
  long long window = evaluation_window_size();

  state.features = {
    (double) countRevalue / stop_criteria,
    min((double) stagnation_counter / STAGNATION_THRESHOLD, 1.0),
    min(1.0, max(0.0, scaled_log)),
    spacing_feature(),
    window > 0 ? (double) evaluation_window_accepted() / window : 0.0
  };

  reset_evaluation_window();
  last_hypervolume = state.hypervolume;
  return state;
}

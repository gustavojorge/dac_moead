#ifndef SEARCH_STATE_H
#define SEARCH_STATE_H

#include <string>
#include <vector>

const int STATE_SIZE = 5;
const double STAGNATION_EPSILON = 5e-5;
const int STAGNATION_THRESHOLD = 20;
const double LOG_DHV_FLOOR = -8.0;
const double LOG_DHV_CEILING = -1.0;

struct SearchState {
  double hypervolume;
  double reward;
  int stagnation;
  std::vector<double> features;
};

extern const std::vector<std::string> STATE_FEATURE_NAMES;

void search_state_init();
SearchState search_state_measure(bool first_decision);
double archive_hypervolume();

#endif

#ifndef CONTROLLER_H
#define CONTROLLER_H

#include <string>
#include <utility>
#include "search_state.h"

const int DECISION_INTERVAL = 2000;
const int AGENT_TIMEOUT_MS = 120000;

extern std::string controller_type;

struct ControllerChoice {
  std::pair<int, int> pair;
  std::string source;
  double agent_reward;
};

bool controller_is_valid(const std::string &type);
void controller_init();
ControllerChoice controller_decide(const SearchState &state);
double controller_finish(const SearchState &state);

#endif

#ifndef CONTROLLER_H
#define CONTROLLER_H

#include <string>
#include <utility>

const int DECISION_INTERVAL = 2000;

extern std::string controller_type;

void controller_init();
std::pair<int, int> controller_decide();

#endif

#include "../../../../headers/metaheuristics/moead/modules/controller.h"
#include "../../../../headers/global_modules/genetic_operators/operators.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <poll.h>
#include <random>
#include <signal.h>
#include <sstream>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

using namespace std;

static const vector<string> EXPERIMENT_CROSSOVERS = {"onepoint", "blockswap", "windstrip"};

static vector<pair<int, int>> experiment_pairs;
static mt19937 controller_gen;

static pid_t agent_pid = -1;
static FILE *agent_input = nullptr;
static int agent_output = -1;
static string agent_buffer;

bool controller_is_valid(const string &type){
  return type == "fixed" || type == "random" || type == "dqn" || type == "dual";
}

static bool uses_agent(){
  return controller_type == "dqn" || controller_type == "dual";
}

static void agent_failure(const string &message){
  cerr << "ERROR: Agent controller: " << message << endl;
  if(agent_pid > 0){
    kill(agent_pid, SIGKILL);
    waitpid(agent_pid, nullptr, 0);
  }
  exit(1);
}

static void start_agent(){
  int to_agent[2], from_agent[2];
  if(pipe(to_agent) != 0 || pipe(from_agent) != 0){
    agent_failure("could not create pipes");
  }

  const char *python = getenv("DAC_PYTHON") ? getenv("DAC_PYTHON") : "python3";
  const char *script = getenv("DAC_AGENT_SCRIPT") ? getenv("DAC_AGENT_SCRIPT") : "../src/agent/agent.py";
  string seed_text = to_string(seed);
  string budget_text = to_string(stop_criteria);

  agent_pid = fork();
  if(agent_pid < 0){
    agent_failure("could not fork");
  }

  if(agent_pid == 0){
    dup2(to_agent[0], STDIN_FILENO);
    dup2(from_agent[1], STDOUT_FILENO);
    close(to_agent[0]);
    close(to_agent[1]);
    close(from_agent[0]);
    close(from_agent[1]);
    execlp(python, python, script, "--mode", controller_type.c_str(), "--seed", seed_text.c_str(), "--budget", budget_text.c_str(), (char *) nullptr);
    perror("execlp");
    _exit(127);
  }

  close(to_agent[0]);
  close(from_agent[1]);
  agent_input = fdopen(to_agent[1], "w");
  agent_output = from_agent[0];
}

static string agent_message(const string &kind, const SearchState &state){
  ostringstream message;
  message << setprecision(17) << kind << " " << countRevalue << " " << state.reward;
  for(double feature : state.features){
    message << " " << feature;
  }
  return message.str();
}

static string read_agent_line(){
  while(true){
    size_t end = agent_buffer.find('\n');
    if(end != string::npos){
      string line = agent_buffer.substr(0, end);
      agent_buffer.erase(0, end + 1);
      return line;
    }

    struct pollfd fd = {agent_output, POLLIN, 0};
    int ready = poll(&fd, 1, AGENT_TIMEOUT_MS);
    if(ready == 0){
      agent_failure("no answer within the timeout");
    }

    char chunk[256];
    ssize_t n = read(agent_output, chunk, sizeof(chunk));
    if(n <= 0){
      agent_failure("the agent process closed its output");
    }
    agent_buffer.append(chunk, n);
  }
}

void controller_init(){
  controller_gen.seed(seed + 1);

  experiment_pairs.clear();
  for(const string &crossover_name : EXPERIMENT_CROSSOVERS){
    for(const string &mutation_name : MUTATION_NAMES){
      experiment_pairs.push_back({crossover_index(crossover_name), mutation_index(mutation_name)});
    }
  }

  if(uses_agent()){
    start_agent();
  }
}

ControllerChoice controller_decide(const SearchState &state){
  if(controller_type == "random"){
    uniform_int_distribution<> dis(0, experiment_pairs.size() - 1);
    return {experiment_pairs[dis(controller_gen)], "random", NAN};
  }

  if(uses_agent()){
    fprintf(agent_input, "%s\n", agent_message("decide", state).c_str());
    fflush(agent_input);

    istringstream answer(read_agent_line());
    int action;
    string source, reward_text;
    if(!(answer >> action >> source >> reward_text) || action < 0 || action >= (int) experiment_pairs.size()){
      agent_failure("invalid answer");
    }
    return {experiment_pairs[action], source, stod(reward_text)};
  }

  return {{crossover_index(crossover_type), mutation_index(mutation_type)}, "fixed", NAN};
}

double controller_finish(const SearchState &state){
  if(!uses_agent()){
    return NAN;
  }

  fprintf(agent_input, "%s\n", agent_message("end", state).c_str());
  fflush(agent_input);
  string final_reward = read_agent_line();
  fclose(agent_input);
  agent_input = nullptr;

  int status = 0;
  waitpid(agent_pid, &status, 0);
  close(agent_output);
  if(!WIFEXITED(status) || WEXITSTATUS(status) != 0){
    cerr << "ERROR: Agent controller: the agent process exited with an error" << endl;
    exit(1);
  }
  return stod(final_reward);
}

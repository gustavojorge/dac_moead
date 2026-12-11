#!/bin/bash

instance="${1:-A}"
run="${2:-1}"
configuration="${3:-dual_agent}"
exe="${MOEAD_EXE:-./exe/moead}"
result_dir="${RESULT_DIR:-../dataset/result}"

crossover="onepoint"
mutation="random"

case "$configuration" in
  sem_agente_onepoint_random)  controller="fixed"; warmup="0.3" ;;
  sem_agente_blockswap_worst)  controller="fixed"; warmup="0.3"; crossover="blockswap"; mutation="worst" ;;
  sem_agente_windstrip_worst)  controller="fixed"; warmup="0.3"; crossover="windstrip"; mutation="worst" ;;
  dqn_sem_mitigacao) controller="dqn";   warmup="0" ;;
  aquecimento)       controller="dqn";   warmup="0.05" ;;
  dual_agent)        controller="dual";  warmup="0.3" ;;
  *)
    echo "Error: unknown configuration '$configuration' (use sem_agente_onepoint_random, sem_agente_blockswap_worst, sem_agente_windstrip_worst, dqn_sem_mitigacao, aquecimento or dual_agent)"
    exit 1
    ;;
esac

echo "Executing moead with: Instance=$instance, Run=$run, Configuration=$configuration"

path="$result_dir/$instance/$configuration/$run/"
log_file="${path}log.txt"

scenario=$(awk -v i="$instance" -v r="$run" '$1 == i && $2 == r {print $3, $4}' ./wind_scenarios.txt)

if [ -z "$scenario" ]; then
  echo "Error: No wind scenario for instance $instance, run $run in wind_scenarios.txt"
  exit 1
fi

read -r angle wind <<< "$scenario"

mkdir -p "$path"

export DAC_WARMUP="$warmup"
export DAC_REWARD="${DAC_REWARD:-rank}"
export DAC_FIRST_ORDER="${DAC_FIRST_ORDER:-shuffled}"

start=$(date +%s)
{
    echo "============================== LOG =============================="
    echo "Instance: $instance"
    echo "Run: $run"
    echo "Configuration: $configuration"
    echo "Metaheuristic: MOEA/D"
    echo "Controller: $controller"
    echo "Fixed pair (controller fixed only): $crossover + $mutation"
    echo "Seed: $run"
    echo "Wind: $wind"
    echo "Angle: $angle"
    echo "DAC_WARMUP: $DAC_WARMUP"
    echo "DAC_REWARD: $DAC_REWARD"
    echo "DAC_FIRST_ORDER: $DAC_FIRST_ORDER"
    echo "Execution started at: $(date)"

    { time "$exe" "$instance" "$path" "$angle" "$wind" "$crossover" "$mutation" "$run" "$controller"; } 2>&1
    status=$?

    echo "Exit status: $status"
    echo "Execution ended at: $(date)"
    echo "Duration (s): $(( $(date +%s) - start ))"
    echo "================================================================="
} > "$log_file" 2>&1

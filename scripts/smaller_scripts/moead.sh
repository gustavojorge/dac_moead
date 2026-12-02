#!/bin/bash

instance="${1:-A}" 
run="${2:-1}"
crossover="${3:-onepoint}"
mutation="${4:-random}"
controller="${5:-fixed}"

echo "Executing moead with: Instance=$instance, Run=$run"

log_dir="../dataset/moead/$instance/$run"
log_file="$log_dir/log.txt"

path="../dataset/moead/$instance/$run/"

scenario=$(awk -v i="$instance" -v r="$run" '$1 == i && $2 == r {print $3, $4}' ./wind_scenarios.txt)

if [ -z "$scenario" ]; then
  echo "Error: No wind scenario for instance $instance, run $run in wind_scenarios.txt"
  exit 1
fi

read -r angle wind <<< "$scenario"

mkdir -p "$log_dir"

{
    echo "============================== LOG =============================="
    echo "Instance: $instance"
    echo "Run: $run"
    echo "Metaheuristic: MOEA/D"
    echo "Execution started at: $(date)"

    { time ./exe/moead "$instance" "$path" "$angle" "$wind" "$crossover" "$mutation" "$run" "$controller"; } 2>&1

    echo "Execution ended at: $(date)"
    echo "================================================================="
} > "$log_file" 2>&1

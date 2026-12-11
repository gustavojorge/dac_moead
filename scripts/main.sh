#!/bin/bash

script2="./smaller_scripts/moead.sh"
collect="../src/analysis/collect.py"
igd="../src/analysis/igd.py"
configurations=(sem_agente_onepoint_random sem_agente_blockswap_worst sem_agente_windstrip_worst dqn_sem_mitigacao aquecimento dual_agent)
runs="${RUNS:-20}"
jobs="${JOBS:-1}"
result_dir="${RESULT_DIR:-../dataset/result}"

batch=("$@")

if [ ${#batch[@]} -eq 0 ]; then
  echo "Error: No instances provided. Pass instances as arguments."
  exit 1
fi

echo "Using batch: ${batch[@]} (up to $jobs runs at a time)"

mkdir -p ./logs

run_one() {
  local instance="$1" i="$2" configuration="$3" log_file="$4"
  bash "$script2" "$instance" "$i" "$configuration" > /dev/null 2>&1
  local status=$(grep "^Exit status:" "$result_dir/$instance/$configuration/$i/log.txt" 2>/dev/null | awk '{print $3}')
  echo "Finished instance: $instance, Run: $i, Configuration: $configuration (exit status ${status:-unknown}) at $(date)" >> "$log_file"
}

for instance in "${batch[@]}"; do
  log_file="./logs/${instance}.txt"

  for ((i = 1; i <= runs; i++)); do
    for configuration in "${configurations[@]}"; do
      run_log="$result_dir/$instance/$configuration/$i/log.txt"

      if [ -f "$run_log" ] && grep -q "^Exit status: 0$" "$run_log"; then
        echo "Skipping instance: $instance, Run: $i, Configuration: $configuration (already finished)"
        continue
      fi

      while [ "$(jobs -rp | wc -l)" -ge "$jobs" ]; do
        wait -n
      done

      echo "Running MOEAD with instance $instance, Run: $i, Configuration: $configuration at $(date)" >> "$log_file"
      run_one "$instance" "$i" "$configuration" "$log_file" &
    done
  done
  wait

  python3 "$collect" "$result_dir/$instance" --runs "$runs" >> "$log_file" 2>&1
  python3 "$igd" "$result_dir/$instance" --runs "$runs" --instances-dir ../instances >> "$log_file" 2>&1
  echo "Collected instance: $instance into $result_dir/$instance/hv/ and $result_dir/$instance/igd/"
done

echo "All instances in the batch have been processed."

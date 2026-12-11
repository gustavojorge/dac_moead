#!/bin/bash

script="./main.sh"
step="${STEP:-10}"

mkdir -p ./logs

instances=({B..J})
for i in {0..290}; do
  if [ "$i" -ne 240 ]; then
    instances+=("$i")
  fi
done

for ((k = 0; k < ${#instances[@]}; k += step)); do
  batch=("${instances[@]:k:step}")
  name="${batch[0]}_to_${batch[-1]}"
  nohup "$script" "${batch[@]}" &> "./logs/batch_${name}.txt" &
done

echo "Started $(( (${#instances[@]} + step - 1) / step )) batches for ${#instances[@]} instances."

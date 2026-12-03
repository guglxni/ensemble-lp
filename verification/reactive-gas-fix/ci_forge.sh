#!/bin/bash
cd /Users/aaryanguglani/Projects/ensemble-lp/protocol
forge fmt --check; echo FMT_EXIT=$?
mapfile -t files < <(find test -name '*.t.sol' | sort) 2>/dev/null || { files=(); while IFS= read -r f; do files+=("$f"); done < <(find test -name '*.t.sol' | sort); }
batch=4
echo "files: ${#files[@]}"
for ((i = 0; i < ${#files[@]}; i += batch)); do
  group=("${files[@]:i:batch}")
  glob="{$(IFS=,; echo "${group[*]}")}"
  out=$(forge test --offline --match-path "$glob" 2>&1)
  echo "$out" | grep -E "^\[FAIL"
  echo "batch $((i/batch+1)): $(echo "$out" | grep -E 'tests passed')"
done
echo BATCHES_DONE

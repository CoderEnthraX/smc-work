#!/bin/bash
# conv.sh <repo folder> <SYMBOL> <short> <first> <last>
G=$1;Y=$2;Q=$3
seq $4 $5 | xargs -P 4 -I{} bash -c "git -C $G archive origin/$Y-{} $Y 2>/dev/null | tar -xO 2>/dev/null | ./tick2m1 > ${Q}_{}.bin 2> ${Q}_{}.err; echo {} \$(cat ${Q}_{}.err) \$(stat -c %s ${Q}_{}.bin)"
echo done

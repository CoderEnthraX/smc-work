# go.sh STRAT exe : regenerate + build
python3 eas.py $1 && g++ -std=c++17 -O2 -Wall -Wextra -Wshadow -Wno-unused-parameter -DEAFILE="\"$3\"" easim.cpp -o $2 2>&1 | grep -E "warning|error" | grep -v "easim.cpp\|sim2.h" | head

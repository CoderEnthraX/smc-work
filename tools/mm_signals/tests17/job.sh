case $1 in
c*) python3 c17.py ${1#c} ;; d*) python3 cont17.py ${1#d} ;; o*) python3 own17.py ${1#o} ;; s*) python3 set15.py ${1#s} 4 ;; u) python3 user17.py ;; w) python3 btcw.py ;; z) (cd ../fix17; python3 score.py | tail -2 | head -1; python3 score2.py | head -1) ;;
esac > j_$1.log 2>&1

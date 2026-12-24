# extra shots, then anything the first queue did not finish
run(){ n=$(ls out/$1 2>/dev/null | wc -l); [ "$n" -ge "$(($3-$2))" ] && return; bl/bin/python src/scenes.py $1 $2 $3 1 8 1024 > log_$1.txt 2>&1; echo "$1 $(ls out/$1 | wc -l)/$(($3-$2)) $(date +%T)" >> queue.log; }
bash src/queue.sh; run W2 0 220; run K2 0 200; run F2 130 270; echo DONE2 >> queue.log

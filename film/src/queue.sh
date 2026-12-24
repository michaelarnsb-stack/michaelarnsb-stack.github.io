# resumable: finished frames are skipped, so this can be re-run after any interruption
run(){ n=$(ls out/$1 2>/dev/null | wc -l); [ "$n" -ge "$3" ] && return; bl/bin/python src/$2 $1 0 $3 1 8 1024 > log_$1.txt 2>&1; echo "$1 $(ls out/$1 | wc -l)/$3 $(date +%T)" >> queue.log; }
run T scenes.py 230; run F scenes.py 270; run W scenes.py 300; run K scenes.py 300; run O1 scenes.py 300; run O2 scenes.py 170; run H scenes.py 162; run SP scenes.py 190; run N scenes.py 290; run A shots.py 118
echo DONE >> queue.log

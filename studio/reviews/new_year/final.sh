#!/bin/sh
# The final pictures of the New Year special, 720x1280, 16 samples, two at once, then the film with sound. Run it in the frozen folder (ny_frozen).
# Start, or go on after a stop (finished pictures stay):
#   setsid nohup sh studio/reviews/new_year/final.sh >> $SCRATCH/finalny.log 2>&1 < /dev/null &
# Stop: python3 studio/reviews/new_year/final.py --stop     Pause: touch $SCRATCH/PAUSE_NY (rm it to go on)     State: final.py --dry
# How it works, and when a finished picture is drawn again: final.py. Ends with the line "FINALNY EXIT <code>" (0 = every picture is there and
# joined in bounce/clips/new_year/final/out.mp4; 3 = stopped, disk or a changed file; 5 = no room for the join).
cd "$(dirname "$0")/../../.." || exit 9
python3 studio/reviews/new_year/final.py "$@"
c=$?
echo "FINALNY EXIT $c"
exit $c

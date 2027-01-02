#!/bin/sh
# The final pictures of film 6, 720x1280, 16 samples, two at once. Start, or go on after a stop (finished pictures stay):
#   setsid nohup sh studio/reviews/sparkly/final.sh >> $SCRATCH/final6.log 2>&1 < /dev/null &
# Stop: python3 studio/reviews/sparkly/final.py --stop     Pause: touch $SCRATCH/PAUSE_F6 (rm it to go on)     State: final.py --dry
# How it works, and when a finished picture is drawn again: final.py. Ends with the line "FINAL6 EXIT <code>" (0 = every picture is there).
# Join later: --caption-y 0.77 --music-db 12, SFX_PHONE=1; final.py --list names the file of every film picture.
cd "$(dirname "$0")/../../.." || exit 9
python3 studio/reviews/sparkly/final.py "$@"
c=$?
echo "FINAL6 EXIT $c"
exit $c

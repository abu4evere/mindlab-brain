#!/bin/bash
# The dose rule's repeat (amendment A1): ARM SEED SCALE -> run_main.sh with V29_SCALE set (1.0 for the re-yoked shams).
cd "$(dirname "$0")"; export V29_SCALE=$3; ./run_main.sh $1 $2

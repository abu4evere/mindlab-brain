#!/bin/bash
# V2-24b: pull the Uzbekistan PC's output here once its watcher has stopped all six seeds (the creator, 19 Dec 2026:
# "after uzbekistan seeds reach 10M cap stop it from that pc and download and transfer all of our data to this computer").
# Run hourly by the Windows task "MindLab V224b pull"; does nothing until E:\...\output\ALL_STOPPED.txt exists.
# The originals stay on the Uzbekistan PC. Result: output_uz/ and pull_uz.log (with a file-count and byte check).
CONF=/d/acl/research/local/ssh_jump.conf
HERE=/d/mindlab/brain_v2/V224b
LOG=$HERE/pull_uz.log
[ -f "$HERE/output_uz/PULLED.txt" ] && exit 0
ssh -F $CONF -o ConnectTimeout=30 -o BatchMode=yes uz 'if exist E:\mindlab\brain_v2\V224b\output\ALL_STOPPED.txt echo READY' 2>/dev/null | grep -q READY || { echo "$(date '+%F %T') not ready" >> $LOG; exit 0; }
echo "$(date '+%F %T') ready: pulling" >> $LOG
mkdir -p "$HERE/output_uz"
cd "$HERE/output_uz" || exit 1
ssh -F $CONF -o BatchMode=yes uz 'tar -cf - -C E:/mindlab/brain_v2/V224b output' 2>/dev/null | tar -xf - || { echo "$(date '+%F %T') pull FAILED" >> $LOG; exit 1; }
# check: count and bytes on both sides
R=$(ssh -F $CONF -o BatchMode=yes uz 'powershell -NoProfile -ExecutionPolicy Bypass -File E:\mindlab\brain_v2\V224b\count_out.ps1' 2>/dev/null | tr -d '\r')
L="$(find output -type f | wc -l) $(find output -type f -printf '%s\n' | awk '{s+=$1} END {print s}')"
echo "$(date '+%F %T') remote files/bytes: $R ; here: $L" >> $LOG
if [ "$R" = "$L" ]; then date '+%F %T' > PULLED.txt; echo "$(date '+%F %T') PULLED, sizes match" >> $LOG; else echo "$(date '+%F %T') MISMATCH, will retry next hour" >> $LOG; fi

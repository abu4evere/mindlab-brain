#!/bin/bash
# Runs pull_uz.sh every hour until output_uz/PULLED.txt exists (started hidden on the creator's PC, 19 Dec 2026).
while [ ! -f /d/mindlab/brain_v2/V224b/output_uz/PULLED.txt ]; do
  bash /d/mindlab/brain_v2/V224b/pull_uz.sh
  [ -f /d/mindlab/brain_v2/V224b/output_uz/PULLED.txt ] && break
  sleep 3600
done

#!/bin/bash
# p.sh module func lod views tint
cd /home/user/baku/ejderha/blender/neq; timeout 170 ../venv/bin/python one.py "$@" 2>&1 | grep -v "^Fra\|Saved\|^$\|Time:\|^[0-9:. ]*| "|tail -20

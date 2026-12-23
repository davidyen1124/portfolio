#!/bin/zsh
# build, bake, export, check and preview objects in one Blender run, only the lines that matter: blender/objects/run.sh boba jar
cd "$(dirname "$0")/.."; s=$(date +%s); for n in "$@"; do [ -f objects/${n}_art.py ] && uv run -q --no-project --with pillow --with numpy python -I objects/${n}_art.py; done
./blender.sh -P objects/several.py -- names=${(j:,:)@} 2>&1 | grep -E '^\[ *[0-9.]+s\]|^  [a-z_0-9]+[ /].*@|Error|rror:|  File|^    |line [0-9]' | grep -vE 'INFO|baked|packed|preview$'; echo "$* $(( $(date +%s) - s )) s with waiting"

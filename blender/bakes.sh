#!/bin/zsh
# every room: bake, denoise, light files.  blender/bakes.sh [room…]
cd "$(dirname "$0")"; R=("$@"); (( $#R )) || R=(now zoom typeface houzz yahoo choco dcard sparks after1 after2 after3 end)
for r in $R; do
  ./blender.sh -P sets.py -- room=$r stage=bake n=1024 spp=${SPP:-192} 2>&1 | grep -E "BAKED|Error|line " ; ./blender.sh -P denoise.py -- in=build/sets/${r}_fill.exr,build/sets/${r}_key.exr 2>&1 | grep -E "denoised|Error|line "
  (cd .. && uv run -q --with openexr --with numpy --with pillow python Tools/light.py $r)
done

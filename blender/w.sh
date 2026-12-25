#!/bin/zsh
# One world, one step at a time:  blender/w.sh <id> tex|build|shot|kit|plates|lm|bake|sky|mid|pack|view|all [key=value …]     (see docs/3D-notes.md)
R=${0:A:h:h}; cd $R; W=$1; S=$2; shift 2; export WORLD=$W; mkdir -p blender/build/$W/{tex,out,shot,bake}
PY=(uv run -q --with pillow --with numpy --with scipy --with openexr --with opencv-python-headless python)
B() { blender/blender.sh -P lib/$1.py -- "${@:2}" 2>&1 | grep --line-buffered -vE 'read blend|Read blend|render  +\| Saved|^(Fra:|Blender 5|Read blend|Info: |Saved|$)|glTF|WARN|INFO: |Color management|Time: |Device|Sample |Denoising|  +(warn|return)' ; return ${pipestatus[1]} }
case $S in
  tex) $PY blender/worlds/${W}_tex.py "$@" ;;
  build) B build "$@" ;;
  shot) B shot "$@" ;;
  kit) B shot what=kit "$@" && $PY blender/lib/sheet.py blender/build/$W/shot/kit.jpg 400 blender/build/$W/shot/kit_*.jpg ;;
  plates) B plates "$@" && $PY blender/lib/atlas.py $W ;;
  lm) B uv "$@" ;;
  bake) B bake "$@" && $PY blender/lib/post.py $W fill && f=(blender/build/$W/bake/*_f.exr(N:A)) && blender/blender.sh -P denoise.py -- in=${(j:,:)f} 2>&1 | grep denoised; $PY blender/lib/post.py $W lm ;;
  sky) B sky "$@" ;;
  mid) B mid "$@" ;;
  pack) B export && node Tools/packworld.mjs $W ;;
  repack) node Tools/packworld.mjs $W "$@" ;;
  view) node blender/lib/view.mjs $W "$@" ;;
  all) for s in tex build plates build lm bake sky mid pack view; do $0 $W $s || exit 1; done ;;
esac

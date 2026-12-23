#!/bin/zsh
# Several Blender runs under ONE turn of the shared lock (blender.sh queues for every single run): blender/hold.sh ./bakes.sh now zoom
cd "$(dirname "$0")"; mkdir -p "$HOME/Library/Caches/momo-threads"
exec lockf -k "$HOME/Library/Caches/momo-threads/blender.lock" zsh -c '
  until mkdir /tmp/blender.lock 2>/dev/null; do
    if [ -f /tmp/blender.lock/pid ] && ! kill -0 "$(cat /tmp/blender.lock/pid)" 2>/dev/null; then rm -rf /tmp/blender.lock; continue; fi
    sleep 2
  done
  echo $$ > /tmp/blender.lock/pid; echo "Portfolio sets $$" > /tmp/blender.lock/owner
  trap "rm -rf /tmp/blender.lock" EXIT INT TERM
  export BLENDER_HELD=1; "$@"
' hold "$@"

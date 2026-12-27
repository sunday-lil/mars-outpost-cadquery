set -eu
export OUTPOST_RENDER_DIR=exports/v5
B='/c/Program Files/Blender Foundation/Blender 5.3/blender.exe'
"$B" -b --python-exit-code 1 -P blender/director.py -- orbit,ring --force > exports/v5/renderA.log 2>&1 & pid=$!
"$B" -b --python-exit-code 1 -P blender/director.py -- support,hoops,braces,site,plain --force > exports/v5/renderB.log 2>&1
wait "$pid"

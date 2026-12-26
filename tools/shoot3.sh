set -eu
B='/c/Program Files/Blender Foundation/Blender 5.3/blender.exe'
shoot(){ "$B" -b --python-exit-code 1 -P blender/director.py -- "$2" --force >"exports/v3/$1.log" 2>&1 || { tail -20 "exports/v3/$1.log"; return 1; }; grep -E 'READY|BOUNDS' "exports/v3/$1.log"; }
shoot primary rocket,launch,dish,rover,plant,pipes,solar,weather,ring,support,braces,hoops & pid=$!
shoot landscape orbit,site,dome,racks,leaves,plain
wait $pid

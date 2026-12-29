#!/bin/bash
# Compile Core, Game and Editor in a few seconds without opening Unity. Use this after every edit.   tools/check.sh [core|game|all]
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/tools/env.sh"; CSC=$(ls "$ED"/DotNetSdk/sdk/*/Roslyn/bincore/csc.dll | head -1)
W="${1:-all}"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; SA="${SA:-$R/unity/Library/ScriptAssemblies}"; [ -d "$SA" ] || SA="$WORK/u1/Library/ScriptAssemblies"; REF=$(ls -d "$ED"/DotNetSdk/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1)
base=(-nologo -target:library -langversion:latest -nowarn:CS1718,CS0618,CS0436,CS0649,CS0169,CS0414,CS0067,CS1701,CS1702 -deterministic); for d in "$REF"/*.dll; do base+=("-r:$d"); done
E=(); for d in "$ED"/Managed/UnityEngine/*.dll; do case "$d" in *UnityEditor*) ;; *) E+=("-r:$d");; esac; done
P=(); for d in "$SA"/*.dll; do case "$(basename "$d")" in Starlings.*|Kit.*|*Editor*|*Examples*) ;; *) P+=("-r:$d");; esac; done
src(){ find "$R/unity/Assets/$1" -name '*.cs' -not -path '*/Editor/*' ; }
"$DN" exec "$CSC" "${base[@]}" -out:"$T/Starlings.Core.dll" $(src Core) | sed "s#$R/##" || exit 1; [ -f "$T/Starlings.Core.dll" ] || exit 1; echo "core ok"; [ "$W" = core ] && exit 0
"$DN" exec "$CSC" "${base[@]}" "${E[@]}" "${P[@]}" -r:"$T/Starlings.Core.dll" -define:UNITY_7000_0_OR_NEWER,UNITY_2022_1_OR_NEWER,UNITY_6000_0_OR_NEWER,ENABLE_INPUT_SYSTEM${DEFS:+,$DEFS} -out:"$T/Starlings.Game.dll" $(src Game) $(find "$R/unity/Assets/Kit" -name '*.cs' -not -path '*/Editor/*' 2>/dev/null) | sed "s#$R/##"; [ -f "$T/Starlings.Game.dll" ] || exit 1; echo "game ok"

ED2=(); for d in "$ED"/Managed/UnityEngine/*.dll; do ED2+=("-r:$d"); done; PE=(); for d in "$SA"/*.dll; do case "$(basename "$d")" in Starlings.*|Kit.*) ;; *) PE+=("-r:$d");; esac; done
"$DN" exec "$CSC" "${base[@]}" "${ED2[@]}" "${PE[@]}" -r:"$T/Starlings.Core.dll" -r:"$T/Starlings.Game.dll" -define:UNITY_EDITOR,UNITY_7000_0_OR_NEWER,UNITY_2022_1_OR_NEWER,UNITY_6000_0_OR_NEWER,ENABLE_INPUT_SYSTEM -out:"$T/Starlings.Editor.dll" $(find "$R/unity/Assets/Editor" "$R/unity/Assets/Kit/Editor" -name '*.cs') | sed "s#$R/##"; [ -f "$T/Starlings.Editor.dll" ] && echo "editor ok"

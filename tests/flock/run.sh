#!/bin/bash
# The flock on its own, without Unity.   tests/flock/run.sh test | time | sheets <dir> [name or size ...]   Names: still drift fast flick circle sweep gather wave land draw; sizes 1 10 200 2000 10000
R="$(cd "$(dirname "$0")/../.." && pwd)"; ED="$HOME/Unity/Hub/Editor/7000.0.0b2/Editor/Data"; DN="$ED/DotNetSdk/dotnet"; CSC=$(ls "$ED"/DotNetSdk/sdk/*/Roslyn/bincore/csc.dll | head -1)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; REF=$(ls -d "$ED"/DotNetSdk/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1); VER=$(ls "$ED/DotNetSdk/shared/Microsoft.NETCore.App" | tail -1)
r=(); for d in "$REF"/*.dll; do r+=("-r:$d"); done
"$DN" exec "$CSC" -nologo -target:exe -optimize+ -langversion:latest -nowarn:CS1718,CS0649,CS0169,CS0414 "${r[@]}" -out:"$T/flock.dll" "$R"/unity/Assets/Core/FlockSim*.cs "$R/unity/Assets/Core/Types.cs" "$R/tests/flock/Harness.cs" || exit 1
echo "{\"runtimeOptions\":{\"tfm\":\"net${VER%%.*}.0\",\"framework\":{\"name\":\"Microsoft.NETCore.App\",\"version\":\"$VER\"},\"configProperties\":{\"System.Globalization.Invariant\":true}}}" > "$T/flock.runtimeconfig.json"
"$DN" exec "$T/flock.dll" "$@"; E=$?
[ "$1" = sheets ] && { "${PY:-python3}" "$R/tests/flock/sheet.py" "$2" "${COLS_:-3}"; }
exit $E

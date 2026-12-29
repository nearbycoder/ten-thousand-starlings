#!/bin/bash
# The balance bot: a careful, a sloppy and an idle player go through the whole game with the real rules, and the saves are attacked.
# tests/bot/run.sh [seed] [-v] [many]     -v prints every evening, many adds six more players
R="$(cd "$(dirname "$0")/../.." && pwd)"; ED="$HOME/Unity/Hub/Editor/7000.0.0b2/Editor/Data"; DN="$ED/DotNetSdk/dotnet"; CSC=$(ls "$ED"/DotNetSdk/sdk/*/Roslyn/bincore/csc.dll | head -1); REF=$(ls -d "$ED"/DotNetSdk/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1)
T="$R/build/bot-$$"; mkdir -p "$T"; trap 'rm -rf "$T"' EXIT; a=(-nologo -target:exe -langversion:latest -optimize+ -nowarn:CS0649,CS0169,CS0414,CS0067,CS1718,CS0219); for d in "$REF"/*.dll; do a+=("-r:$d"); done
"$DN" exec "$CSC" "${a[@]}" -out:"$T/bot.dll" "$R"/unity/Assets/Core/*.cs "$R"/tests/bot/Bot.cs | sed "s#$R/##"; echo "compiled $(date +%T)"; [ -f "$T/bot.dll" ] || exit 1
V=$(ls "$ED"/DotNetSdk/shared/Microsoft.NETCore.App | tail -1); echo "{\"runtimeOptions\":{\"framework\":{\"name\":\"Microsoft.NETCore.App\",\"version\":\"$V\"},\"configProperties\":{\"System.GC.Server\":false,\"System.Runtime.TieredCompilation.QuickJitForLoops\":false,\"System.Runtime.TieredPGO\":false}}}" > "$T/bot.runtimeconfig.json"
"$DN" exec "$T/bot.dll" "$@"; exit $?

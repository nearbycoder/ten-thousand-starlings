# Where things are on this machine. Source it: . tools/env.sh   Overridable: UNITY_VERSION, WORK, PY, BS
UNITY_VERSION="${UNITY_VERSION:-7000.0.0b2}"
if [ "$(uname)" = Darwin ]; then
  UNITY="${UNITY:-/Applications/Unity/Hub/Editor/$UNITY_VERSION/Unity.app/Contents/MacOS/Unity}"; ED="/Applications/Unity/Hub/Editor/$UNITY_VERSION/Unity.app/Contents/Resources/Scripting"; CPR="cp -Rc"
else UNITY="${UNITY:-$HOME/Unity/Hub/Editor/$UNITY_VERSION/Editor/Unity}"; ED="$HOME/Unity/Hub/Editor/$UNITY_VERSION/Editor/Data"; CPR="cp -a --reflink=auto"; fi
WORK="${WORK:-$HOME/idle8/tts}"; PY="${PY:-$WORK/py/bin/python}"; DN="$ED/DotNetSdk/dotnet"; export UNITY WORK PY

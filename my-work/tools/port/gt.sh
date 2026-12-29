# Usage: tools/gt.sh PART...  - parts of the real-game test: pad pad2 pad3 pad4 pad5 pad6 pad7 pad8 training planet3 planet2 fly build gods old craters places kai kaio look respawn2 masters masters2 attacks skills races forms forms2 items gear rides dragon wild fusion groups more super1 super2 super3 zero1 zero2 zero3 zero4 planet movies gt daima missing moro granolah friends clash clash2 clash3 clash4
# Each part is a game of its own with its own folder (build/run/gt-PART) and log (build/gt-PART.log).
# Up to three run at the same time while at least 4.5 GB of memory is free before each start.
# The user plays with a controller: no test window may open meanwhile
playing() { tasklist.exe 2>/dev/null | grep -qi "Minecraft.Windows.exe\|javaw.exe"; }
playing && { echo "Minecraft is open: the user is playing, no test games now"; exit 3; }
# Test windows take the focus: they only open when the caller says the user is not at the PC or agreed (WINDOWS=yes)
[ "$WINDOWS" = yes ] || { echo "Set WINDOWS=yes only when the user is not playing"; exit 3; }
export JAVA_HOME="C:/Program Files/Eclipse Adoptium/jdk-25.0.4.101-hotspot"
./gradlew compileGametestJava processGametestResources processResources --console=plain > build/gt-compile.log 2>&1 || { grep -A3 'error:' build/gt-compile.log | head -30; exit 1; }
free_mb() { powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'; }
# PART:scene,scene films only those scenes, in a folder named after the first one. LIMIT is the longest a game may take, in seconds
one() { local p=${1%%:*} f=${FILM:-} n=$1; case $1 in *:*) f=${1#*:}; n=$p-${f%%,*};; esac
	DBC_RUN=gt-$n DBC_PART=$p FILM=$f timeout ${LIMIT:-230} ./gradlew runClientGameTest --console=plain > build/gt-$n.log 2>&1
	echo "== $1: $(grep -c 'ok:' build/gt-$n.log) checks ok, $(grep -E 'NEW PART PASSED|ALL PASSED|^BUILD' build/gt-$n.log | sed 's/.*TEST. //' | sort -u | tr '\n' ' ')"; grep -E 'AssertionError|error:|What went wrong' build/gt-$n.log | sort -u | cut -c1-420 | head -4; }
# As soon as Minecraft is opened, the test games of this folder close (only those: java.exe with this folder and the game test in its command line)
stop_tests() { powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='java.exe'\" | Where-Object { \$_.CommandLine -match 'dbc-port' -and \$_.CommandLine -match 'client.gametest' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force; 'closed test game ' + \$_.ProcessId }"; }
( while sleep 3; do playing && { echo "Minecraft was opened: closing the test games"; stop_tests; }; done ) & guard=$!; trap 'kill $guard 2>/dev/null' EXIT
# A pool: a new game starts when fewer than three run and enough memory is free. One always runs.
while [ $# -gt 0 ]; do
	playing && { echo "Minecraft was opened: the rest is not run: $*"; break; }
	one $1 & shift; sleep 16
	while [ $# -gt 0 ]; do n=$(jobs -rp | grep -vc "^$guard$"); [ $n -eq 0 ] && break; [ $n -lt 3 ] && [ "$(free_mb)" -gt 4500 ] && break; sleep 3; done
done; for j in $(jobs -rp); do [ $j = $guard ] || wait $j; done

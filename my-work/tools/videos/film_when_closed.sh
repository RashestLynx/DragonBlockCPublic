# Films scenes on the hidden desktop, but only while no Minecraft is open. Each line on the input: NAME PART SCENES.  A film that was stopped because Minecraft opened is made again later.
export BASH_EXE="$(cygpath -w "$(command -v bash)")"; cd "$(dirname "$0")"
# Another chat of the user tests its own mod in the world StoneTest...: that is not the user playing
playing() { [ "$(powershell -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='Minecraft.Windows.exe' or Name='javaw.exe'\" | Where-Object { \$_.CommandLine -notmatch 'localLevelId=StoneTest' }).Count" </dev/null | tr -d '\r')" != 0 ]; }
stop_films() { powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='java.exe'\" | Where-Object { \$_.CommandLine -match 'dbc-port' -and \$_.CommandLine -match 'client.gametest' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }" </dev/null; }
quiet() { local n=0; while [ $n -lt 3 ]; do if playing; then n=0; else n=$((n+1)); fi; sleep 10; done; }   # half a minute without Minecraft
while read -r n p s; do [ -z "$n" ] && continue
	while :; do echo "$(date +%T) $n waits until Minecraft is closed"; quiet; echo "$(date +%T) $n films"; rm -f STOPPED-$n
		(python hidden.py "bash filmhidden.sh $n $p $s 1500" </dev/null | tail -20) & w=$!
		while kill -0 $w 2>/dev/null; do playing && { echo "$(date +%T) Minecraft was opened: film stopped"; touch STOPPED-$n; stop_films; }; sleep 3; done
		[ -e STOPPED-$n ] || break; rm -f STOPPED-$n; done; echo "$(date +%T) $n done"
done

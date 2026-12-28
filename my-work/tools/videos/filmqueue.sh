# Films several sets on the hidden desktop, at most two games at once and only with memory to spare. Each line: NAME PART SCENES
export BASH_EXE="$(cygpath -w "$(command -v bash)")"; cd "$(dirname "$0")"
free_mb() { powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'; }
games() { powershell -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='java.exe'\" | ? { \$_.WorkingSetSize -gt 1200MB }).Count" | tr -d '\r'; }
while read -r n p s; do [ -z "$n" ] && continue
	while :; do g=$(games); [ "$g" -eq 0 ] && break; [ "$g" -lt 2 ] && [ "$(free_mb)" -gt 5000 ] && break; sleep 5; done
	echo "start $n $(date +%H:%M:%S)"; (python hidden.py "bash filmhidden.sh $n $p $s 1500" </dev/null | tail -20; echo "end $n $(date +%H:%M:%S)") & sleep 75
done; wait

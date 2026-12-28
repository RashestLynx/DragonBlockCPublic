# On the hidden desktop only (python hidden.py "bash parthidden.sh PART"): one part of the real-game test
cd "$(dirname "$0")/../dbc-port"; export JAVA_HOME="C:/Program Files/Eclipse Adoptium/jdk-25.0.4.101-hotspot"
DBC_RUN=gt-t$1 DBC_PART=$1 timeout ${2:-1200} ./gradlew --no-daemon runClientGameTest --console=plain > build/gt-t$1.log 2>&1
grep -E 'NEW PART PASSED|^BUILD|AssertionError|Exception:|error:' build/gt-t$1.log | sort | uniq -c | cut -c1-300 | head -30

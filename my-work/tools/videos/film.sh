# Films scenes: film.sh NAME PART SCENES   (in any folder; frames land in dbc-port/build/run/gt-filmNAME/film)
while [ -e "$(dirname "$0")/HOLD" ]; do sleep 3; done # another chat needs the screen
cd "$(dirname "$0")/../dbc-port"; export JAVA_HOME="C:/Program Files/Eclipse Adoptium/jdk-25.0.4.101-hotspot"
DBC_RUN=gt-film$1 DBC_PART=$2 FILM=$3 timeout ${4:-900} ./gradlew runClientGameTest --console=plain > build/gt-film$1.log 2>&1
grep -E 'NEW PART PASSED|^BUILD|AssertionError|Exception:|error:|ok: film' build/gt-film$1.log | sort -u | cut -c1-250 | head -40; for d in build/run/gt-film$1/film/*/; do echo "$(basename $d) $(ls $d | wc -l)"; done

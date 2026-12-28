# Copies the project to ../dbc-test, so a long test run is not disturbed by edits here. Then: (cd ../dbc-test && sh tools/gt.sh PART...)
T=../dbc-test; mkdir -p $T/build
for d in src tools gradle; do rm -rf "$T/$d"; cp -r $d $T/$d; done
cp gradlew* *.gradle* gradle.properties $T/ 2>/dev/null; [ -d $T/.gradle ] || cp -r .gradle $T/ 2>/dev/null; true

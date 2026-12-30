# Connected Field regression

Use only on an authorized physical device running a debug Field build signed
by your own local debug key. Instrumentation stops the foreground app.
Finish any pending work first. This test does not need a server or USB reverse.
It exercises the installed Java/Kotlin engine and PDF renderer. It does not
automate the Flutter picker. It uses cache/qa7/isolated for disposable history.
Do not reuse an existing cache directory or replace another test package.

From the project root on the prepared Mac, select the intended device with
ANDROID_SERIAL. The following commands expect the approved exports and the
credited Demo.7 sample pack. Use a new local fixtures directory on each run
by archiving any previous artifacts/hardware directory. Keep all outputs private.

```bash
source mac_env.sh
export PATH="$ANDROID_HOME/build-tools/36.0.0:$PATH"
D=artifacts/hardware
F=in.krishi.krishi_ai.field
adb devices
adb shell pm path --user 0 org.krishiai.checks
adb shell run-as "$F" ls cache/qa7
# Stop if either the test package or the cache directory exists.
.venv/bin/python -m qa.android.panel
mkdir -p "$D/probe/out"
cp qa/android/{Probe.java,AndroidManifest.xml} "$D/probe"
(
  set -e
  cd "$D/probe"
  jar="$ANDROID_HOME/platforms/android-36/android.jar"
  javac -source 8 -target 8 -classpath "$jar" -d out Probe.java
  d8 --min-api 24 --lib "$jar" --output out out/org/krishiai/checks/*.class
  aapt package -f -M AndroidManifest.xml -I "$jar" -F temp.apk
  (cd out && zip -q ../temp.apk classes.dex)
  zipalign -f 4 temp.apk aligned.apk
  apksigner sign --ks "$HOME/.android/debug.keystore" --ks-key-alias androiddebugkey --out probe.apk aligned.apk
  adb install --user 0 -t probe.apk
)
adb shell run-as "$F" mkdir -p cache/qa7/fixtures
COPYFILE_DISABLE=1 tar -C "$D/fixtures" -cf "$D/cases.tar" .
remote=$(adb shell mktemp /data/local/tmp/krishi.XXXXXXXX)
adb push "$D/cases.tar" "$remote"
adb shell "run-as $F tar -C cache/qa7/fixtures -xf - < $remote"
adb shell rm "$remote"
adb shell am instrument --user 0 -w org.krishiai.checks/.Probe
adb exec-out run-as "$F" cat cache/qa7/rows.jsonl > "$D/rows.jsonl"
.venv/bin/python -m qa.android.compare
```

Require instrumentation code -1 and 242 cases. Check the traffic counters,
page counts and decision differences. Inspect the first page per script with
`adb exec-out run-as "$F" cat cache/qa7/kn0.png > "$D/kn0.png"` and similarly
for en, hi, ml, ta and te. Only after confirming that this run created both,
remove its own scratch data and helper. Never uninstall either Krishi AI app.

```bash
adb shell run-as "$F" rm -r cache/qa7
adb uninstall org.krishiai.checks
```

PSS is sampled after each scan. First times include loading the graph. Gallery
cases overlap the frozen panel. Blank gallery cases expect abstention and count
as correct when rejected. Do not pool these results as independent evidence.

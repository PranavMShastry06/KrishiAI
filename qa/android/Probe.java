package org.krishiai.checks;

import android.app.Instrumentation;
import android.content.Context;
import android.content.ContextWrapper;
import android.graphics.BitmapFactory;
import android.net.TrafficStats;
import android.os.Bundle;
import android.os.Debug;
import android.os.SystemClock;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import org.json.JSONObject;

/** Execute installed Field code with an isolated store. No access to the user's scan history. */
public class Probe extends Instrumentation {
    public void onCreate(Bundle args) {
        super.onCreate(args);
        start();
    }

    public void onStart() {
        Bundle result = new Bundle();
        try {
            runChecks(result);
            finish(-1, result);
        } catch (Throwable error) {
            result.putString("failure", android.util.Log.getStackTraceString(error));
            finish(0, result);
        }
    }

    private static void check(boolean condition, String description) {
        if (!condition) throw new AssertionError(description);
    }

    private static void save(File file, byte[] data) throws IOException {
        try (FileOutputStream stream = new FileOutputStream(file)) {
            stream.write(data);
        }
    }

    private void runChecks(Bundle result) throws Exception {
        Context app = getTargetContext();
        File root = new File(app.getCacheDir(), "qa7");
        File inputs = new File(root, "fixtures");
        File store = new File(root, "isolated");
        check(store.mkdir(), "Need a new isolated directory");
        Context wrapper = new ContextWrapper(app) {
            public File getNoBackupFilesDir() { return store; }
        };
        ClassLoader loader = app.getClassLoader();
        Class<?> field = loader.loadClass("in.krishi.krishi_ai.FieldEngine");
        Object engine = field.getConstructor(Context.class).newInstance(wrapper);
        Method scan = field.getMethod("scan", String.class, String.class, String.class);
        Method history = field.getMethod("history");
        Method delete = field.getMethod("delete", String.class);
        String time = "2000-01-01T00:00:00Z";
        int uid = android.os.Process.myUid();
        long rx = TrafficStats.getUidRxBytes(uid), tx = TrafficStats.getUidTxBytes(uid);
        try (BufferedReader cases = new BufferedReader(new FileReader(new File(inputs, "crops.txt")));
             PrintWriter rows = new PrintWriter(new File(root, "rows.jsonl"))) {
            try {
                scan.invoke(engine, "tea", new File(inputs,"bad.jpg").getPath(), time);
                throw new AssertionError("Invalid image accepted");
            } catch (InvocationTargetException expected) {
                check(expected.getCause() instanceof IllegalArgumentException, "Unexpected failure");
            }
            check(((List<?>) history.invoke(engine)).isEmpty(), "Orphaned scan");
            for (String name : new String[]{"blank.jpg","rotate.jpg"}) {
                String path = new File(inputs, name).getPath();
                JSONObject item = new JSONObject((String) scan.invoke(engine, "tea", path, time));
                check("uncertain".equals(item.getString("status")), name);
                if (name.equals("rotate.jpg")) {
                    BitmapFactory.Options bounds = new BitmapFactory.Options();
                    bounds.inJustDecodeBounds = true;
                    BitmapFactory.decodeFile(item.getString("photo"), bounds);
                    check(bounds.outWidth == 500 && bounds.outHeight == 1500, "EXIF or sampling");
                }
                check(((List<?>) history.invoke(engine)).size() == 1, "History insert");
                check((Boolean) delete.invoke(engine, item.getString("id")), "Delete");
                check(((List<?>) history.invoke(engine)).isEmpty(), "History delete");
            }
            String crop;
            boolean checkedReplay = false;
            int count = 0;
            while ((crop = cases.readLine()) != null) {
                String path = new File(inputs, count + ".jpg").getPath();
                long begin = SystemClock.elapsedRealtime();
                JSONObject row = new JSONObject((String) scan.invoke(engine, crop, path, time));
                row.put("ms", SystemClock.elapsedRealtime() - begin);
                row.put("pss_kib", Debug.getPss());
                boolean rejected = row.getString("status").equals("uncertain");
                check(rejected == row.has("rejection"), "Missing or unexpected reason");
                if (rejected) check(!row.has("pest") && !row.has("damage_type"), "Rejected diagnosis");
                if (row.has("diagnostics")) {
                    JSONObject d = row.getJSONObject("diagnostics");
                    JSONObject values = d.getJSONObject("scores");
                    double top = 0, sum = 0;
                    for (Iterator<String> it = values.keys(); it.hasNext();) {
                        double v = values.getDouble(it.next());
                        top = Math.max(top, v);
                        sum += v;
                    }
                    check(Math.abs(sum - 1) < 1e-5, "Invalid probability sum");
                    String expected = d.getDouble("similarity") < d.getDouble("min_similarity")
                            ? "similarity" : top < d.getDouble("threshold") ? "score" : "";
                    check(expected.equals(row.optString("rejection")), "Gate order");
                    if (!checkedReplay && rejected) {
                        // Simulate an older scan only in this disposable instrumentation store.
                        File record = new File(new File(row.getString("photo")).getParentFile(), "record.json");
                        JSONObject legacy = new JSONObject(row.toString());
                        legacy.remove("diagnostics");
                        legacy.remove("rejection");
                        byte[] bytes = legacy.toString().getBytes("UTF-8");
                        save(record, bytes);
                        String replay = (String) field.getMethod("recheck", String.class)
                                .invoke(engine, row.getString("id"));
                        if (replay != null) {
                            JSONObject checkup = new JSONObject(replay);
                            check(checkup.getBoolean("replay") && checkup.has("rejection"), "Recheck");
                            checkedReplay = true;
                        }
                        try (DataInputStream in = new DataInputStream(new FileInputStream(record))) {
                            byte[] after = new byte[bytes.length];
                            in.readFully(after);
                            check(in.read() == -1 && Arrays.equals(bytes, after), "History mutated");
                        }
                    }
                } else {
                    check(Arrays.asList("size","contrast","backing").contains(row.getString("rejection")),
                            "No scores after inference");
                }
                row.remove("id");
                row.remove("photo");
                rows.println(row);
                rows.flush();
                count++;
            }
            check(!rows.checkError() && ((List<?>) history.invoke(engine)).size() == count, "History");
            check(checkedReplay, "No legacy recheck covered");
            result.putInt("cases", count);
            check(rx >= 0 && tx >= 0, "Traffic counters unavailable");
            result.putLong("rx", TrafficStats.getUidRxBytes(uid) - rx);
            result.putLong("tx", TrafficStats.getUidTxBytes(uid) - tx);
        } finally {
            field.getMethod("close").invoke(engine);
        }
        Class<?> pdf = loader.loadClass("in.krishi.krishi_ai.ReportPdf");
        Object reports = pdf.getField("INSTANCE").get(null);
        for (String locale : new String[]{"en","hi","kn","ml","ta","te"}) {
            StringBuilder text = new StringBuilder();
            try (BufferedReader lines = new BufferedReader(new FileReader(new File(inputs, locale + ".txt")))) {
                String line;
                while ((line = lines.readLine()) != null) text.append(line).append('\n');
            }
            byte[] bytes = (byte[]) pdf.getMethod("render", String.class, String.class, byte[].class)
                .invoke(reports, text.toString(), new File(inputs, "0.jpg").getPath(), null);
            save(new File(root, locale + ".pdf"), bytes);
            List<?> pages = (List<?>) pdf.getMethod("preview", File.class, byte[].class)
                .invoke(reports, root, bytes);
            check(pages.size() > 1, "Pagination");
            result.putInt(locale, pages.size());
            for (int i = 0; i < pages.size(); i++)
                save(new File(root, locale + i + ".png"), (byte[]) pages.get(i));
        }
    }
}

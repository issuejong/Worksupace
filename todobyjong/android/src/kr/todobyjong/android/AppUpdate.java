package kr.todobyjong.android;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.os.Build;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.Locale;
import javax.net.ssl.HttpsURLConnection;

final class AppUpdate {
    static final String APK_TYPE = "application/vnd.android.package-archive";
    private static final String REPO = "issuejong/Worksupace";
    private static final String TAG_PREFIX = "todobyjong-android-v";
    private static final int APK_LIMIT = 32 * 1024 * 1024;

    final String version;
    private final int code;
    private final String url;
    private final String digest;
    private final long size;

    private AppUpdate(String version, int code, String url, String digest, long size) {
        this.version = version;
        this.code = code;
        this.url = url;
        this.digest = digest;
        this.size = size;
    }

    static AppUpdate latest(Context context) throws Exception {
        long installed = versionCode(context.getPackageManager().getPackageInfo(context.getPackageName(), 0));
        ByteArrayOutputStream json = new ByteArrayOutputStream();
        try (InputStream stream = open("https://api.github.com/repos/" + REPO + "/releases?per_page=20")) {
            byte[] buffer = new byte[8192];
            int count;
            while ((count = stream.read(buffer)) != -1) {
                if (json.size() + count > 1024 * 1024) throw new IOException("Release response too large");
                json.write(buffer, 0, count);
            }
        }
        JSONArray releases = new JSONArray(new String(json.toByteArray(), StandardCharsets.UTF_8));
        AppUpdate best = null;
        for (int i = 0; i < releases.length(); i++) {
            JSONObject release = releases.getJSONObject(i);
            String tag = release.getString("tag_name");
            if (release.optBoolean("draft") || release.optBoolean("prerelease")
                    || !tag.matches(TAG_PREFIX + "[0-9]+\\.[0-9]+\\.[0-9]+")) continue;
            JSONArray assets = release.getJSONArray("assets");
            for (int j = 0; j < assets.length(); j++) {
                JSONObject asset = assets.getJSONObject(j);
                String file = asset.getString("name");
                if (!file.matches("todobyjong-android-[1-9][0-9]{0,8}\\.apk")) continue;
                int code = Integer.parseInt(file.substring("todobyjong-android-".length(), file.length() - 4));
                if (code <= installed || (best != null && code <= best.code)) continue;
                String digest = asset.optString("digest");
                long size = asset.optLong("size");
                if (!digest.matches("sha256:[0-9a-f]{64}") || size <= 0 || size > APK_LIMIT
                        || !"uploaded".equals(asset.optString("state"))) continue;
                best = new AppUpdate(tag.substring(TAG_PREFIX.length()), code,
                        "https://github.com/" + REPO + "/releases/download/" + tag + "/" + file, digest, size);
            }
        }
        return best;
    }

    void download(Context context) throws Exception {
        File file = cacheFile(context);
        File temporary = File.createTempFile("update-", ".apk", context.getCacheDir());
        try {
            MessageDigest sha256 = MessageDigest.getInstance("SHA-256");
            long received = 0;
            try (InputStream stream = open(url); FileOutputStream output = new FileOutputStream(temporary)) {
                byte[] buffer = new byte[16384];
                int count;
                while ((count = stream.read(buffer)) != -1) {
                    received += count;
                    if (received > size) throw new IOException("APK exceeds declared size");
                    sha256.update(buffer, 0, count);
                    output.write(buffer, 0, count);
                }
            }
            StringBuilder hex = new StringBuilder("sha256:");
            for (byte value : sha256.digest()) hex.append(String.format(Locale.ROOT, "%02x", value & 0xff));
            if (received != size || !digest.contentEquals(hex)) throw new IOException("APK digest mismatch");
            verifyArchive(context, temporary);
            if (!temporary.renameTo(file)) throw new IOException("Could not save APK");
        } finally {
            temporary.delete();
        }
    }

    @SuppressWarnings("deprecation")
    private void verifyArchive(Context context, File archive) throws Exception {
        PackageManager manager = context.getPackageManager();
        PackageInfo installed = manager.getPackageInfo(context.getPackageName(), PackageManager.GET_SIGNATURES);
        PackageInfo incoming = manager.getPackageArchiveInfo(archive.getAbsolutePath(), PackageManager.GET_SIGNATURES);
        if (incoming == null || !installed.packageName.equals(incoming.packageName)
                || versionCode(incoming) != code || versionCode(installed) >= code
                || incoming.signatures == null || !Arrays.equals(installed.signatures, incoming.signatures)) {
            throw new IOException("APK identity or signature mismatch");
        }
    }

    @SuppressWarnings("deprecation")
    private static long versionCode(PackageInfo info) {
        return Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode;
    }

    static File cacheFile(Context context) {
        return new File(context.getCacheDir(), "todobyjong-update.apk");
    }

    private static InputStream open(String address) throws IOException {
        HttpsURLConnection connection = (HttpsURLConnection) new URL(address).openConnection();
        connection.setConnectTimeout(10000);
        connection.setReadTimeout(15000);
        connection.setRequestProperty("User-Agent", "todobyjong-android");
        try {
            if (connection.getResponseCode() != 200) throw new IOException("Update HTTP " + connection.getResponseCode());
            return new java.io.FilterInputStream(connection.getInputStream()) {
                @Override public void close() throws IOException {
                    try { super.close(); } finally { connection.disconnect(); }
                }
            };
        } catch (IOException error) {
            connection.disconnect();
            throw error;
        }
    }
}

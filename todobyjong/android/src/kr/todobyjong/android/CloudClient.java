package kr.todobyjong.android;

import android.content.Context;
import android.content.SharedPreferences;
import android.net.Uri;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import org.json.JSONException;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.KeyStore;
import java.util.regex.Pattern;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import javax.net.ssl.HttpsURLConnection;

final class CloudClient {
    private static final String SITE = "https://todobyjong.vercel.app";
    private static final Pattern PROJECT_URL = Pattern.compile("https://[a-z0-9-]+\\.supabase\\.co");
    private static final Pattern PROJECT_KEY = Pattern.compile("sb_publishable_[A-Za-z0-9_-]+");
    private static final String WRAPPING_KEY = "todobyjong.session.v1";
    private final SharedPreferences storage;
    private JSONObject session;
    private String project;
    private String apiKey;

    CloudClient(Context context) {
        storage = context.getSharedPreferences("planner_session", Context.MODE_PRIVATE);
    }

    boolean hasStoredSession() {
        return storage.contains("sealed");
    }

    String account() {
        if (session == null) return "";
        JSONObject user = session.optJSONObject("user");
        return session.optString("login_id", user == null ? "" : user.optString("email"));
    }

    JSONObject signIn(String identifier, String password) throws Exception {
        configure();
        JSONObject next = identifier.contains("@")
                ? token("password", data("email", identifier, "password", password))
                : request(SITE + "/api/login", data("identifier", identifier, "password", password), null, null);
        session = next;
        try {
            rpc("todo_change", data("kind", "bootstrap", "payload", new JSONObject()));
            JSONObject snapshot = snapshot();
            sealSession();
            return snapshot;
        } catch (Exception error) {
            clear();
            throw error;
        }
    }

    String accountID() {
        JSONObject user = session == null ? null : session.optJSONObject("user");
        return user == null ? "" : user.optString("id");
    }

    Object plannerRequest(JSONObject input) throws Exception {
        String path = input.getString("path");
        String method = input.getString("method");
        if ((path.equals("/api/admin/signup-requests") && method.equals("GET"))
                || (path.equals("/api/admin/approve-signup") && method.equals("POST"))) {
            configure();
            return authenticatedRequest(SITE + path, method, input.optJSONObject("body"), null);
        }
        boolean procedure = method.equals("POST") && path.matches(
                "rpc/todo_(snapshot_v2|snapshot|change|save_routine|drop_task_category|planner_change|pinned_memo|list_action|task_layout_change|delete_category)");
        boolean social = path.matches("todo_(profiles|friendships|messages|posts)") && method.matches("GET|POST|PATCH|DELETE");
        if (!procedure && !social && !(path.equals("todo_tasks") && method.equals("PATCH"))) {
            throw new IOException("Invalid planner request");
        }
        Uri.Builder target = Uri.parse(path).buildUpon();
        JSONObject filters = input.getJSONObject("filters");
        for (var keys = filters.keys(); keys.hasNext();) {
            String name = keys.next();
            target.appendQueryParameter(name, filters.getString(name));
        }
        JSONObject result = authenticated(target.toString(), method, input.optJSONObject("body"));
        if (result.has("_rows")) return result.getJSONArray("_rows");
        if (path.equals("todo_tasks")) return new org.json.JSONArray().put(result);
        return result;
    }

    JSONObject snapshot() throws Exception {
        try {
            return rpc("todo_snapshot_v2", new JSONObject());
        } catch (ServerError error) {
            if (!"PGRST202".equals(error.code)) throw error;
            return rpc("todo_snapshot", new JSONObject());
        }
    }

    void deleteCategory(String source, String destination) throws Exception {
        rpc("todo_delete_category", data("source_id", source, "destination_id", destination));
    }

    void change(String operation, String kind, JSONObject payload) throws Exception {
        rpc(operation, data("kind", kind, "payload", payload));
    }

    JSONObject pinnedMemo(JSONObject payload) throws Exception {
        return rpc("todo_pinned_memo", data("payload", payload));
    }

    void setRoutineMode(String id, boolean manual) throws Exception {
        String path = Uri.parse("todo_routines").buildUpon().appendQueryParameter("select", "id")
                .appendQueryParameter("id", "eq." + id).toString();
        authenticated(path, "PATCH", data("manual_add", manual));
    }

    void moveTaskCategory(Planner.Task task, Planner.Category category, Planner.Task anchor, boolean before) throws Exception {
        if (anchor != null) {
            JSONObject payload = data("id", task.id, "source_day", task.date.toString(), "source_category", task.category,
                    "target_category", category.id, "anchor_id", anchor.id, "placement", before ? "before" : "after");
            try {
                rpc("todo_drop_task_category", data("payload", payload));
                return;
            } catch (ServerError error) {
                if (!"PGRST202".equals(error.code)) throw error;
            }
        }
        String path = Uri.parse("todo_tasks").buildUpon()
                .appendQueryParameter("select", "id")
                .appendQueryParameter("id", "eq." + task.id)
                .appendQueryParameter("due_date", "eq." + task.date)
                .appendQueryParameter("category_id", "eq." + task.category)
                .toString();
        authenticated(path, "PATCH", data("category_id", category.id));
        if (anchor != null) change("todo_task_layout_change", "reorder_task", data(
                "id", task.id, "source_day", task.date.toString(), "anchor_id", anchor.id,
                "placement", before ? "before" : "after"));
    }

    void signOut() {
        try {
            if (session != null && project != null) {
                request(project + "/auth/v1/logout?scope=local", new JSONObject(), apiKey, session.optString("access_token"));
            }
        } catch (Exception ignored) {
            // Local sign-out is available when the network is down.
        } finally {
            clear();
        }
    }

    private void configure() throws Exception {
        if (project != null) return;
        JSONObject config = request(SITE + "/api/config", null, null, null);
        String url = config.getString("url");
        String key = config.getString("key");
        if (!PROJECT_URL.matcher(url).matches() || !PROJECT_KEY.matcher(key).matches()) {
            throw new IOException("Invalid project configuration");
        }
        project = url;
        apiKey = key;
    }

    private JSONObject rpc(String name, JSONObject body) throws Exception {
        return authenticated("rpc/" + name, "POST", body);
    }

    private JSONObject authenticated(String path, String method, JSONObject body) throws Exception {
        configure();
        return authenticatedRequest(project + "/rest/v1/" + path, method, body, apiKey);
    }

    private JSONObject authenticatedRequest(String target, String method, JSONObject body, String key) throws Exception {
        if (session == null) readSession();
        if (session == null) throw new Expired();
        if (session.optLong("expires_at") <= System.currentTimeMillis() / 1000 + 45) refresh();
        try {
            return request(target, body, key, session.getString("access_token"), method);
        } catch (ServerError error) {
            if (error.status != 401) throw error;
            refresh();
            return request(target, body, key, session.getString("access_token"), method);
        }
    }

    private JSONObject token(String grant, JSONObject body) throws Exception {
        return request(project + "/auth/v1/token?grant_type=" + grant, body, apiKey, null);
    }

    private void refresh() throws Exception {
        String alias = session.optString("login_id");
        try {
            session = token("refresh_token", data("refresh_token", session.getString("refresh_token")));
            if (!alias.isEmpty()) session.put("login_id", alias);
            sealSession();
        } catch (ServerError error) {
            if (error.status != 400 && error.status != 401 && error.status != 403) throw error;
            clear();
            throw new Expired();
        }
    }

    private static JSONObject request(String address, JSONObject body, String key, String bearer) throws Exception {
        return request(address, body, key, bearer, body == null ? "GET" : "POST");
    }

    private static JSONObject request(String address, JSONObject body, String key, String bearer, String method) throws Exception {
        HttpsURLConnection connection = (HttpsURLConnection) new URL(address).openConnection();
        try {
            connection.setConnectTimeout(12000);
            connection.setReadTimeout(12000);
            connection.setUseCaches(false);
            connection.setInstanceFollowRedirects(false);
            if (key != null) connection.setRequestProperty("apikey", key);
            if (bearer != null) connection.setRequestProperty("Authorization", "Bearer " + bearer);
            connection.setRequestMethod(method);
            if ("PATCH".equals(method)) {
                connection.setRequestProperty("Prefer", "return=representation");
                connection.setRequestProperty("Accept", "application/vnd.pgrst.object+json");
            }
            if (body != null) {
                connection.setRequestProperty("Content-Type", "application/json");
                connection.setDoOutput(true);
                try (var stream = connection.getOutputStream()) {
                    stream.write(body.toString().getBytes(StandardCharsets.UTF_8));
                }
            }
            int status = connection.getResponseCode();
            boolean successful = status >= 200 && status < 300;
            JSONObject result;
            try (InputStream stream = successful ? connection.getInputStream() : connection.getErrorStream()) {
                byte[] buffer = new byte[8192];
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                if (stream != null) {
                    for (int count; (count = stream.read(buffer)) != -1; ) {
                        bytes.write(buffer, 0, count);
                    }
                }
                String text = new String(bytes.toByteArray(), StandardCharsets.UTF_8);
                try {
                    if (text.startsWith("[")) result = data("_rows", new org.json.JSONArray(text));
                    else result = text.isEmpty() || "null".equals(text) ? new JSONObject() : new JSONObject(text);
                } catch (JSONException error) {
                    if (successful) throw error;
                    result = new JSONObject();
                }
            }
            if (!successful) throw new ServerError(status, result.optString("code"));
            return result;
        } finally {
            connection.disconnect();
        }
    }

    static JSONObject holidays() throws Exception {
        return request(SITE + "/api/holidays", null, null, null);
    }

    static JSONObject data(Object... pairs) {
        JSONObject data = new JSONObject();
        try {
            for (int i = 0; i < pairs.length; i += 2) {
                data.put((String) pairs[i], pairs[i + 1] == null ? JSONObject.NULL : pairs[i + 1]);
            }
            return data;
        } catch (JSONException error) {
            throw new IllegalArgumentException(error);
        }
    }

    private SecretKey key() throws GeneralSecurityException, IOException {
        KeyStore store = KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        SecretKey existing = (SecretKey) store.getKey(WRAPPING_KEY, null);
        if (existing != null) return existing;
        KeyGenerator generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        generator.init(new KeyGenParameterSpec.Builder(WRAPPING_KEY,
                KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .build());
        return generator.generateKey();
    }

    private void sealSession() throws Exception {
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, key());
        byte[] encrypted = cipher.doFinal(session.toString().getBytes(StandardCharsets.UTF_8));
        storage.edit().putString("iv", Base64.encodeToString(cipher.getIV(), Base64.NO_WRAP))
                .putString("sealed", Base64.encodeToString(encrypted, Base64.NO_WRAP)).apply();
    }

    private void readSession() {
        if (!hasStoredSession()) return;
        try {
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(Cipher.DECRYPT_MODE, key(), new GCMParameterSpec(128, decode("iv")));
            session = new JSONObject(new String(cipher.doFinal(decode("sealed")), StandardCharsets.UTF_8));
        } catch (Exception error) {
            clear();
        }
    }

    private byte[] decode(String key) {
        return Base64.decode(storage.getString(key, ""), Base64.NO_WRAP);
    }

    private void clear() {
        session = null;
        storage.edit().remove("iv").remove("sealed").apply();
    }

    static final class Expired extends Exception { }

    static final class ServerError extends Exception {
        final int status;
        final String code;

        ServerError(int status, String code) {
            this.status = status;
            this.code = code;
        }
    }
}

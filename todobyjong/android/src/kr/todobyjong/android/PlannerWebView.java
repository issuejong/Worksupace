package kr.todobyjong.android;

import android.content.Context;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.IOException;
import java.util.Scanner;
import java.util.concurrent.ExecutorService;
import org.json.JSONObject;

final class PlannerWebView extends WebView {
    interface Host {
        JSONObject holidays();
        void action(String command, String value);
    }

    private volatile boolean disposed;

    PlannerWebView(Context context, ExecutorService worker, CloudClient cloud, Host host) throws IOException {
        super(context);
        String html;
        try (Scanner input = new Scanner(context.getAssets().open("planner.html"), "UTF-8")) {
            html = input.useDelimiter("\\A").next();
        }
        getSettings().setAllowFileAccess(false);
        getSettings().setAllowContentAccess(false);
        getSettings().setBlockNetworkLoads(true);
        getSettings().setDomStorageEnabled(true);
        getSettings().setJavaScriptEnabled(true);
        setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return true;
            }
        });
        addJavascriptInterface(new Object() {
            @JavascriptInterface public void postMessage(String raw) {
                if (disposed) return;
                post(() -> {
                    if (disposed) return;
                    try {
                        JSONObject request = new JSONObject(raw);
                        int id = request.getInt("id");
                        String command = request.getString("command");
                        if ("holidays".equals(command)) {
                            reply(id, CloudClient.data("value", host.holidays()));
                        } else if ("account".equals(command)) {
                            String theme = context.getSharedPreferences("appearance", Context.MODE_PRIVATE).getString("theme", "dark");
                            reply(id, CloudClient.data("value", CloudClient.data("id", cloud.accountID(), "label", cloud.account(), "theme", theme)));
                        } else if ("request".equals(command) || "logout".equals(command)) {
                            worker.execute(() -> {
                                if (disposed) return;
                                try {
                                    if ("logout".equals(command)) {
                                        cloud.signOut();
                                        post(() -> { if (!disposed) host.action("logout", ""); });
                                    } else reply(id, CloudClient.data("value", cloud.plannerRequest(request)));
                                } catch (CloudClient.Expired error) {
                                    post(() -> { if (!disposed) host.action("expired", ""); });
                                } catch (CloudClient.ServerError error) {
                                    reply(id, CloudClient.data("status", error.status, "code", error.code, "error", "요청을 처리하지 못했어요."));
                                } catch (Exception error) {
                                    reply(id, CloudClient.data("error", "연결을 확인하고 다시 시도해 주세요."));
                                }
                            });
                        } else {
                            reply(id, new JSONObject());
                            host.action(command, request.optString("value"));
                        }
                    } catch (org.json.JSONException ignored) { }
                });
            }
        }, "AndroidPlanner");
        loadDataWithBaseURL("https://planner.invalid/", html, "text/html", "UTF-8", null);
    }

    private void reply(int id, JSONObject result) {
        post(() -> {
            if (!disposed) evaluateJavascript("window.receivePlannerResponse(" + id + ",JSON.parse("
                    + JSONObject.quote(result.toString()) + "))", null);
        });
    }

    @Override public void destroy() {
        disposed = true;
        removeJavascriptInterface("AndroidPlanner");
        super.destroy();
    }
}

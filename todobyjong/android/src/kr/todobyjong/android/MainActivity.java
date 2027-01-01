package kr.todobyjong.android;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.DatePickerDialog;
import android.content.ClipData;
import android.content.Context;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.text.InputType;
import android.view.DragEvent;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewConfiguration;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.HorizontalScrollView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.TextView;
import org.json.JSONObject;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Consumer;

public final class MainActivity extends Activity {
    private static final int EXPORT_TASKS = 18;
    private String exportCSV;
    private static final int UPDATE_SOURCE_PERMISSION = 17;
    private static final long UPDATE_CHECK_INTERVAL = 6 * 60 * 60 * 1000;
    private static final String[] REPEAT_KEYS = {"never", "daily", "weekly", "monthly", "yearly"};
    private static final String[] REPEAT_NAMES = {"반복 안 함", "매일", "매주", "매월", "매년"};
    private static final String[] COLOR_KEYS = {"pine", "clay", "ink", "gold", "plum"};
    private static final String[] COLOR_NAMES = {"솔잎", "벽돌", "남색", "황토", "자두"};
    private static final DateTimeFormatter DATE = DateTimeFormatter.ofPattern("M월 d일 EEEE", Locale.KOREAN);
    private static final DateTimeFormatter DAY = DateTimeFormatter.ofPattern("EEE", Locale.KOREAN);
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final ExecutorService updateWorker = Executors.newSingleThreadExecutor();
    private boolean updating, showingReleaseNotes;
    private boolean updateForeground;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable poll = new Runnable() {
        @Override public void run() {
            if (planner != null && shared == null && !busy) load(true);
            if (pinnedMemoEditor != null && pinnedMemoEditor.input.isShown()) pinnedMemoEditor.read();
            handler.postDelayed(this, 30000);
        }
    };
    private CloudClient cloud;
    private PlannerWebView shared;
    private boolean sharedReady;
    private LinearLayout root, week, list;
    private ScrollView scroll;
    private TextView status, dateTitle, daySummary;
    private JSONObject holidays = new JSONObject();
    private long holidayRefresh;
    private ProgressBar progress, completion;
    private TextView completionPercent;
    private boolean busy;
    private Planner planner;
    private String account = "";
    private String lastSnapshot = "";
    private String inlineCategory;
    private String inlineTitle = "";
    private EditText inlineInput;
    private LinearLayout inlineRow;
    private LinearLayout outsideTapEntry;
    private float tapX, tapY;
    private LocalDate selected = LocalDate.now();

    @Override protected void attachBaseContext(Context context) {
        String appearance = context.getSharedPreferences("appearance", MODE_PRIVATE).getString("theme", "dark");
        if ("system".equals(appearance)) {
            super.attachBaseContext(context);
        } else {
            Configuration configuration = new Configuration(context.getResources().getConfiguration());
            configuration.uiMode = (configuration.uiMode & ~Configuration.UI_MODE_NIGHT_MASK)
                    | ("light".equals(appearance) ? Configuration.UI_MODE_NIGHT_NO : Configuration.UI_MODE_NIGHT_YES);
            super.attachBaseContext(context.createConfigurationContext(configuration));
        }
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        try (java.util.Scanner input = new java.util.Scanner(getAssets().open("holidays.json"), "UTF-8")) {
            holidays = new JSONObject(input.useDelimiter("\\A").next());
            mergeHolidays(new JSONObject(getSharedPreferences("calendar", MODE_PRIVATE).getString("days", "{}")));
        } catch (Exception ignored) { /* 기본 자료가 없어도 온라인 갱신을 시도한다. */ }
        updateSystemBarAppearance();
        if (state != null && state.getString("selected_day") != null) {
            selected = LocalDate.parse(state.getString("selected_day"));
        }
        cloud = new CloudClient(getApplicationContext());
        if (cloud.hasStoredSession()) {
            screen();
            showStatus("동기화 중…", false);
            load(false);
        } else {
            loginScreen("");
        }
    }

    private void updateSystemBarAppearance() {
        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        View decor = getWindow().getDecorView();
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController controller = getWindow().getInsetsController();
            if (controller != null) {
                int mask = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS
                        | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                controller.setSystemBarsAppearance(dark ? 0 : mask, mask);
            }
        } else {
            int mask = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            int flags = decor.getSystemUiVisibility() & ~mask;
            decor.setSystemUiVisibility(dark ? flags : flags | mask);
        }
    }

    @Override protected void onStart() {
        super.onStart();
        if (planner != null && shared == null && !busy) load(true);
        handler.postDelayed(poll, 30000);
    }

    @Override protected void onResume() {
        super.onResume();
        updateForeground = true;
        refreshHolidays();
        if (planner != null && (shared == null || sharedReady) && !showingReleaseNotes) checkUpdate(false);
    }

    @Override protected void onPause() {
        updateForeground = false;
        super.onPause();
    }

    @Override protected void onStop() {
        handler.removeCallbacks(poll);
        if (pinnedMemoEditor != null) pinnedMemoEditor.save(false);
        super.onStop();
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        state.putString("selected_day", selected.toString());
        super.onSaveInstanceState(state);
    }

    @Override protected void onDestroy() {
        closeShared();
        worker.shutdown();
        updateWorker.shutdown();
        super.onDestroy();
    }

    private void checkUpdate(boolean manual) {
        var preferences = getSharedPreferences("app-update", MODE_PRIVATE);
        long elapsed = System.currentTimeMillis() - preferences.getLong("checked", 0);
        if (updating || (!manual && elapsed >= 0 && elapsed < UPDATE_CHECK_INTERVAL)) return;
        updating = true;
        updateWorker.execute(() -> {
            try {
                AppUpdate update = AppUpdate.latest(getApplicationContext());
                runOnUiThread(() -> {
                    updating = false;
                    if (!updateForeground || isDestroyed() || isFinishing()) return;
                    preferences.edit().putLong("checked", System.currentTimeMillis()).apply();
                    if (update != null) {
                        new AlertDialog.Builder(this).setTitle("업데이트가 있어요")
                            .setMessage("todobyjong " + update.version + " 버전을 설치할까요?")
                            .setPositiveButton("업데이트", (dialog, which) -> downloadUpdate(update))
                            .setNegativeButton("나중에", null).show();
                    } else if (manual) updateMessage("최신 버전을 사용 중이에요.");
                });
            } catch (Exception failure) {
                runOnUiThread(() -> {
                    updating = false;
                    if (manual && updateForeground) updateMessage("업데이트를 확인하지 못했어요. 잠시 후 다시 시도해 주세요.");
                });
            }
        });
    }

    private void downloadUpdate(AppUpdate update) {
        if (updating) return;
        updating = true;
        AlertDialog progress = new AlertDialog.Builder(this).setMessage("업데이트를 다운로드하는 중…")
            .setCancelable(false).show();
        updateWorker.execute(() -> {
            try {
                update.download(getApplicationContext());
                runOnUiThread(() -> {
                    updating = false;
                    if (isFinishing() || isDestroyed()) return;
                    progress.dismiss();
                    installUpdate();
                });
            } catch (Exception failure) {
                runOnUiThread(() -> {
                    updating = false;
                    if (isFinishing() || isDestroyed()) return;
                    progress.dismiss();
                    updateMessage("업데이트 파일을 확인하지 못했어요. 잠시 후 다시 시도해 주세요.");
                });
            }
        });
    }

    @SuppressWarnings("deprecation")
    private void installUpdate() {
        if (!AppUpdate.cacheFile(this).isFile()) {
            updateMessage("업데이트 파일을 다시 다운로드해 주세요.");
            return;
        }
        try {
            if (!getPackageManager().canRequestPackageInstalls()) {
                new AlertDialog.Builder(this).setTitle("업데이트 설치 권한")
                    .setMessage("설정에서 todobyjong의 ‘이 출처 허용’을 켜고 돌아오면 설치를 계속할 수 있어요.")
                    .setPositiveButton("설정 열기", (dialog, which) -> {
                        try {
                            startActivityForResult(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                                Uri.fromParts("package", getPackageName(), null)), UPDATE_SOURCE_PERMISSION);
                        } catch (RuntimeException unavailable) {
                            updateMessage("이 기기에서는 앱 설치 권한 설정을 열 수 없어요.");
                        }
                    }).setNegativeButton("나중에", null).show();
                return;
            }
            Uri uri = UpdateProvider.uri(getPackageName());
            Intent install = new Intent(Intent.ACTION_VIEW).setDataAndType(uri, AppUpdate.APK_TYPE)
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            install.setClipData(ClipData.newRawUri("todobyjong", uri));
            startActivity(install);
        } catch (RuntimeException unavailable) {
            updateMessage("설치 화면을 열 수 없어요.");
        }
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request == EXPORT_TASKS) {
            String csv = exportCSV;
            exportCSV = null;
            if (result != RESULT_OK) return;
            Uri destination = data == null ? null : data.getData();
            if (csv == null || destination == null || !"content".equals(destination.getScheme())) {
                updateMessage("저장 위치를 다시 선택해 주세요.");
                return;
            }
            worker.execute(() -> {
                try (java.io.OutputStream out = getContentResolver().openOutputStream(destination, "wt")) {
                    if (out == null) throw new java.io.IOException();
                    out.write(csv.getBytes(java.nio.charset.StandardCharsets.UTF_8));
                } catch (Exception error) {
                    runOnUiThread(() -> updateMessage("파일을 저장하지 못했어요. 다시 시도해 주세요."));
                }
            });
            return;
        }
        if (request == UPDATE_SOURCE_PERMISSION && getPackageManager().canRequestPackageInstalls()) installUpdate();
    }

    private void updateMessage(String message) {
        if (!isFinishing() && !isDestroyed()) {
            new AlertDialog.Builder(this).setMessage(message).setPositiveButton("확인", null).show();
        }
    }

    private void loginScreen(String message) {
        pinnedMemoEditor = null;
        screen();
        ScrollView container = new ScrollView(this);
        container.setFillViewport(true);
        root.addView(container, new LinearLayout.LayoutParams(-1, 0, 1));
        LinearLayout centering = column();
        centering.setGravity(Gravity.CENTER);
        centering.setPadding(dp(24), dp(24), dp(24), dp(24));
        container.addView(centering, new ScrollView.LayoutParams(-1, -1));

        LinearLayout form = column();
        int available = getResources().getDisplayMetrics().widthPixels - dp(80);
        centering.addView(form, new LinearLayout.LayoutParams(Math.min(available, dp(420)), -2));
        ImageView icon = new ImageView(this);
        icon.setImageResource(R.drawable.todobyjong);
        form.addView(icon, new LinearLayout.LayoutParams(dp(56), dp(56)));
        TextView heading = label("todobyjong", 31, R.color.ink, true);
        markHeading(heading);
        add(form, heading, 18);
        EditText identifier = field("아이디 또는 이메일", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        identifier.setAutofillHints("username");
        add(form, identifier, 24);
        EditText password = field("비밀번호", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        password.setAutofillHints("password");
        password.setImeOptions(EditorInfo.IME_ACTION_DONE);
        add(form, password, 10);
        Button submit = button("로그인", true);
        add(form, submit, 16);
        Button signup = button("회원가입", false);
        signup.setOnClickListener(view -> {
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://todobyjong.vercel.app/?signup=1")));
            } catch (android.content.ActivityNotFoundException error) {
                showStatus("회원가입 페이지를 열 브라우저가 없어요.", true);
            }
        });
        add(form, signup, 8);

        Runnable login = () -> {
            String loginID = identifier.getText().toString().trim();
            String secret = password.getText().toString();
            if (loginID.isEmpty() || secret.isEmpty()) {
                showStatus("아이디와 비밀번호를 입력해 주세요.", true);
                return;
            }
            submit.setEnabled(false);
            work(() -> fetch(cloud.signIn(loginID, secret)), result -> {
                getSystemService(InputMethodManager.class).hideSoftInputFromWindow(password.getWindowToken(), 0);
                password.getText().clear();
                plannerScreen(result);
            }, error -> {
                submit.setEnabled(true);
                showStatus(errorMessage(error, true), true);
            });
        };
        submit.setOnClickListener(view -> login.run());
        password.setOnEditorActionListener((view, action, event) -> {
            if (action != EditorInfo.IME_ACTION_DONE) return false;
            login.run();
            return true;
        });
        if (!message.isEmpty()) showStatus(message, true);
    }

    private void closeShared() {
        if (shared == null) return;
        root.removeView(shared);
        shared.destroy();
        shared = null;
        sharedReady = false;
    }

    private void plannerScreen(Snapshot snapshot) {
        account = snapshot.account;
        planner = snapshot.planner;
        screen();
        status = null;
        progress.setVisibility(View.VISIBLE);
        try {
            shared = new PlannerWebView(this, worker, cloud, new PlannerWebView.Host() {
                public JSONObject holidays() { return holidays; }
                public void action(String command, String value) {
                    if (shared == null || isDestroyed()) return;
                    switch (command) {
                        case "ready":
                            progress.setVisibility(View.GONE);
                            sharedReady = true;
                            showReleaseNotes();
                            break;
                        case "theme":
                            if (value.matches("light|dark|system")) {
                                getSharedPreferences("appearance", MODE_PRIVATE).edit().putString("theme", value).apply();
                            }
                            break;
                        case "exportTasks":
                            exportCSV = value;
                            try {
                                startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT)
                                    .addCategory(Intent.CATEGORY_OPENABLE).setType("text/csv")
                                    .putExtra(Intent.EXTRA_TITLE, "todobyjong.csv"), EXPORT_TASKS);
                            } catch (RuntimeException error) {
                                exportCSV = null;
                                updateMessage("파일 저장 화면을 열 수 없어요.");
                            }
                            break;
                        case "settings": checkUpdate(true); break;
                        case "expired":
                        case "logout":
                            closeShared();
                            planner = null;
                            lastSnapshot = "";
                            loginScreen(command.equals("expired") ? "로그인이 만료됐어요. 다시 로그인해 주세요." : "");
                            break;
                        case "fallback":
                            closeShared();
                            nativePlannerScreen(snapshot);
                            break;
                    }
                }
            });
            root.addView(shared, new LinearLayout.LayoutParams(-1, 0, 1));
            PlannerWebView view = shared;
            handler.postDelayed(() -> {
                if (!isDestroyed() && shared == view && !sharedReady) {
                    closeShared();
                    nativePlannerScreen(snapshot);
                }
            }, 30000);
        } catch (Exception failure) {
            closeShared();
            nativePlannerScreen(snapshot);
        }
    }

    @Override public void onBackPressed() {
        if (shared == null) { super.onBackPressed(); return; }
        shared.evaluateJavascript("(() => { const dialog = Array.from(document.querySelectorAll('dialog[open]')).pop(); if (dialog) dialog.close(); return !!dialog; })()",
            handled -> { if ("false".equals(handled)) moveTaskToBack(true); });
    }

    private void nativePlannerScreen(Snapshot snapshot) {
        screen();
        LinearLayout header = row();
        TextView title = label("todobyjong", 19, R.color.ink, true);
        header.addView(title, new LinearLayout.LayoutParams(0, -2, 1));
        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        android.widget.ImageButton theme = new android.widget.ImageButton(this);
        theme.setImageResource(dark ? R.drawable.ic_theme_sun : R.drawable.ic_theme_moon);
        theme.setImageTintList(ColorStateList.valueOf(color(R.color.ink)));
        theme.setContentDescription(dark ? "라이트 모드로 전환" : "다크 모드로 전환");
        theme.setBackground(selectable());
        theme.setOnClickListener(view -> setThemePreference(dark ? "light" : "dark"));
        header.addView(theme, new LinearLayout.LayoutParams(dp(44), dp(44)));
        android.widget.ImageButton memo = new android.widget.ImageButton(this);
        memo.setImageResource(R.drawable.ic_pinned_memo);
        memo.setImageTintList(ColorStateList.valueOf(color(R.color.ink)));
        memo.setContentDescription("고정 메모");
        memo.setBackground(selectable());
        memo.setOnClickListener(view -> showPinnedMemo());
        header.addView(memo, new LinearLayout.LayoutParams(dp(44), dp(44)));
        Button settings = button("설정", false);
        settings.setOnClickListener(view -> settings());
        header.addView(settings);
        add(root, header, 0);

        LinearLayout dateBar = row();
        dateTitle = label("", 24, R.color.ink, true);
        markHeading(dateTitle);
        dateTitle.setMinHeight(dp(48));
        dateTitle.setGravity(Gravity.CENTER_VERTICAL);
        dateTitle.setBackground(selectable());
        dateTitle.setOnClickListener(view -> pickDate(selected, this::chooseDate));
        dateBar.addView(dateTitle, new LinearLayout.LayoutParams(0, -2, 1));
        Button today = button("오늘", false);
        today.setOnClickListener(view -> chooseDate(LocalDate.now()));
        dateBar.addView(today);
        add(root, dateBar, 12);

        LinearLayout calendarPanel = column();
        HorizontalScrollView calendar = new HorizontalScrollView(this);
        calendar.setFillViewport(true);
        calendar.setHorizontalScrollBarEnabled(false);
        week = row();
        calendar.addView(week, new HorizontalScrollView.LayoutParams(-1, -2));
        add(calendarPanel, calendar, 0);

        LinearLayout bar = row();
        Button previous = button("이전 주", false);
        previous.setOnClickListener(view -> chooseDate(selected.minusWeeks(1)));
        bar.addView(previous, new LinearLayout.LayoutParams(0, -2, 1));
        Button next = button("다음 주", false);
        next.setOnClickListener(view -> chooseDate(selected.plusWeeks(1)));
        bar.addView(next, new LinearLayout.LayoutParams(0, -2, 1));
        add(calendarPanel, bar, 0);
        calendarPanel.setVisibility(View.GONE);
        Button calendarToggle = button("주간 달력", false);
        calendarToggle.setOnClickListener(view -> {
            boolean expand = calendarPanel.getVisibility() != View.VISIBLE;
            calendarPanel.setVisibility(expand ? View.VISIBLE : View.GONE);
            calendarToggle.setText(expand ? "주간 달력 접기" : "주간 달력");
        });
        add(root, calendarToggle, 2);
        add(root, calendarPanel, 4);
        daySummary = label("", 14, R.color.secondary, true);
        daySummary.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        daySummary.setPadding(0, dp(8), 0, dp(10));
        LinearLayout listHeader = row();
        listHeader.addView(daySummary, new LinearLayout.LayoutParams(0, -2, 1));
        Button listMenu = button("목록 메뉴", false);
        listMenu.setOnClickListener(view -> listActions());
        listHeader.addView(listMenu);
        add(root, listHeader, 0);
        LinearLayout progressRow = row();
        completion = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        completion.setMax(100);
        completion.setContentDescription("선택일 완료율");
        completion.setProgressTintList(ColorStateList.valueOf(color(R.color.accent)));
        completion.setProgressBackgroundTintList(ColorStateList.valueOf(color(R.color.line)));
        progressRow.addView(completion, new LinearLayout.LayoutParams(0, dp(8), 1));
        completionPercent = label("", 13, R.color.secondary, false);
        completionPercent.setPadding(dp(10), 0, 0, 0);
        completionPercent.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        progressRow.addView(completionPercent);
        add(root, progressRow, 2);

        scroll = new ScrollView(this);
        list = column();
        scroll.addView(list, new ScrollView.LayoutParams(-1, -2));
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        apply(snapshot, true);
        showReleaseNotes();
    }

    private void showReleaseNotes() {
        var prefs = getSharedPreferences("app-update", MODE_PRIVATE);
        if (showingReleaseNotes) return;
        try (var input = new java.util.Scanner(getAssets().open("current.json"), "UTF-8")) {
            String installed = getPackageManager().getPackageInfo(getPackageName(), 0).versionName;
            JSONObject release = new JSONObject(input.useDelimiter("\\A").next());
            if (installed.equals(release.getString("version")) && !installed.equals(prefs.getString("seen", ""))) {
                var changes = release.getJSONArray("changes");
                StringBuilder message = new StringBuilder("todobyjong ").append(installed);
                for (int i = 0; i < changes.length(); i++) message.append("\n\n").append(changes.getString(i));
                new AlertDialog.Builder(this).setTitle("업데이트 소식")
                        .setMessage(message.toString()).setPositiveButton("확인", null)
                        .setOnDismissListener(dialog -> showingReleaseNotes = false).show();
                showingReleaseNotes = true;
                prefs.edit().putString("seen", installed).apply();
                return;
            }
        } catch (Exception ignored) { /* 안내 자료가 없어도 업데이트 확인은 계속한다. */ }
        if (updateForeground) checkUpdate(false);
    }

    private void screen() {
        status = null;
        root = column();
        root.setBackgroundColor(color(R.color.paper));
        root.setPadding(dp(16), 0, dp(16), dp(8));
        root.setOnApplyWindowInsetsListener((view, insets) -> {
            int left, top, right, bottom;
            if (Build.VERSION.SDK_INT >= 30) {
                var safe = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                var ime = insets.getInsets(WindowInsets.Type.ime());
                left = safe.left; top = safe.top; right = safe.right; bottom = Math.max(safe.bottom, ime.bottom);
            } else {
                left = insets.getSystemWindowInsetLeft(); top = insets.getSystemWindowInsetTop();
                right = insets.getSystemWindowInsetRight(); bottom = insets.getSystemWindowInsetBottom();
            }
            if (shared != null) view.setPadding(left, top, right, bottom);
            else view.setPadding(left + dp(16), top, right + dp(16), bottom + dp(8));
            return insets;
        });
        progress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        progress.setIndeterminate(true);
        progress.setVisibility(View.GONE);
        root.addView(progress, new LinearLayout.LayoutParams(-1, dp(3)));
        setContentView(root);
        root.requestApplyInsets();
    }

    private void pickDate(LocalDate current, Consumer<LocalDate> action) {
        new DatePickerDialog(this, (picker, year, month, day) -> action.accept(LocalDate.of(year, month + 1, day)),
                current.getYear(), current.getMonthValue() - 1, current.getDayOfMonth()).show();
    }

    private void chooseDate(LocalDate date) {
        if (!selected.equals(date)) clearInlineEntry();
        selected = date;
        render();
        scroll.scrollTo(0, 0);
    }

    private void mergeHolidays(JSONObject updates) throws org.json.JSONException {
        java.util.Set<String> years = new java.util.HashSet<>();
        for (var keys = updates.keys(); keys.hasNext();) years.add(keys.next().substring(0, 4));
        JSONObject merged = new JSONObject();
        for (var keys = holidays.keys(); keys.hasNext();) {
            String day = keys.next();
            if (!years.contains(day.substring(0, 4))) merged.put(day, holidays.getString(day));
        }
        for (var keys = updates.keys(); keys.hasNext();) {
            String day = keys.next();
            merged.put(day, updates.getString(day));
        }
        holidays = merged;
    }

    private void refreshHolidays() {
        if (System.currentTimeMillis() < holidayRefresh) return;
        holidayRefresh = System.currentTimeMillis() + 3600000L;
        updateWorker.execute(() -> {
            try {
                JSONObject days = CloudClient.holidays();
                handler.post(() -> {
                    if (isDestroyed() || days.length() == 0) return;
                    try {
                        mergeHolidays(days);
                        getSharedPreferences("calendar", MODE_PRIVATE).edit().putString("days", holidays.toString()).apply();
                        if (shared != null) shared.evaluateJavascript("refreshHolidays()", null);
                        else if (planner != null && week != null) renderCalendar();
                    } catch (org.json.JSONException ignored) { }
                });
            } catch (Exception ignored) { /* 마지막으로 받은 공휴일을 유지한다. */ }
        });
    }

    private void renderCalendar() {
        String name = holidays.optString(selected.toString());
        android.text.SpannableStringBuilder heading = new android.text.SpannableStringBuilder(DATE.format(selected));
        if (!name.isEmpty()) {
            heading.append("  ");
            int start = heading.length();
            heading.append(name);
            heading.setSpan(new android.text.style.RelativeSizeSpan(0.75f), start, heading.length(), 0);
            heading.setSpan(new android.text.style.ForegroundColorSpan(color(R.color.holiday)), start, heading.length(), 0);
        }
        dateTitle.setText(heading);
        dateTitle.setContentDescription(heading + ", 달력 열기");
        week.removeAllViews();
        LocalDate monday = Planner.monday(selected);
        for (int day = 0; day < 7; day++) {
            LocalDate date = monday.plusDays(day);
            boolean active = date.equals(selected);
            Planner.DayProgress progress = planner.progressFor(date);
            String count = progress.remaining() > 0 ? Integer.toString(progress.remaining()) : progress.total > 0 ? "✓" : " ";
            Button cell = button(DAY.format(date) + "\n" + date.getDayOfMonth() + "\n" + count, active);
            cell.setTextSize(13);
            cell.setPadding(dp(2), 0, dp(2), 0);
            cell.setMinWidth(dp(48));
            cell.setMinHeight(dp(64));
            cell.setSelected(active);
            String holiday = holidays.optString(date.toString());
            if (!holiday.isEmpty()) cell.setTextColor(color(active ? R.color.holiday_selected : R.color.holiday));
            cell.setContentDescription(DATE.format(date) + (holiday.isEmpty() ? "" : ", " + holiday) + ", 남은 할 일 " + progress.remaining() + "개");
            cell.setOnClickListener(view -> chooseDate(date));
            week.addView(cell, new LinearLayout.LayoutParams(dp(48), -2, 1));
        }

    }

    private void render() {
        renderCalendar();
        Planner.DayProgress selectedProgress = planner.progressFor(selected);
        daySummary.setText(selectedProgress.total > 0 && selectedProgress.remaining() == 0
                ? "모두 완료" : "남은 할 일 " + selectedProgress.remaining() + "개");
        int percent = selectedProgress.total == 0 ? 0
                : Math.round(100f * selectedProgress.done / selectedProgress.total);
        completion.setProgress(percent);
        completionPercent.setText(percent + "%");
        boolean restoreInputFocus = inlineInput != null && inlineInput.hasFocus();
        if (inlineInput != null) inlineTitle = inlineInput.getText().toString();
        inlineInput = null;
        inlineRow = null;
        list.removeAllViews();
        List<Planner.Task> items = planner.tasksFor(selected, 0);
        if (planner.categories.isEmpty()) add(list, label("카테고리를 만들면 할 일을 추가할 수 있어요.", 15, R.color.secondary, false), 16);
        else taskSection("할 일", items, true);
        if (selected.equals(LocalDate.now())) {
            taskSection("날짜 미정", planner.tasksFor(selected, 2), false);
        }
        if (restoreInputFocus && inlineInput != null) {
            inlineInput.requestFocus();
            inlineInput.setSelection(inlineInput.length());
        }
    }

    private void taskSection(String heading, List<Planner.Task> items, boolean dayList) {
        if (items.isEmpty() && !dayList) return;
        addHeading(list, heading);
        for (Planner.Category category : planner.categories) {
            List<Planner.Task> rows = new ArrayList<>();
            for (Planner.Task task : items) if (task.category.equals(category.id)) rows.add(task);
            if (!rows.isEmpty() || dayList) addCategoryLabel(category, dayList, rows);
            List<Planner.Task> remaining = new ArrayList<>();
            List<Planner.Task> completed = new ArrayList<>();
            for (Planner.Task task : rows) (task.done ? completed : remaining).add(task);

            addTaskRows(category, remaining, dayList);
            if (dayList) {
                if (category.id.equals(inlineCategory)) addInlineEntry(category);
                routineSection(category, RoutineGroup.PENDING);
            }
            addTaskRows(category, completed, dayList);
            if (dayList) {
                routineSection(category, RoutineGroup.COMPLETED);
                routineSection(category, RoutineGroup.SUGGESTION);
            }
        }
    }

    private void addTaskRows(Planner.Category category, List<Planner.Task> rows, boolean dayList) {
        boolean reorderable = dayList && planner.taskLayoutAvailable && rows.size() > 1;
        boolean draggable = dayList && (reorderable || planner.categories.size() > 1);
        List<LinearLayout> rowViews = new ArrayList<>();
        View dropRoom = new View(this);
        for (Planner.Task task : rows) {
            String detail = task.notes;
            if (task.date != null && !task.date.equals(selected)) {
                detail = DATE.format(task.date) + (detail.isEmpty() ? "" : " · " + detail);
            }
            LinearLayout row = itemRow(task.title, detail, task.done, checked -> mutate("todo_change", "complete_task",
                CloudClient.data("id", task.id, "is_complete", checked), null),
                () -> taskActions(task, reorderable ? rows : java.util.Collections.emptyList()));
            if (draggable) {
                rowViews.add(row);
                enableDrag(row.getChildAt(1), row, task);
                enableDrop(row, category, task, rowViews, dropRoom);
            }
        }
        if (!rowViews.isEmpty()) list.addView(dropRoom, new LinearLayout.LayoutParams(-1, 0));
    }

    private void enableDrag(View handle, View row, Planner.Task task) {
        handle.setOnTouchListener(new View.OnTouchListener() {
            float x, y;
            final Runnable lift = () -> {
                if (handle.isPressed() && handle.isAttachedToWindow() && !busy) {
                    handle.cancelLongPress();
                    if (startTaskDrag(handle, row, task)) handle.setPressed(false);
                }
            };

            @Override public boolean onTouch(View view, MotionEvent event) {
                int action = event.getActionMasked();
                if (action == MotionEvent.ACTION_DOWN) {
                    x = event.getX();
                    y = event.getY();
                    view.postDelayed(lift, 500);
                } else if (action != MotionEvent.ACTION_MOVE || Math.hypot(event.getX() - x, event.getY() - y) > dp(8)) {
                    view.removeCallbacks(lift);
                }
                return false;
            }
        });
    }

    private boolean startTaskDrag(View view, View row, Planner.Task task) {
        View.DragShadowBuilder preview = new View.DragShadowBuilder(row) {
            @Override public void onDrawShadow(Canvas canvas) {
                Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
                paint.setColor(color(R.color.paper));
                canvas.drawRoundRect(0, 0, row.getWidth(), row.getHeight(), dp(12), dp(12), paint);
                super.onDrawShadow(canvas);
            }
        };
        return view.startDragAndDrop(null, preview, new TaskDrag(task, row.getHeight()), 0);
    }

    private static final class TaskDrag {
        final Planner.Task task;
        final int height;
        TaskDrag(Planner.Task task, int height) { this.task = task; this.height = height; }
    }

    private void enableDrop(View target, Planner.Category category, Planner.Task anchor,
                            List<LinearLayout> rows, View dropRoom) {
        target.setOnDragListener((view, event) -> {
            Object item = event.getLocalState();
            TaskDrag drag = item instanceof TaskDrag ? (TaskDrag) item : null;
            boolean crossCategory = drag != null && !drag.task.category.equals(category.id);
            if (drag != null) {
                if (!selected.equals(drag.task.date) || drag.task == anchor) return false;
                if (!crossCategory && (anchor == null || !planner.taskLayoutAvailable || drag.task.done != anchor.done)) return false;
            } else return false;

            switch (event.getAction()) {
                case DragEvent.ACTION_DRAG_STARTED:
                    return !busy;
                case DragEvent.ACTION_DRAG_ENTERED:
                    view.setBackground(shape(color(R.color.line), dp(8)));
                    if (crossCategory && dropRoom != null) {
                        resizeDropRoom(dropRoom, drag.height);
                        shiftRows(rows, rows.indexOf(view), drag.height);
                    }
                    return true;
                case DragEvent.ACTION_DRAG_EXITED:
                case DragEvent.ACTION_DRAG_ENDED:
                    view.setBackground(null);
                    if (crossCategory && dropRoom != null && dropRoom.getLayoutParams().height != 0) {
                        resizeDropRoom(dropRoom, 0);
                        shiftRows(rows, 0, 0);
                    }
                    return true;
                case DragEvent.ACTION_DROP:
                    if (busy) return false;
                    closeInlineEntry();
                    boolean before = event.getY() < view.getHeight() / 2f;
                    if (!crossCategory) reorderTask(drag.task, anchor, before);
                    else mutateTaskPosition(() -> { cloud.moveTaskCategory(drag.task, category, anchor, true); return null; });
                    return true;
                default:
                    return true;
            }
        });
    }

    private void resizeDropRoom(View room, int height) {
        var params = room.getLayoutParams();
        params.height = height;
        room.setLayoutParams(params);
    }

    private void shiftRows(List<LinearLayout> rows, int start, int height) {
        for (int i = Math.max(start, 0); i < rows.size(); i++) {
            LinearLayout row = rows.get(i);
            for (int child = 0; child < row.getChildCount(); child++) {
                row.getChildAt(child).animate().translationY(height).setDuration(150).start();
            }
        }
    }

    private void reorderCategory(Planner.Category category, Planner.Category anchor, boolean before) {
        List<Planner.Category> categories = new ArrayList<>(planner.categories);
        if (!categories.remove(category)) return;
        int index = categories.indexOf(anchor);
        if (index < 0) return;
        categories.add(index + (before ? 0 : 1), category);
        org.json.JSONArray ids = new org.json.JSONArray();
        for (Planner.Category item : categories) ids.put(item.id);
        mutate("todo_planner_change", "reorder_categories", CloudClient.data("ids", ids), null);
    }

    private void reorderTask(Planner.Task task, Planner.Task anchor, boolean before) {
        mutateTaskPosition(() -> {
            cloud.change("todo_task_layout_change", "reorder_task", CloudClient.data(
                    "id", task.id, "anchor_id", anchor.id, "placement", before ? "before" : "after",
                    "source_day", task.date.toString()));
            return null;
        });
    }

    private void mutateTaskPosition(Operation<Void> change) {
        mutate(() -> {
            try {
                return change.run();
            } catch (CloudClient.ServerError error) {
                if ("22023".equals(error.code) || "PGRST116".equals(error.code)) {
                    throw new CloudClient.ServerError(409, "TASK_POSITION_CHANGED");
                }
                throw error;
            }
        }, null, () -> {});
    }

    private void listActions() {
        if (planner == null || busy) return;
        LocalDate source = selected;
        List<Planner.Task> tasks = planner.tasksFor(source, 0);
        List<Planner.Task> remaining = new ArrayList<>();
        for (Planner.Task task : tasks) if (!task.done) remaining.add(task);
        List<String> labels = new ArrayList<>();
        List<Runnable> actions = new ArrayList<>();
        if (!remaining.isEmpty()) {
            if (!source.equals(LocalDate.now())) {
                labels.add("미완료 할 일 오늘로 옮기기");
                actions.add(() -> {
                    LocalDate today = LocalDate.now();
                    if (!source.equals(today)) applyListAction("move", source, today, remaining, null);
                });
            }
            labels.add("미완료 할 일 내일 하기");
            actions.add(() -> {
                LocalDate tomorrow = LocalDate.now().plusDays(1);
                if (source.equals(tomorrow)) chooseListDate("move", source, remaining);
                else applyListAction("move", source, tomorrow, remaining, null);
            });
            labels.add("미완료 할 일 다른 날 하기");
            actions.add(() -> chooseListDate("move", source, remaining));
        }
        if (!tasks.isEmpty()) {
            labels.add("할 일 선택");
            actions.add(() -> selectListTasks(source, tasks));
            labels.add("모든 할 일 복사");
            actions.add(() -> chooseListDate("copy", source, tasks));
            labels.add("모든 할 일 삭제");
            actions.add(() -> confirmListDeletion(source, tasks));
        }
        labels.add("밀린 할 일");
        actions.add(this::showOverdueTasks);
        new AlertDialog.Builder(this).setTitle("목록 메뉴")
                .setItems(labels.toArray(new String[0]), (dialog, item) -> actions.get(item).run())
                .setNegativeButton("닫기", null).show();
    }

    private void selectListTasks(LocalDate source, List<Planner.Task> tasks) {
        String[] names = tasks.stream().map(task -> task.title).toArray(String[]::new);
        boolean[] included = new boolean[tasks.size()];
        new AlertDialog.Builder(this).setTitle("할 일 선택")
                .setMultiChoiceItems(names, included, (ignored, index, checked) -> included[index] = checked)
                .setNegativeButton("취소", null).setPositiveButton("확인", (ignored, choice) -> {
                    List<Planner.Task> chosen = new ArrayList<>();
                    for (int i = 0; i < tasks.size(); i++) if (included[i]) chosen.add(tasks.get(i));
                    if (chosen.isEmpty()) return;
                    new AlertDialog.Builder(this).setTitle("선택한 할 일 " + chosen.size() + "개")
                            .setItems(new String[]{"옮기기", "복사", "삭제"}, (dialog, action) -> {
                                if (action == 2) confirmListDeletion(source, chosen);
                                else chooseListDate(action == 0 ? "move" : "copy", source, chosen);
                            }).setNegativeButton("취소", null).show();
                }).show();
    }

    private void chooseListDate(String action, LocalDate source, List<Planner.Task> tasks) {
        pickDate(source.plusDays(1), target -> {
            if (source.equals(target)) showStatus("다른 날짜를 선택해 주세요.", true);
            else applyListAction(action, source, target, tasks, null);
        });
    }

    private void confirmListDeletion(LocalDate source, List<Planner.Task> tasks) {
        new AlertDialog.Builder(this).setTitle("할 일 " + tasks.size() + "개를 삭제할까요?")
                .setNegativeButton("취소", null).setPositiveButton("삭제", (ignored, choice) ->
                    applyListAction("delete", source, null, tasks, null)).show();
    }

    private void applyListAction(String kind, LocalDate source, LocalDate target, List<Planner.Task> tasks, Planner.Category category) {
        org.json.JSONArray ids = new org.json.JSONArray();
        for (Planner.Task task : tasks) ids.put(task.id);
        mutate("todo_list_action", kind, CloudClient.data("source_day", source.toString(), "ids", ids,
                "target_day", target == null ? null : target.toString(), "category_id", category == null ? null : category.id), null);
    }

    private void showOverdueTasks() {
        List<Planner.Task> tasks = planner.tasksFor(LocalDate.now(), 1);
        AlertDialog.Builder dialog = new AlertDialog.Builder(this).setTitle("밀린 할 일")
                .setNegativeButton("닫기", null);
        if (tasks.isEmpty()) dialog.setMessage("밀린 할 일이 없어요.");
        else {
            String[] labels = new String[tasks.size()];
            for (int index = 0; index < tasks.size(); index++) {
                Planner.Task task = tasks.get(index);
                labels[index] = DATE.format(task.date) + " · " + task.title;
            }
            dialog.setItems(labels, (ignored, index) -> taskActions(tasks.get(index)));
        }
        dialog.show();
    }

    private enum RoutineGroup { PENDING, COMPLETED, SUGGESTION }

    private void routineSection(Planner.Category category, RoutineGroup group) {
        LocalDate date = selected;
        for (Planner.Routine routine : planner.routines) {
            if (!routine.category.equals(category.id)) continue;
            String state = planner.routineStatus(routine.id, date);
            if (state.isEmpty() && !routine.matches(date)) continue;
            boolean suggestionOnly = routine.manualAdd && state.isEmpty();
            if (suggestionOnly != (group == RoutineGroup.SUGGESTION)) continue;
            if (state.equals("completed") != (group == RoutineGroup.COMPLETED)) continue;
            String detail = routine.time.isEmpty() ? routine.notes : routine.time.substring(0, 5) +
                    (routine.notes.isEmpty() ? "" : " · " + routine.notes);
            if (suggestionOnly) {
                LinearLayout suggestion = row();
                View marker = new View(this);
                marker.setBackground(shape(color(R.color.line), dp(5)));
                LinearLayout.LayoutParams markerSize = new LinearLayout.LayoutParams(dp(18), dp(18));
                markerSize.setMargins(dp(15), 0, dp(15), 0);
                suggestion.addView(marker, markerSize);
                String title = routine.time.isEmpty() ? routine.title : routine.title + " " + routine.time.substring(0, 5);
                TextView name = label(title, 16, R.color.secondary, false);
                name.setPadding(dp(4), 0, dp(6), 0);
                name.setOnClickListener(view -> routineMode(routine));
                suggestion.addView(name, new LinearLayout.LayoutParams(0, -2, 1));
                Button add = button("+", false);
                add.setContentDescription(routine.title + " 추가");
                add.setOnClickListener(view -> routineStatus(routine, date, "added"));
                suggestion.addView(add, new LinearLayout.LayoutParams(dp(48), -2));
                list.addView(suggestion);
                continue;
            }
            if (state.equals("skipped")) detail = detail.isEmpty() ? "건너뜀" : detail + " · 건너뜀";
            itemRow(routine.title, detail, state.equals("completed"), checked ->
                routineStatus(routine, date, checked ? "completed" : routine.manualAdd ? "added" : null), () ->
                new AlertDialog.Builder(this).setTitle(routine.title).setItems(
                    new String[] {"완료", routine.manualAdd ? "추가 취소" : "건너뛰기", "상태 초기화", "추가 방식"}, (dialog, choice) -> {
                    if (choice == 3) routineMode(routine);
                    else routineStatus(routine, date, new String[] {"completed", routine.manualAdd ? null : "skipped", null}[choice]);
                }).show());
        }
    }

    private void routineMode(Planner.Routine routine) {
        new AlertDialog.Builder(this).setTitle("목록에 추가")
                .setSingleChoiceItems(new String[] {"자동 추가", "직접 추가 (+)"}, routine.manualAdd ? 1 : 0, (dialog, choice) -> {
                    dialog.dismiss();
                    if ((choice == 1) != routine.manualAdd) {
                        mutate(() -> { cloud.setRoutineMode(routine.id, choice == 1); return null; }, null, () -> {});
                    }
                }).setNegativeButton("닫기", null).show();
    }

    private void routineStatus(Planner.Routine routine, LocalDate date, String state) {
        mutate("todo_planner_change", "set_routine_day", CloudClient.data(
                "id", routine.id, "scheduled_on", date.toString(), "status", state), null);
    }

    private LinearLayout itemRow(String title, String note, boolean completed, Consumer<Boolean> update, Runnable open) {
        LinearLayout row = row();
        CheckBox box = new CheckBox(this);
        box.setMinWidth(dp(48));
        box.setMinimumHeight(dp(48));
        box.setButtonTintList(ColorStateList.valueOf(color(R.color.accent)));
        int markWidth = box.getButtonDrawable().getIntrinsicWidth();
        box.setPaddingRelative(Math.max(0, (dp(48) - markWidth) / 2), 0, 0, 0);
        box.setContentDescription(title + " 완료");
        box.setChecked(completed);
        box.setOnClickListener(view -> {
            boolean requested = box.isChecked();
            box.setChecked(completed);
            if (!busy) update.accept(requested);
        });
        row.addView(box, new LinearLayout.LayoutParams(dp(48), -2));

        LinearLayout details = column();
        details.setGravity(Gravity.CENTER_VERTICAL);
        details.setMinimumHeight(dp(48));
        details.setPadding(dp(4), dp(6), dp(6), dp(6));
        details.setBackground(selectable());
        details.setFocusable(true);
        details.setContentDescription(title + (note.isEmpty() ? "" : ", " + note));
        details.setOnClickListener(view -> open.run());
        TextView name = label(title, 16, R.color.ink, false);
        if (completed) name.setPaintFlags(name.getPaintFlags() | Paint.STRIKE_THRU_TEXT_FLAG);
        details.addView(name);
        if (!note.isEmpty()) details.addView(label(note, 14, R.color.secondary, false));
        row.addView(details, new LinearLayout.LayoutParams(0, -2, 1));
        list.addView(row);
        divider(list);
        return row;
    }

    private void addCategoryLabel(Planner.Category category, boolean canAdd, List<Planner.Task> tasks) {
        LinearLayout heading = row();
        View dot = new View(this);
        dot.setBackground(shape(categoryColor(category.color), dp(10)));
        heading.addView(dot, new LinearLayout.LayoutParams(dp(8), dp(8)));
        TextView text = label(category.title, 14, R.color.secondary, true);
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(0, -2, 1);
        params.leftMargin = dp(8);
        heading.addView(text, params);
        if (canAdd) {
            if (tasks.size() > 1 && planner.taskLayoutAvailable) {
                android.widget.ImageButton sort = new android.widget.ImageButton(this);
                sort.setImageResource(R.drawable.ic_sort_arrows);
                sort.setImageTintList(ColorStateList.valueOf(color(R.color.ink)));
                sort.setBackground(selectable());
                sort.setContentDescription(category.title + " 정렬");
                sort.setOnClickListener(view -> new AlertDialog.Builder(this).setTitle("카테고리 정렬")
                    .setItems(new String[]{"이름순", "미완료 우선"}, (dialog, choice) -> {
                        List<Planner.Task> ordered = new ArrayList<>(tasks);
                        if (choice == 0) {
                            java.text.Collator collator = java.text.Collator.getInstance(Locale.KOREAN);
                            ordered.sort((a, b) -> collator.compare(a.title, b.title));
                        } else ordered.sort((a, b) -> Boolean.compare(a.done, b.done));
                        applyListAction("sort", selected, null, ordered, category);
                    }).show());
                heading.addView(sort, new LinearLayout.LayoutParams(dp(44), dp(44)));
            }
            Button plus = button("+", false);
            plus.setContentDescription(category.title + "에 할 일 추가");
            plus.setOnClickListener(view -> {
                outsideTapEntry = null;
                if (!category.id.equals(inlineCategory)) {
                    clearInlineEntry();
                    inlineCategory = category.id;
                    render();
                }
                if (inlineInput != null) {
                    inlineInput.requestFocus();
                    inlineInput.setSelection(inlineInput.length());
                    getSystemService(InputMethodManager.class).showSoftInput(inlineInput, InputMethodManager.SHOW_IMPLICIT);
                }
            });
            heading.addView(plus, new LinearLayout.LayoutParams(dp(48), -2));
            if (planner.categories.size() > 1) {
                enableDrop(heading, category, null, java.util.Collections.emptyList(), null);
            }
        }
        add(list, heading, 12);
    }

    @Override public boolean dispatchTouchEvent(MotionEvent event) {
        if (event.getActionMasked() == MotionEvent.ACTION_DOWN) {
            outsideTapEntry = null;
            if (inlineRow != null) {
                Rect bounds = new Rect();
                tapX = event.getRawX();
                tapY = event.getRawY();
                if (inlineRow.getGlobalVisibleRect(bounds) && !bounds.contains((int) tapX, (int) tapY)) {
                    outsideTapEntry = inlineRow;
                }
            }
        }
        boolean handled = super.dispatchTouchEvent(event);
        if (event.getActionMasked() == MotionEvent.ACTION_UP) {
            int slop = ViewConfiguration.get(this).getScaledTouchSlop();
            if (outsideTapEntry != null && outsideTapEntry == inlineRow
                    && Math.hypot(event.getRawX() - tapX, event.getRawY() - tapY) <= slop) closeInlineEntry();
            outsideTapEntry = null;
        }
        return handled;
    }

    private void closeInlineEntry() {
        if (inlineInput != null) {
            getSystemService(InputMethodManager.class).hideSoftInputFromWindow(inlineInput.getWindowToken(), 0);
            list.removeView(inlineRow);
        }
        clearInlineEntry();
    }

    private void clearInlineEntry() {
        inlineCategory = null;
        inlineTitle = "";
        inlineInput = null;
        inlineRow = null;
    }

    private void addInlineEntry(Planner.Category category) {
        LinearLayout entry = row();
        EditText field = field("할 일 입력", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        field.setSingleLine(true);
        field.setText(inlineTitle);
        field.setContentDescription(category.title + " 할 일 입력");
        field.setImeOptions(EditorInfo.IME_ACTION_DONE);
        inlineInput = field;
        View markerSpace = new View(this);
        entry.addView(markerSpace, new LinearLayout.LayoutParams(dp(48), 1));
        field.setPaddingRelative(dp(4), field.getPaddingTop(), field.getPaddingEnd(), field.getPaddingBottom());
        entry.addView(field, new LinearLayout.LayoutParams(0, -2, 1));
        Button save = button("추가", true);
        save.setOnClickListener(view -> saveInlineEntry(category, field));
        entry.addView(save);
        Button cancel = button("×", false);
        cancel.setContentDescription("입력 닫기");
        cancel.setOnClickListener(view -> closeInlineEntry());
        entry.addView(cancel, new LinearLayout.LayoutParams(dp(48), -2));
        field.setOnEditorActionListener((view, action, event) -> {
            if (action != EditorInfo.IME_ACTION_DONE) return false;
            saveInlineEntry(category, field);
            return true;
        });
        inlineRow = entry;
        list.addView(entry);
    }

    private void saveInlineEntry(Planner.Category category, EditText field) {
        String title = field.getText().toString().trim();
        if (busy || title.isEmpty()) return;
        LocalDate day = selected;
        mutate("todo_change", "add_task", CloudClient.data("id", UUID.randomUUID().toString(),
                "title", title, "category_id", category.id, "due_date", day.toString()), null, () -> {
            if (day.equals(selected) && category.id.equals(inlineCategory)
                    && inlineInput != null && title.equals(inlineInput.getText().toString().trim())) {
                inlineInput.setText("");
            }
        });
    }

    private int categoryColor(String category) {
        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        int[] light = {0xff4b704f, 0xff9c4f3a, 0xff465d74, 0xff845817, 0xff79516d};
        int[] night = {0xffa8caa4, 0xffe49a85, 0xff96b8d1, 0xffdebb7d, 0xffc7a6ca};
        return (dark ? night : light)[index(COLOR_KEYS, category)];
    }

    private void taskActions(Planner.Task task) {
        taskActions(task, java.util.Collections.emptyList());
    }

    private void taskActions(Planner.Task task, List<Planner.Task> peers) {
        LocalDate today = LocalDate.now();
        LocalDate tomorrow = today.plusDays(1);
        List<String> labels = new ArrayList<>();
        List<Runnable> actions = new ArrayList<>();
        if (!today.equals(task.date)) {
            labels.add("오늘로 옮기기");
            actions.add(() -> moveTask(task, today));
        }
        if (!tomorrow.equals(task.date)) {
            labels.add("내일로 옮기기");
            actions.add(() -> moveTask(task, tomorrow));
        }
        labels.add("다른 날짜로 옮기기");
        actions.add(() -> pickDate(task.date == null ? selected : task.date, date -> moveTask(task, date)));
        int position = peers.indexOf(task);
        if (position > 0) {
            labels.add("위로 옮기기");
            actions.add(() -> reorderTask(task, peers.get(position - 1), true));
        }
        if (position >= 0 && position + 1 < peers.size()) {
            labels.add("아래로 옮기기");
            actions.add(() -> reorderTask(task, peers.get(position + 1), false));
        }
        labels.add("할 일 수정");
        actions.add(() -> editTask(task));
        labels.add("삭제");
        actions.add(() -> confirmTaskDelete(task, null));
        new AlertDialog.Builder(this).setTitle(task.title)
                .setItems(labels.toArray(new String[0]), (dialog, item) -> actions.get(item).run())
                .setNegativeButton("닫기", null).show();
    }

    private void moveTask(Planner.Task task, LocalDate date) {
        if (!date.equals(task.date)) {
            mutate("todo_change", "move_task", CloudClient.data("id", task.id, "due_date", date.toString()), null);
        }
    }

    private void confirmTaskDelete(Planner.Task task, AlertDialog editor) {
        new AlertDialog.Builder(this).setTitle("이 할 일을 삭제할까요?").setMessage(task.title)
                .setNegativeButton("취소", null).setPositiveButton("삭제", (confirm, which) ->
                    mutate("todo_change", "delete_task", CloudClient.data("id", task.id), editor)).show();
    }

    private void editTask(Planner.Task task) {
        if (planner.categories.isEmpty()) return;
        LinearLayout form = dialogForm();
        EditText title = field("할 일", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        title.setText(task == null ? "" : task.title);
        form.addView(title);
        List<Planner.Category> categories = new ArrayList<>(planner.categories);
        String[] categoryNames = new String[categories.size()];
        int categorySelection = 0;
        for (int i = 0; i < categories.size(); i++) {
            categoryNames[i] = categories.get(i).title;
            if (task != null && task.category.equals(categories.get(i).id)) categorySelection = i;
        }
        Spinner category = picker(form, "카테고리", categoryNames, categorySelection);
        LocalDate[] due = { task == null ? selected : task.date };
        Button date = button(dateLabel(due[0]), false);
        date.setOnClickListener(view -> pickDate(due[0] == null ? selected : due[0], chosen -> {
            due[0] = chosen;
            date.setText(dateLabel(chosen));
        }));
        add(form, date, 8);
        Spinner repeat = picker(form, "반복", REPEAT_NAMES, task == null ? 0 : index(REPEAT_KEYS, task.repeat));
        CheckBox noDate = new CheckBox(this);
        noDate.setText("날짜 미정");
        noDate.setChecked(due[0] == null);
        date.setEnabled(due[0] != null);
        repeat.setEnabled(due[0] != null);
        noDate.setOnCheckedChangeListener((view, checked) -> {
            date.setEnabled(!checked);
            repeat.setEnabled(!checked);
        });
        add(form, noDate, 0);

        EditText notes = field("메모", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        notes.setSingleLine(false);
        notes.setMinLines(2);
        notes.setMaxLines(4);
        notes.setText(task == null ? "" : task.notes);
        add(form, notes, 8);
        String id = task == null ? UUID.randomUUID().toString() : task.id;
        AlertDialog.Builder builder = new AlertDialog.Builder(this).setTitle(task == null ? "할 일 추가" : "할 일 편집")
                .setView(scrollDialog(form)).setNegativeButton("취소", null).setPositiveButton("저장", null);
        if (task != null) builder.setNeutralButton("삭제", null);
        AlertDialog dialog = builder.create();
        dialog.show();
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(view -> {
            String name = title.getText().toString().trim();
            if (name.isEmpty()) { title.setError("할 일을 입력해 주세요."); return; }
            LocalDate day = noDate.isChecked() ? null : due[0] == null ? selected : due[0];
            mutate("todo_change", task == null ? "add_task" : "edit_task", CloudClient.data(
                    "id", id, "title", name, "category_id", categories.get(category.getSelectedItemPosition()).id,
                    "notes", notes.getText().toString(), "due_date", day == null ? null : day.toString(),
                    "repeat_rule", day == null ? "never" : REPEAT_KEYS[repeat.getSelectedItemPosition()]), dialog);
        });
        if (task != null) dialog.getButton(AlertDialog.BUTTON_NEUTRAL)
                .setOnClickListener(view -> confirmTaskDelete(task, dialog));
    }

    private PinnedMemoEditor pinnedMemoEditor;

    private void showPinnedMemo() {
        if (pinnedMemoEditor == null) pinnedMemoEditor = new PinnedMemoEditor();
        pinnedMemoEditor.show();
    }

    private class PinnedMemoEditor {
        private final EditText input = field("메모 입력", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        private final TextView feedback = label("", 13, R.color.secondary, false);
        private final Button save = button("다시 저장", true);
        private final Button retry = button("다시 불러오기", false);
        private final LinearLayout content = dialogForm();
        private final Runnable autoSave = () -> save(false);
        private long revision = -1;
        private boolean loading, saving, dirty, conflict, saveFailed, loadingText;

        PinnedMemoEditor() {
            int lines = Math.max(5, Math.min(20, (getResources().getConfiguration().screenHeightDp - 220) / 28));
            input.setLines(lines);
            input.setGravity(Gravity.TOP | Gravity.START);
            input.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(10000)});
            input.setEnabled(false);
            add(content, input, 0);
            add(content, feedback, 8);
            add(content, save, 6);
            save.setVisibility(View.GONE);
            add(content, retry, 6);
            retry.setVisibility(View.GONE);
            input.addTextChangedListener(new android.text.TextWatcher() {
                @Override public void beforeTextChanged(CharSequence text, int start, int count, int after) {}
                @Override public void onTextChanged(CharSequence text, int start, int before, int count) {
                    if (loadingText) return;
                    dirty = true;
                    if (!conflict) {
                        saveFailed = false;
                        setFeedback("저장 중…", false);
                        schedule();
                    }
                }
                @Override public void afterTextChanged(android.text.Editable text) {}
            });
            save.setOnClickListener(view -> save(true));
            retry.setOnClickListener(view -> read());
        }

        void show() {
            if (content.getParent() instanceof android.view.ViewGroup) {
                ((android.view.ViewGroup) content.getParent()).removeView(content);
            }
            LinearLayout heading = row();
            heading.setPadding(dp(24), dp(12), dp(16), 0);
            TextView title = label("메모", 20, R.color.ink, true);
            markHeading(title);
            heading.addView(title, new LinearLayout.LayoutParams(0, -2, 1));
            Button close = button("닫기", false);
            heading.addView(close, new LinearLayout.LayoutParams(-2, -2));
            AlertDialog dialog = new AlertDialog.Builder(MainActivity.this)
                    .setCustomTitle(heading).setView(scrollDialog(content)).create();
            close.setOnClickListener(ignored -> dialog.dismiss());
            dialog.setOnDismissListener(ignored -> save(false));
            dialog.show();
            read();
        }

        private void read() {
            if (loading || saving || dirty) return;
            loading = true;
            if (revision < 0) setFeedback("불러오는 중…", false);
            worker.execute(() -> {
                try {
                    JSONObject result = cloud.pinnedMemo(new JSONObject());
                    runOnUiThread(() -> {
                        loading = false;
                        if (pinnedMemoEditor != this || saving || dirty) return;
                        long next = result.optLong("revision");
                        if (next != revision) {
                            loadingText = true;
                            input.setText(result.optString("body"));
                            loadingText = false;
                        }
                        boolean firstLoad = revision < 0;
                        revision = next;
                        input.setEnabled(true);
                        if (firstLoad) setFeedback("", false);
                    });
                } catch (Exception error) {
                    runOnUiThread(() -> {
                        loading = false;
                        if (pinnedMemoEditor == this && revision < 0) setFeedback("메모를 불러오지 못했어요.", true);
                    });
                }
            });
        }

        private void schedule() {
            handler.removeCallbacks(autoSave);
            handler.postDelayed(autoSave, 700);
        }

        private void save(boolean manually) {
            if (pinnedMemoEditor != this || !dirty || saving || revision < 0 || worker.isShutdown()) return;
            if (!manually && (conflict || saveFailed)) return;
            handler.removeCallbacks(autoSave);
            saveFailed = false;
            String body = input.getText().toString();
            long expected = revision;
            saving = true;
            setFeedback("저장 중…", false);
            worker.execute(() -> {
                try {
                    JSONObject result = cloud.pinnedMemo(CloudClient.data("body", body, "revision", expected));
                    runOnUiThread(() -> {
                        saving = false;
                        if (pinnedMemoEditor != this) return;
                        revision = result.optLong("revision");
                        conflict = !result.optBoolean("saved") && !body.equals(result.optString("body"));
                        if (conflict) {
                            setFeedback("다른 기기에서 메모를 수정했어요.", false);
                        } else {
                            dirty = !body.contentEquals(input.getText());
                            setFeedback(dirty ? "저장 중…" : "저장됨", false);
                            if (dirty) schedule();
                        }
                    });
                } catch (Exception error) {
                    runOnUiThread(() -> {
                        saving = false;
                        if (pinnedMemoEditor == this) {
                            saveFailed = true;
                            setFeedback("메모를 저장하지 못했어요.", false);
                        }
                    });
                }
            });
        }

        private void setFeedback(String message, boolean loadFailed) {
            feedback.setText(message);
            feedback.setVisibility(message.isEmpty() ? View.GONE : View.VISIBLE);
            retry.setVisibility(loadFailed ? View.VISIBLE : View.GONE);
            save.setText(conflict ? "내 메모 저장" : "다시 저장");
            save.setVisibility(conflict || saveFailed ? View.VISIBLE : View.GONE);
            save.setEnabled(!saving);
        }
    }

    private void settings() {
        String[] actions = {"화면 테마", "카테고리 관리", "새로고침", "앱 업데이트 확인", "로그아웃"};
        new AlertDialog.Builder(this).setTitle(account.isEmpty() ? "설정" : account)
            .setItems(actions, (dialog, item) -> {
                if (item == 0) chooseTheme();
                else if (item == 1) chooseCategory();
                else if (item == 2) load(false);
                else if (item == 3) checkUpdate(true);
                else work(() -> { cloud.signOut(); return null; }, ignored -> {
                    planner = null;
                    clearInlineEntry();
                    lastSnapshot = "";
                    selected = LocalDate.now();
                    loginScreen("");
                }, this::handleError);
            }).setNegativeButton("닫기", null).show();
    }

    private void chooseTheme() {
        String[] labels = {"라이트 모드", "다크 모드", "기기 설정"};
        String[] keys = {"light", "dark", "system"};
        var preferences = getSharedPreferences("appearance", MODE_PRIVATE);
        int current = index(keys, preferences.getString("theme", "dark"));
        new AlertDialog.Builder(this).setTitle("화면 테마")
                .setSingleChoiceItems(labels, current, (dialog, choice) -> {
                    dialog.dismiss();
                    if (choice != current) {
                        setThemePreference(keys[choice]);
                    }
                }).setNegativeButton("닫기", null).show();
    }

    private void setThemePreference(String theme) {
        getSharedPreferences("appearance", MODE_PRIVATE).edit().putString("theme", theme).apply();
        recreate();
    }

    private void chooseCategory() {
        String[] names = new String[planner.categories.size() + 1];
        for (int i = 0; i < planner.categories.size(); i++) names[i] = planner.categories.get(i).title;
        names[names.length - 1] = "새 카테고리";
        new AlertDialog.Builder(this).setTitle("카테고리 관리").setItems(names, (dialog, position) ->
            editCategory(position == names.length - 1 ? null : planner.categories.get(position)))
            .setNegativeButton("닫기", null).show();
    }

    private void editCategory(Planner.Category category) {
        LinearLayout form = dialogForm();
        EditText title = field("카테고리 이름", InputType.TYPE_CLASS_TEXT);
        if (category != null) title.setText(category.title);
        form.addView(title);
        int[] colorChoice = {category == null ? 0 : index(COLOR_KEYS, category.color)};
        addHeading(form, "색상 선택");
        LinearLayout swatches = row();
        List<Button> options = new ArrayList<>();
        for (int i = 0; i < COLOR_KEYS.length; i++) {
            final int position = i;
            Button swatch = button(i == colorChoice[0] ? "✓" : "", false);
            swatch.setContentDescription(COLOR_NAMES[i]);
            swatch.setSelected(i == colorChoice[0]);
            int fill = categoryColor(COLOR_KEYS[i]);
            double lightness = .2126 * android.graphics.Color.red(fill) + .7152 * android.graphics.Color.green(fill)
                    + .0722 * android.graphics.Color.blue(fill);
            swatch.setTextColor(lightness > 155 ? android.graphics.Color.BLACK : android.graphics.Color.WHITE);
            swatch.setBackground(shape(fill, dp(22)));
            swatch.setPadding(0, 0, 0, 0);
            swatch.setMinWidth(0);
            swatch.setMinimumWidth(0);
            swatch.setOnClickListener(view -> {
                colorChoice[0] = position;
                for (Button option : options) {
                    boolean active = option == swatch;
                    option.setSelected(active);
                    option.setText(active ? "✓" : "");
                }
            });
            LinearLayout.LayoutParams size = new LinearLayout.LayoutParams(0, dp(44), 1);
            size.setMargins(dp(3), 0, dp(3), 0);
            swatches.addView(swatch, size);
            options.add(swatch);
        }
        add(form, swatches, 8);
        String id = category == null ? UUID.randomUUID().toString() : category.id;
        AlertDialog dialog = new AlertDialog.Builder(this).setTitle(category == null ? "새 카테고리" : "카테고리 편집")
            .setView(scrollDialog(form)).setPositiveButton("저장", null).setNegativeButton("취소", null).create();
        dialog.show();
        if (category != null && planner.categories.size() > 1) {
            int current = planner.categories.indexOf(category);
            LinearLayout position = row();
            for (int offset : new int[]{-1, 1}) {
                int next = current + offset;
                Button reorder = button(offset < 0 ? "위로" : "아래로", false);
                reorder.setEnabled(next >= 0 && next < planner.categories.size());
                reorder.setOnClickListener(view -> {
                    reorderCategory(category, planner.categories.get(next), offset < 0);
                    dialog.dismiss();
                });
                position.addView(reorder);
            }
            add(form, position, 12);
            Planner.Category destination = planner.categories.get(current == 0 ? 1 : 0);
            Button remove = button("삭제", false);
            remove.setOnClickListener(view -> new AlertDialog.Builder(this)
                .setTitle("카테고리를 삭제할까요?")
                .setMessage("‘" + category.title + "’의 할 일과 고정 일정을 ‘" + destination.title + "’으로 옮겨요.")
                .setNegativeButton("취소", null)
                .setPositiveButton("삭제", (confirmation, which) -> mutate(() -> {
                    cloud.deleteCategory(category.id, destination.id);
                    return null;
                }, dialog, () -> {})).show());
            add(form, remove, 12);
        }
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(view -> {
            String name = title.getText().toString().trim();
            if (name.isEmpty() || name.codePointCount(0, name.length()) > 80) {
                title.setError("이름을 1~80자로 입력해 주세요.");
                return;
            }
            mutate("todo_change", category == null ? "add_category" : "edit_category",
                    CloudClient.data("id", id, "title", name, "color", COLOR_KEYS[colorChoice[0]]), dialog);
        });
    }

    private void load(boolean quiet) {
        work(() -> fetch(cloud.snapshot()), result -> {
            if (planner == null) plannerScreen(result);
            else apply(result, false);
        }, error -> {
            if (error instanceof CloudClient.Expired) handleError(error);
            else if (planner == null) {
                showStatus(errorMessage(error, false), true);
                if (root.getChildCount() == 2) {
                    Button retry = button("다시 불러오기", false);
                    retry.setOnClickListener(view -> load(false));
                    add(root, retry, 6);
                    Button signOut = button("로그아웃", false);
                    signOut.setOnClickListener(view -> work(() -> { cloud.signOut(); return null; },
                            ignored -> loginScreen(""), this::handleError));
                    add(root, signOut, 6);
                }
            } else if (!quiet) handleError(error);
        });
    }

    private Snapshot fetch(JSONObject data) {
        return new Snapshot(new Planner(data), data.toString(), cloud.account());
    }

    private void apply(Snapshot snapshot, boolean force) {
        account = snapshot.account;
        if (force || !snapshot.raw.equals(lastSnapshot)) {
            planner = snapshot.planner;
            lastSnapshot = snapshot.raw;
            render();
        }
        showStatus("", false);
    }

    private void mutate(String operation, String action, JSONObject payload, AlertDialog editor) {
        mutate(operation, action, payload, editor, () -> {});
    }

    private void mutate(String operation, String action, JSONObject payload, AlertDialog editor, Runnable onSaved) {
        mutate(() -> { cloud.change(operation, action, payload); return null; }, editor, onSaved);
    }

    private void mutate(Operation<Void> change, AlertDialog editor, Runnable onSaved) {
        work(() -> {
            change.run();
            try { return fetch(cloud.snapshot()); }
            catch (CloudClient.Expired error) { throw error; }
            catch (Exception ignored) { return null; }
        }, snapshot -> {
            if (editor != null) editor.dismiss();
            onSaved.run();
            if (snapshot == null) showStatus("저장했어요. 목록은 새로고침 후 확인해 주세요.", false);
            else apply(snapshot, false);
        }, error -> {
            if (error instanceof CloudClient.Expired && editor != null) editor.dismiss();
            if (editor != null && editor.isShowing()) new AlertDialog.Builder(this)
                    .setMessage(errorMessage(error, false)).setPositiveButton("확인", null).show();
            else handleError(error);
        });
    }

    private <T> void work(Operation<T> action, Consumer<T> success, Consumer<Exception> failure) {
        if (busy) return;
        busy = true;
        progress.setVisibility(View.VISIBLE);
        worker.execute(() -> {
            try {
                T value = action.run();
                runOnUiThread(() -> finishWork(() -> success.accept(value)));
            } catch (Exception error) {
                runOnUiThread(() -> finishWork(() -> failure.accept(error)));
            }
        });
    }

    private void finishWork(Runnable result) {
        if (isDestroyed() || isFinishing()) return;
        busy = false;
        progress.setVisibility(View.GONE);
        result.run();
    }

    private void handleError(Exception error) {
        if (error instanceof CloudClient.Expired) {
            planner = null;
            lastSnapshot = "";
            loginScreen("로그인이 만료됐어요. 다시 로그인해 주세요.");
        } else showStatus(errorMessage(error, false), true);
    }

    private String errorMessage(Exception error, boolean login) {
        if (error instanceof CloudClient.ServerError) {
            CloudClient.ServerError server = (CloudClient.ServerError) error;
            if (server.status == 429) return "요청이 많아요. 잠시 후 다시 시도해 주세요.";
            if (login && (server.status == 400 || server.status == 401)) return "아이디와 비밀번호를 확인해 주세요.";
            if (server.code.equals("42501")) return "관리자 승인을 받은 계정으로 로그인해 주세요.";
            if (server.code.equals("23505")) return "같은 이름의 카테고리가 있어요.";
            if (server.code.equals("TASK_POSITION_CHANGED")) return "할 일 위치가 바뀌었어요. 새로고침한 뒤 다시 옮겨 주세요.";
        }
        return login ? "로그인할 수 없어요. 인터넷 연결을 확인하고 다시 시도해 주세요." :
                "작업을 마치지 못했어요. 인터넷 연결을 확인하고 다시 시도해 주세요.";
    }

    private void showStatus(String text, boolean error) {
        if (status == null) {
            status = label("", 14, R.color.secondary, false);
            status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
            status.setPadding(0, dp(6), 0, dp(6));
            root.addView(status, 1, new LinearLayout.LayoutParams(-1, -2));
        }
        status.setTextColor(color(error ? R.color.error_text : R.color.secondary));
        status.setText(text);
        status.setVisibility(text.isEmpty() ? View.GONE : View.VISIBLE);
    }

    private Spinner picker(LinearLayout parent, String name, String[] options, int selectedItem) {
        TextView caption = label(name, 14, R.color.secondary, true);
        add(parent, caption, 12);
        Spinner spinner = new Spinner(this);
        ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, options);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinner.setAdapter(adapter);
        spinner.setSelection(selectedItem);
        spinner.setMinimumHeight(dp(48));
        spinner.setContentDescription(name);
        parent.addView(spinner, new LinearLayout.LayoutParams(-1, -2));
        return spinner;
    }

    private LinearLayout dialogForm() {
        LinearLayout form = column();
        form.setPadding(dp(24), dp(12), dp(24), dp(6));
        return form;
    }

    private ScrollView scrollDialog(LinearLayout content) {
        ScrollView dialog = new ScrollView(this);
        dialog.addView(content);
        return dialog;
    }

    private String dateLabel(LocalDate date) {
        return DATE.format(date == null ? selected : date);
    }

    private void addHeading(LinearLayout parent, String text) {
        TextView heading = label(text, 17, R.color.ink, true);
        markHeading(heading);
        add(parent, heading, 16);
    }

    private static void markHeading(View view) {
        if (Build.VERSION.SDK_INT >= 28) view.setAccessibilityHeading(true);
    }

    private LinearLayout column() {
        LinearLayout view = new LinearLayout(this);
        view.setOrientation(LinearLayout.VERTICAL);
        return view;
    }

    private LinearLayout row() {
        LinearLayout view = new LinearLayout(this);
        view.setGravity(Gravity.CENTER_VERTICAL);
        return view;
    }

    private void divider(LinearLayout parent) {
        View line = new View(this);
        line.setBackgroundColor(color(R.color.line));
        parent.addView(line, new LinearLayout.LayoutParams(-1, dp(1)));
    }

    private void add(LinearLayout parent, View view, int top) {
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.topMargin = dp(top);
        parent.addView(view, params);
    }

    private TextView label(String title, int size, int tone, boolean bold) {
        TextView label = new TextView(this);
        label.setText(title);
        label.setTextSize(size);
        label.setTextColor(color(tone));
        if (bold) label.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return label;
    }

    private EditText field(String hint, int input) {
        EditText field = new EditText(this);
        field.setTextSize(16);
        field.setSingleLine(true);
        field.setHint(hint);
        field.setInputType(input);
        field.setMinHeight(dp(48));
        return field;
    }

    private Button button(String title, boolean filled) {
        Button button = new Button(this);
        button.setAllCaps(false);
        button.setText(title);
        button.setTextSize(14);
        button.setTextColor(color(filled ? R.color.on_accent : R.color.accent));
        button.setMinimumWidth(dp(48));
        button.setMinHeight(dp(48));
        button.setPadding(dp(12), 0, dp(12), 0);
        GradientDrawable background = shape(color(filled ? R.color.accent : R.color.paper), dp(9));
        button.setBackground(new RippleDrawable(ColorStateList.valueOf(color(R.color.accent) & 0x00ffffff | 0x22000000), background, null));
        button.setStateListAnimator(null);
        return button;
    }

    private RippleDrawable selectable() {
        return new RippleDrawable(ColorStateList.valueOf(color(R.color.accent) & 0x00ffffff | 0x22000000), null, shape(0xffffffff, dp(8)));
    }

    private static GradientDrawable shape(int color, int corner) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(color);
        drawable.setCornerRadius(corner);
        return drawable;
    }

    private int color(int tone) { return getColor(tone); }

    private int dp(float units) {
        return Math.round(units * getResources().getDisplayMetrics().density);
    }

    private static int index(String[] values, String key) {
        for (int i = 0; i < values.length; i++) if (values[i].equals(key)) return i;
        return 0;
    }

    private interface Operation<T> { T run() throws Exception; }

    private static class Snapshot {
        final Planner planner;
        final String raw, account;
        Snapshot(Planner planner, String raw, String account) {
            this.planner = planner;
            this.raw = raw;
            this.account = account;
        }
    }
}

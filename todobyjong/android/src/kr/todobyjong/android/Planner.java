package kr.todobyjong.android;

import org.json.JSONArray;
import org.json.JSONObject;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

final class Planner {
    final List<Category> categories;
    final List<Task> tasks;
    final List<Routine> routines;
    final boolean taskLayoutAvailable;
    private final List<JSONObject> routineDays;

    Planner(JSONObject snapshot) {
        categories = objects(snapshot.optJSONArray("categories")).stream().map(Category::new).collect(java.util.stream.Collectors.toList());
        tasks = objects(snapshot.optJSONArray("tasks")).stream().map(Task::new).collect(java.util.stream.Collectors.toList());
        routines = objects(snapshot.optJSONArray("routines")).stream().map(Routine::new).collect(java.util.stream.Collectors.toList());
        taskLayoutAvailable = snapshot.optInt("task_layout_version") >= 1;
        routineDays = objects(snapshot.optJSONArray("routine_days"));
    }

    List<Task> tasksFor(LocalDate date, int bucket) {
        List<Task> result = new ArrayList<>();
        for (Task task : tasks) {
            if (bucket == 0 && Objects.equals(task.date, date) ||
                bucket == 1 && task.date != null && task.date.isBefore(date) && !task.done ||
                bucket == 2 && task.date == null) result.add(task);
        }
        return result;
    }

    DayProgress progressFor(LocalDate date) {
        int total = 0;
        int done = 0;
        for (Task task : tasksFor(date, 0)) {
            total++;
            if (task.done) done++;
        }
        for (Routine routine : routines) {
            String status = routineStatus(routine.id, date);
            if ("skipped".equals(status) || (status.isEmpty() && (routine.manualAdd || !routine.matches(date)))) continue;
            total++;
            if ("completed".equals(status)) done++;
        }
        return new DayProgress(total, done);
    }

    static final class DayProgress {
        final int total;
        final int done;

        DayProgress(int total, int done) {
            this.total = total;
            this.done = done;
        }

        int remaining() { return total - done; }
    }

    String routineStatus(String id, LocalDate date) {
        String key = date.toString();
        for (JSONObject entry : routineDays) {
            if (id.equals(entry.optString("routine_id")) && key.equals(entry.optString("scheduled_on"))) {
                return entry.optString("status");
            }
        }
        return "";
    }

    private static List<JSONObject> objects(JSONArray array) {
        List<JSONObject> result = new ArrayList<>();
        if (array == null) return result;
        for (int i = 0; i < array.length(); i++) {
            JSONObject item = array.optJSONObject(i);
            if (item != null) result.add(item);
        }
        return result;
    }

    private static LocalDate date(JSONObject entry, String key) {
        return entry.isNull(key) ? null : LocalDate.parse(entry.optString(key));
    }

    static class Category {
        final String id, title, color;
        Category(JSONObject entry) {
            id = entry.optString("id");
            title = entry.optString("title");
            color = entry.optString("color");
        }
    }

    static class Task {
        final String id, category, title, notes, repeat;
        final LocalDate date;
        final boolean done;
        Task(JSONObject entry) {
            id = entry.optString("id");
            category = entry.optString("category_id");
            title = entry.optString("title");
            notes = entry.optString("notes", "");
            repeat = entry.optString("repeat_rule", "never");
            date = date(entry, "due_date");
            done = entry.optBoolean("is_complete");
        }
    }

    static class Routine {
        final String id, category, title, notes, frequency, time;
        final LocalDate start, end;
        final int every, weekdays, monthDay;
        final boolean manualAdd;
        Routine(JSONObject entry) {
            id = entry.optString("id");
            category = entry.optString("category_id");
            title = entry.optString("title");
            notes = entry.optString("notes", "");
            frequency = entry.optString("frequency");
            manualAdd = entry.optBoolean("manual_add");
            time = entry.isNull("time_of_day") ? "" : entry.optString("time_of_day");
            start = date(entry, "start_on");
            end = date(entry, "end_on");
            every = Math.max(1, entry.optInt("every", 1));
            weekdays = entry.optInt("weekdays");
            monthDay = entry.optInt("month_day");
        }

        boolean matches(LocalDate day) {
            if (start == null || day.isBefore(start) || end != null && day.isAfter(end)) return false;
            switch (frequency) {
                case "daily":
                    return ChronoUnit.DAYS.between(start, day) % every == 0;
                case "weekly":
                    return ChronoUnit.WEEKS.between(monday(start), monday(day)) % every == 0 &&
                            (weekdays & 1 << (day.getDayOfWeek().getValue() - 1)) != 0;
                case "monthly":
                    return ChronoUnit.MONTHS.between(start.withDayOfMonth(1), day.withDayOfMonth(1)) % every == 0 &&
                            day.getDayOfMonth() == monthDay;
                default:
                    return false;
            }
        }
    }

    static LocalDate monday(LocalDate date) {
        return date.minusDays(date.getDayOfWeek().getValue() - 1);
    }
}

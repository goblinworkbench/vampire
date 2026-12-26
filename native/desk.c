// The platform adapter never copies window titles, command lines or account data into drawings.
#define _GNU_SOURCE
#include <glib.h>
#include <json-c/json.h>
#include <stdio.h>
#include <unistd.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <poll.h>
#include <errno.h>
#include <sys/file.h>

typedef struct {
    int pid, x, y, w, h, rank;
    unsigned long long born;
    char capture_id[48];
    char connector[100], address[32], cls[256], initial[256], exe[256];
    gboolean visible;
} Client;
static Client *windows, selected;
static int count;
static GHashTable *roots;
static int watch_fd = -1;
static char binding[64], token[96];
static GString *events;

// No shell. Every IPC argument is constant or constructed from local integers and checked addresses.
static char *ipc(const char *verb, const char *arg) {
    char *args[] = {"/usr/bin/hyprctl", (char *)verb, (char *)arg, NULL}, *out = NULL;
    int result;
    if (!g_spawn_sync(NULL, args, NULL, G_SPAWN_STDERR_TO_DEV_NULL, NULL, NULL, &out, NULL, &result, NULL) ||
        result) {
        g_free(out);
        return NULL;
    }
    return out;
}
static json_object *readlist(const char *verb) {
    g_autofree char *s = ipc("-j", verb);
    json_object *j = s ? json_tokener_parse(s) : NULL;
    if (!json_object_is_type(j, json_type_array)) {
        json_object_put(j);
        return NULL;
    }
    return j;
}
#define FIELD(o, k) json_object_object_get(o, k)
#define NUM(o, k) json_object_get_int(FIELD(o, k))
#define AT(o, k, i) json_object_get_int(json_object_array_get_idx(FIELD(o, k), i))
static const char *word(json_object *o, const char *k) {
    const char *v = json_object_get_string(FIELD(o, k));
    return v ? v : "";
}
static int stat_pid(int pid, unsigned long long *born) {
    char path[80], buf[4096];
    snprintf(path, sizeof path, "/proc/%d/stat", pid);
    FILE *f = fopen(path, "re");
    if (!f)
        return 0;
    char *ok = fgets(buf, sizeof buf, f);
    fclose(f);
    char *p = ok ? strrchr(buf, ')') : NULL;
    if (!p || strlen(p) < 5)
        return 0;
    p += 4; // skip command and state, now at field 4
    int parent = atoi(p);
    for (int n = 4; n < 22; n++) {
        p = strchr(p, ' ');
        if (!p)
            return 0;
        p++;
    }
    *born = strtoull(p, NULL, 10);
    return parent;
}
static Client extract(json_object *o, json_object *monitors) {
    Client c = {
        .pid = NUM(o, "pid"), .rank = NUM(o, "focusHistoryID"), .w = AT(o, "size", 0), .h = AT(o, "size", 1)};
    if (c.pid <= 1)
        return c;
    const char *a = word(o, "address");
    if (!g_str_has_prefix(a, "0x") || !a[2] || strlen(a) >= sizeof c.address ||
        strspn(a + 2, "0123456789abcdefABCDEF") != strlen(a + 2))
        return c;
    g_strlcpy(c.address, a, sizeof c.address);
    const char *id = word(o, "stableId");
    if (*id && strlen(id) < sizeof c.capture_id && strspn(id, "0123456789abcdefABCDEF-") == strlen(id))
        g_strlcpy(c.capture_id, id, sizeof c.capture_id);
    g_strlcpy(c.cls, word(o, "class"), sizeof c.cls);
    g_strlcpy(c.initial, word(o, "initialClass"), sizeof c.initial);
    char p[64];
    snprintf(p, sizeof p, "/proc/%d/exe", c.pid);
    g_autofree char *file = g_file_read_link(p, NULL);
    if (!file || !stat_pid(c.pid, &c.born))
        return c;
    g_strlcpy(c.exe, strrchr(file, '/') ? strrchr(file, '/') + 1 : file, sizeof c.exe);
    // Hidden windows can contribute to their app but cannot be selected for a visit.
    if (c.w < 160 || c.h < 90 || !NUM(o, "mapped") || NUM(o, "hidden"))
        return c;
    for (size_t m = 0; m < json_object_array_length(monitors); m++) {
        json_object *mon = json_object_array_get_idx(monitors, m);
        if (NUM(mon, "id") != NUM(o, "monitor"))
            continue;
        int special = NUM(FIELD(mon, "specialWorkspace"), "id");
        int workspace = special ? special : NUM(FIELD(mon, "activeWorkspace"), "id");
        if (!NUM(o, "pinned") && NUM(FIELD(o, "workspace"), "id") != workspace)
            continue;
        g_strlcpy(c.connector, word(mon, "name"), sizeof c.connector);
        c.x = AT(o, "at", 0) - NUM(mon, "x");
        c.y = AT(o, "at", 1) - NUM(mon, "y");
        c.visible = c.connector[0] != 0;
    }
    return c;
}
static guint64 pss(int pid) {
    char path[80], buf[256];
    snprintf(path, sizeof path, "/proc/%d/smaps_rollup", pid);
    FILE *f = fopen(path, "re");
    if (!f)
        return 0;
    guint64 amount = 0;
    while (fgets(buf, sizeof buf, f))
        if (!strncmp(buf, "Pss:", 4)) {
            amount = g_ascii_strtoull(buf + 4, NULL, 10);
            break;
        }
    fclose(f);
    return amount;
}
typedef struct {
    int parent;
    guint64 total;
    gboolean top;
} Proc;
static Proc *lookup(int id) { return g_hash_table_lookup(roots, GINT_TO_POINTER(id)); }
static void census(void) {
    roots = g_hash_table_new_full(g_direct_hash, g_direct_equal, NULL, g_free);
    GDir *dir = g_dir_open("/proc", 0, NULL);
    if (!dir)
        return;
    const char *name;
    while ((name = g_dir_read_name(dir))) {
        int pid = atoi(name);
        if (pid <= 1)
            continue;
        unsigned long long born;
        Proc *p = g_new0(Proc, 1);
        p->parent = stat_pid(pid, &born);
        g_hash_table_insert(roots, GINT_TO_POINTER(pid), p);
    }
    g_dir_close(dir);
    // Every PID belongs to at most one client root. A denied child window is also a boundary.
    for (int i = 0; i < count; i++) {
        Proc *p = lookup(windows[i].pid);
        if (p)
            p->top = TRUE;
    }
    GHashTableIter it;
    g_hash_table_iter_init(&it, roots);
    gpointer key, val;
    while (g_hash_table_iter_next(&it, &key, &val)) {
        Proc *p = val;
        for (int depth = 0; p && !p->top && depth < 128; depth++)
            p = lookup(p->parent);
        if (p && p->top)
            p->total += pss(GPOINTER_TO_INT(key));
    }
}
// Check the compositor before the one-shot watcher can go to sleep.
int night_available(void) {
    if (!getenv("HYPRLAND_INSTANCE_SIGNATURE") || !getenv("WAYLAND_DISPLAY") || !getenv("XDG_RUNTIME_DIR"))
        return 0;
    json_object *monitors = readlist("monitors");
    int ready = monitors && json_object_array_length(monitors) > 0;
    json_object_put(monitors);
    return ready;
}
int night_scan(void) {
    if (!getenv("HYPRLAND_INSTANCE_SIGNATURE") || !getenv("WAYLAND_DISPLAY") || !getenv("XDG_RUNTIME_DIR"))
        return 0;
    json_object *list = readlist("clients"), *mon = readlist("monitors");
    if (list && mon) {
        count = json_object_array_length(list);
        windows = g_new0(Client, count);
        for (int i = 0; i < count; i++)
            windows[i] = extract(json_object_array_get_idx(list, i), mon);
        census();
    }
    json_object_put(list);
    json_object_put(mon);
    return count;
}
static gboolean in_list(const char *v, const char *options) {
    if (!v[0] || strchr(v, '|'))
        return FALSE;
    g_autofree char *needle = g_strdup_printf("|%s|", v);
    g_autofree char *low = g_ascii_strdown(needle, -1);
    return strstr(options, low) != NULL;
}
int night_match(int i, const char *classes, const char *exes) {
    Client c = windows[i];
    return in_list(c.cls, classes) && in_list(c.initial, classes) && in_list(c.exe, exes);
}
int night_pid(int i) { return windows[i].pid; }
int night_rank(int i) { return !windows[i].visible ? -1 : windows[i].rank < 0 ? 100000 : windows[i].rank; }
guint64 night_pss(int i) {
    Proc *p = lookup(windows[i].pid);
    return p ? p->total : 0;
}
void night_select(int i) {
    selected = windows[i];
    g_free(windows);
    g_hash_table_destroy(roots);
}
const char *night_connector(void) { return selected.connector; }
typedef struct {
    double x, y, w, h, sw, sh;
} Frame;
Frame night_bounds(void) { return (Frame){selected.x, selected.y, selected.w, selected.h, 0, 0}; }

// This binding exists for one visit. A compositor-side timeout also clears it after a crash.
static void unbind(void) {
    if (!*binding)
        return;
    g_autofree char *code = g_strdup_printf("if %s then %s:unbind() %s=nil end", binding, binding, binding);
    g_free(ipc("eval", code));
    binding[0] = 0;
}
int night_listen(void) {
    struct sockaddr_un a = {.sun_family = AF_UNIX};
    const char *rt = g_getenv("XDG_RUNTIME_DIR"), *sig = g_getenv("HYPRLAND_INSTANCE_SIGNATURE");
    if (g_snprintf(a.sun_path, sizeof a.sun_path, "%s/hypr/%s/.socket2.sock", rt, sig) >=
        (int)sizeof a.sun_path)
        return 0;
    watch_fd = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0);
    if (watch_fd < 0 || connect(watch_fd, (void *)&a, sizeof a))
        return 0;
    events = g_string_new(NULL);
    g_snprintf(binding, sizeof binding, "vampire_%d_%u", getpid(), g_random_int());
    g_snprintf(token, sizeof token, "custom>>%s\n", binding);
    g_autofree char *code = g_strdup_printf(
        "%s=hl.bind('Escape',hl.dsp.event('%s'),{non_consuming=true}) "
        "hl.timer(function() if %s then %s:unbind() %s=nil end end,{timeout=16000,type='oneshot'})",
        binding, binding, binding, binding, binding);
    atexit(unbind);
    g_autofree char *r = ipc("eval", code);
    return r && g_str_has_prefix(r, "ok");
}
int night_cancelled(void) {
    char buf[2048];
    ssize_t n;
    while ((n = recv(watch_fd, buf, sizeof buf, MSG_DONTWAIT)) > 0) {
        g_string_append_len(events, buf, n);
        if (strstr(events->str, token) || strstr(events->str, "configreloaded>>") ||
            strstr(events->str, "monitorremoved>>"))
            return 1;
        if (events->len > 2048)
            g_string_erase(events, 0, events->len - 256);
    }
    return !n || (errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR);
}
int night_valid(int request_close) {
    json_object *list = readlist("clients"), *mon = readlist("monitors");
    int same = 0;
    if (list && mon)
        for (size_t i = 0; i < json_object_array_length(list); i++) {
            json_object *o = json_object_array_get_idx(list, i);
            if (strcmp(word(o, "address"), selected.address))
                continue;
            Client c = extract(o, mon);
            same = c.visible && !strcmp(c.capture_id, selected.capture_id) && c.pid == selected.pid &&
                   c.born == selected.born && !strcmp(c.cls, selected.cls) &&
                   !strcmp(c.initial, selected.initial) && !strcmp(c.exe, selected.exe) &&
                   !strcmp(c.connector, selected.connector) && c.x == selected.x && c.y == selected.y &&
                   c.w == selected.w && c.h == selected.h;
        }
    json_object_put(list);
    json_object_put(mon);
    if (!same || night_cancelled())
        return 0;
    if (request_close) {
        g_autofree char *code =
            g_strdup_printf("local a='address:%s' local w=hl.get_window(a) if w and w.pid==%d then "
                            "hl.dispatch(hl.dsp.window.close({window=a})) end",
                            selected.address, selected.pid);
        g_autofree char *r = ipc("eval", code);
        return r && g_str_has_prefix(r, "ok");
    }
    return 1;
}
int night_pressure(void) {
    int fd = open("/proc/pressure/memory", O_RDWR | O_CLOEXEC);
    if (fd < 0)
        return 0;
    // The kernel expects the final NUL in this write. Unprivileged windows use whole 2 s units.
    const char trigger[] = "some 200000 2000000";
    struct pollfd p = {fd, POLLPRI, 0};
    int ok =
        write(fd, trigger, sizeof trigger) == sizeof trigger && poll(&p, 1, -1) > 0 && (p.revents & POLLPRI);
    close(fd);
    return ok;
}

// A failed query is not proof that the client closed.
int night_gone(void) {
    json_object *list = readlist("clients");
    if (!list)
        return 0;
    int absent = 1;
    for (size_t i = 0; i < json_object_array_length(list); i++) {
        json_object *o = json_object_array_get_idx(list, i);
        if (!strcmp(word(o, "address"), selected.address))
            absent = 0;
    }
    json_object_put(list);
    return absent;
}
const char *night_id(void) { return selected.capture_id; }

// Keep notices with the standalone release even when the ELF is stripped.
__attribute__((used, retain)) static const unsigned char notices[] = {
#embed "NOTICE"
    , 0
};

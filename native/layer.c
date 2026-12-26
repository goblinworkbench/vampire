// Layer-shell / GTK adapter. All timing, blocking, poses and drawing are in Blood.
#include <gtk4-layer-shell.h>
#include <math.h>
#include <sys/file.h>
#include <fcntl.h>
extern cairo_t *pen;
extern const char *night_connector(void);
extern cairo_surface_t *night_finish(void);
extern int night_listen(void), night_cancelled(void);

static GtkWidget *window, *stage;
static cairo_surface_t *screen;
static cairo_region_t *previous;
static int ready, hit, finished;
static gint64 start;
static double scale;
static int fixed_width, fixed_height;
static void input(cairo_region_t *mask) {
    if (!previous || !cairo_region_equal(previous, mask)) {
        GdkSurface *s = gtk_native_get_surface(GTK_NATIVE(window));
        gdk_surface_set_input_region(s, mask);
        if (previous)
            cairo_region_destroy(previous);
        previous = cairo_region_reference(mask);
    }
    cairo_region_destroy(mask);
}
static void draw(GtkDrawingArea *a, cairo_t *cr, int w, int h, gpointer data) {
    if (screen) {
        cairo_set_source_surface(cr, screen, 0, 0);
        cairo_paint(cr);
    }
}
static gboolean tick(GtkWidget *a, GdkFrameClock *clock, gpointer data) {
    ready = 1;
    return G_SOURCE_CONTINUE;
}
static void pressed(GtkGestureClick *g, int n, double x, double y, gpointer data) {
    if (previous && cairo_region_contains_point(previous, x, y))
        hit = 1;
}
static gboolean closed(GtkWindow *w, gpointer d) {
    finished = 1;
    return TRUE;
}
static gboolean heartbeat(gpointer data) { return G_SOURCE_CONTINUE; }
static void realize(GtkWidget *w, gpointer data) { input(cairo_region_create()); }
int night_open(void) {
    g_autofree char *lock = g_build_filename(g_get_user_runtime_dir(), "vampire.lock", NULL);
    int fd = open(lock, O_CREAT | O_CLOEXEC | O_NOFOLLOW | O_RDWR, 0600);
    if (fd < 0 || flock(fd, LOCK_EX | LOCK_NB))
        return 0;
    g_setenv("GDK_BACKEND", "wayland", TRUE);
    g_setenv("GSK_RENDERER", "cairo", TRUE);
    if (!gtk_init_check() || !gtk_layer_is_supported())
        return 0;
    GdkDisplay *display = gdk_display_get_default();
    GListModel *outputs = gdk_display_get_monitors(display);
    GdkMonitor *monitor = NULL;
    for (guint i = 0; i < g_list_model_get_n_items(outputs); i++) {
        monitor = g_list_model_get_item(outputs, i);
        if (!g_strcmp0(gdk_monitor_get_connector(monitor), night_connector()))
            break;
        g_clear_object(&monitor);
    }
    if (!monitor || !night_listen())
        return 0;
    window = gtk_window_new();
    GtkWindow *win = GTK_WINDOW(window);
    gtk_layer_init_for_window(win);
    gtk_layer_set_namespace(win, "vampire");
    gtk_layer_set_layer(win, GTK_LAYER_SHELL_LAYER_OVERLAY);
    gtk_layer_set_monitor(win, monitor);
    gtk_layer_set_keyboard_mode(win, GTK_LAYER_SHELL_KEYBOARD_MODE_NONE);
    gtk_layer_set_exclusive_zone(win, -1);
    for (int side = 0; side < 4; side++)
        gtk_layer_set_anchor(win, side, TRUE);
    gtk_window_set_decorated(win, FALSE);
    GtkCssProvider *css = gtk_css_provider_new();
    gtk_css_provider_load_from_string(css, "window {background: transparent; box-shadow:none; border:none;}");
    gtk_style_context_add_provider_for_display(display, GTK_STYLE_PROVIDER(css),
                                               GTK_STYLE_PROVIDER_PRIORITY_USER);
    stage = gtk_drawing_area_new();
    gtk_drawing_area_set_draw_func(GTK_DRAWING_AREA(stage), draw, NULL, NULL);
    gtk_window_set_child(win, stage);
    g_signal_connect(window, "realize", G_CALLBACK(realize), NULL);
    g_signal_connect(window, "close-request", G_CALLBACK(closed), NULL);
    GtkGesture *click = gtk_gesture_click_new();
    gtk_gesture_single_set_button(GTK_GESTURE_SINGLE(click), 1);
    g_signal_connect(click, "pressed", G_CALLBACK(pressed), NULL);
    gtk_widget_add_controller(stage, GTK_EVENT_CONTROLLER(click));
    gtk_widget_add_tick_callback(stage, tick, NULL, NULL);
    gtk_widget_set_visible(window, TRUE);
    g_timeout_add(40, heartbeat, NULL);
    gint64 limit = g_get_monotonic_time() + 1500000;
    while (gtk_widget_get_width(stage) < 1 && !finished && g_get_monotonic_time() < limit)
        g_main_context_iteration(NULL, TRUE);
    int w = gtk_widget_get_width(stage), h = gtk_widget_get_height(stage);
    if (w < 200 || h < 200 || finished)
        return 0;
    fixed_width = w;
    fixed_height = h;
    scale = CLAMP(gdk_monitor_get_scale(monitor), 1., 3.);
    screen = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, ceil(w * scale), ceil(h * scale));
    cairo_surface_set_device_scale(screen, scale, scale);
    return cairo_surface_status(screen) == CAIRO_STATUS_SUCCESS;
}
void night_cursor(void) {
    cairo_surface_t *s = night_finish();
    cairo_surface_flush(s);
    int w = cairo_image_surface_get_width(s), h = cairo_image_surface_get_height(s);
    GBytes *b = g_bytes_new(cairo_image_surface_get_data(s), w * h * 4);
    GdkTexture *t = gdk_memory_texture_new(w, h, GDK_MEMORY_DEFAULT, b, w * 4);
    GdkCursor *c = gdk_cursor_new_from_texture(t, 4, 4, NULL);
    gtk_widget_set_cursor(stage, c);
    g_object_unref(c);
    g_object_unref(t);
    g_bytes_unref(b);
    cairo_surface_destroy(s);
}
double night_width(void) { return gtk_widget_get_width(stage); }
double night_height(void) { return gtk_widget_get_height(stage); }
int night_hit(void) { return hit; }
double night_next(void) {
    if (!start)
        start = g_get_monotonic_time();
    while (!ready) {
        g_main_context_iteration(NULL, TRUE);
        if (finished || night_cancelled() || g_get_monotonic_time() - start > 14000000)
            return -1;
    }
    ready = 0;
    if (night_cancelled() || fixed_width != night_width() || fixed_height != night_height())
        return -1;
    pen = cairo_create(screen);
    cairo_set_operator(pen, CAIRO_OPERATOR_CLEAR);
    cairo_paint(pen);
    cairo_set_operator(pen, CAIRO_OPERATOR_OVER);
    return (g_get_monotonic_time() - start) / 1e6;
}
// Capture the inked silhouette before the countdown, pale wash or certificate is painted.
void night_mask(double x, double y, double r) {
    cairo_region_t *mask = cairo_region_create();
    if (r > 0) {
        cairo_surface_flush(screen);
        unsigned char *data = cairo_image_surface_get_data(screen);
        int stride = cairo_image_surface_get_stride(screen);
        int x0 = MAX(0, (int)(x - r)), x1 = MIN((int)night_width(), (int)ceil(x + r));
        int y0 = MAX(0, (int)(y - r)), y1 = MIN((int)night_height(), (int)ceil(y + r));
        for (int j = y0; j < y1; j++) {
            unsigned *row = (unsigned *)(data + (int)((j + .5) * scale) * stride);
            int begin = -1;
            for (int i = x0; i <= x1; i++) {
                int solid = i < x1 && (row[(int)((i + .5) * scale)] >> 24) >= 96;
                if (solid && begin < 0)
                    begin = i;
                if (!solid && begin >= 0) {
                    cairo_rectangle_int_t rect = {begin, j, i - begin, 1};
                    cairo_region_union_rectangle(mask, &rect);
                    begin = -1;
                }
            }
        }
    }
    input(mask);
}
void night_present(void) {
    cairo_destroy(pen);
    pen = NULL;
    gtk_widget_queue_draw(stage);
}

void night_hide(void) {
    gtk_widget_set_visible(window, FALSE);
    gdk_display_sync(gtk_widget_get_display(window));
}

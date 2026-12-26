#include <cairo.h>
#include <math.h>
#include <stdlib.h>
#include <stdio.h>
cairo_t *pen;
static cairo_surface_t *page;
void night_page(int w, int h) {
    page = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, w, h);
    pen = cairo_create(page);
}
void night_save(const char *file) {
    if (cairo_surface_write_to_png(page, file))
        perror("png");
    cairo_destroy(pen);
    cairo_surface_destroy(page);
}
void night_push(double x, double y, double sx, double sy, double a) {
    cairo_save(pen);
    cairo_translate(pen, x, y);
    cairo_rotate(pen, a);
    cairo_scale(pen, sx, sy);
}
void night_pop(void) { cairo_restore(pen); }
static void color(unsigned c) {
    cairo_set_source_rgba(pen, (c >> 24) / 255., ((c >> 16) & 255) / 255., ((c >> 8) & 255) / 255.,
                          (c & 255) / 255.);
}
void night_dot(double x, double y, double rx, double ry, unsigned c) {
    if (rx <= 0 || ry <= 0)
        return;
    night_push(x, y, rx, ry, 0);
    cairo_arc(pen, 0, 0, 1, 0, 2 * M_PI);
    color(c);
    cairo_fill(pen);
    night_pop();
}
// Tiny absolute path vocabulary for the ink drawings. Coordinates are trusted literals.
void night_path(const char *d, unsigned fill, unsigned stroke, double width) {
    while (*d) {
        char op = *d++;
        int n = op == 'C' ? 6 : op == 'Q' ? 4 : op == 'L' || op == 'M' ? 2 : 0;
        double v[6], x, y;
        for (int i = 0; i < n; i++) {
            char *end;
            v[i] = strtod(d, &end);
            d = end;
        }
        switch (op) {
        case 'M':
            cairo_move_to(pen, v[0], v[1]);
            break;
        case 'L':
            cairo_line_to(pen, v[0], v[1]);
            break;
        case 'Q':
            cairo_get_current_point(pen, &x, &y);
            cairo_curve_to(pen, (x + 2 * v[0]) / 3, (y + 2 * v[1]) / 3, (v[2] + 2 * v[0]) / 3,
                           (v[3] + 2 * v[1]) / 3, v[2], v[3]);
            break;
        case 'C':
            cairo_curve_to(pen, v[0], v[1], v[2], v[3], v[4], v[5]);
            break;
        case 'Z':
            cairo_close_path(pen);
            break;
        }
    }
    if (fill) {
        color(fill);
        cairo_fill_preserve(pen);
    }
    if (stroke && width) {
        color(stroke);
        cairo_set_line_width(pen, width);
        cairo_set_line_join(pen, CAIRO_LINE_JOIN_ROUND);
        cairo_set_line_cap(pen, CAIRO_LINE_CAP_ROUND);
        cairo_stroke(pen);
    }
    cairo_new_path(pen);
}
void night_label(double x, double y, double size, int font, unsigned c, const char *txt) {
    cairo_select_font_face(pen,
                           font == 1   ? "Liberation Serif"
                           : font == 2 ? "Liberation Mono"
                                       : "Liberation Sans",
                           font == 3 ? CAIRO_FONT_SLANT_ITALIC : CAIRO_FONT_SLANT_NORMAL,
                           font == 3 ? CAIRO_FONT_WEIGHT_NORMAL : CAIRO_FONT_WEIGHT_BOLD);
    color(c);
    cairo_set_font_size(pen, size);
    cairo_move_to(pen, x, y);
    cairo_show_text(pen, txt);
}
#include <glib.h>
#include <glib/gstdio.h>
#include <unistd.h>
#include <fcntl.h>
static cairo_surface_t *certificate;
static char bill[48], badge[112], headline[80];
void night_details(const char *name, guint64 kib) {
    if (kib >= 976563)
        g_snprintf(bill, sizeof bill, "%.1f GB", kib * 1024. / 1e9);
    else
        g_snprintf(bill, sizeof bill, "%.0f MB", kib * 1024. / 1e6);
    g_snprintf(badge, sizeof badge, "%s   %s", name, bill);
    g_snprintf(headline, sizeof headline, "%s.", name);
    puts(badge);
    fflush(stdout);
}
void night_center(double x, double y, double size, int font, unsigned c, const char *txt) {
    if (!strcmp(txt, "@bill"))
        txt = bill;
    if (!strcmp(txt, "@badge"))
        txt = badge;
    if (!strcmp(txt, "@name"))
        txt = headline;
    night_label(-10000, -10000, size, font, c, "");
    cairo_text_extents_t e;
    cairo_text_extents(pen, txt, &e);
    cairo_move_to(pen, x - e.width / 2 - e.x_bearing, y);
    cairo_show_text(pen, txt);
}
void night_box(double x, double y, double w, double h, double r, unsigned c) {
    if (w <= 0 || h <= 0)
        return;
    r = fmin(r, fmin(w, h) * .5);
    cairo_new_sub_path(pen);
    cairo_arc(pen, x + w - r, y + r, r, -M_PI_2, 0);
    cairo_arc(pen, x + w - r, y + h - r, r, 0, M_PI_2);
    cairo_arc(pen, x + r, y + h - r, r, M_PI_2, M_PI);
    cairo_arc(pen, x + r, y + r, r, M_PI, M_PI * 1.5);
    cairo_close_path(pen);
    color(c);
    cairo_fill(pen);
}
cairo_surface_t *night_finish(void) {
    cairo_destroy(pen);
    pen = NULL;
    return page;
}
void night_seal(void) { certificate = night_finish(); }
void night_drop(double x, double y, double s, double a) {
    night_push(x, y, s, s, a);
    night_box(-592, -357, 1200, 750, 12, 0x130d2966);
    cairo_set_source_surface(pen, certificate, -600, -375);
    cairo_paint(pen);
    night_pop();
}
static cairo_status_t stream(void *data, const unsigned char *buf, unsigned n) {
    return fwrite(buf, 1, n, data) == n ? CAIRO_STATUS_SUCCESS : CAIRO_STATUS_WRITE_ERROR;
}
int night_publish(void) {
    const char *dir = g_get_user_special_dir(G_USER_DIRECTORY_PICTURES);
    g_autofree char *path =
        g_build_filename(dir ? dir : g_get_home_dir(), dir ? "Vampire" : "Pictures/Vampire", NULL);
    if (g_mkdir_with_parents(path, 0700))
        return 0;
    g_autofree char *file = g_build_filename(path, "vampire-XXXXXX.png", NULL);
    int fd = mkstemps(file, 4);
    if (fd < 0)
        return 0;
    FILE *out = fdopen(fd, "wb");
    if (!out) {
        close(fd);
        return 0;
    }
    cairo_status_t status = cairo_surface_write_to_png_stream(certificate, stream, out);
    int ok = !fclose(out) && status == CAIRO_STATUS_SUCCESS;
    if (ok)
        printf("Filed %s in Pictures/Vampire\n", strrchr(file, '/') + 1);
    return ok;
}
int night_lot(int n) { return g_random_int_range(0, n); }

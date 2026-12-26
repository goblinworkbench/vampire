// The folded paper is a single window texture. No screen fallback and no files.
// Never let the certificate renderer touch the texture.
#include <cairo.h>
#include <gio/gio.h>
#include <math.h>
#include <string.h>
extern cairo_t *pen;
extern const char *night_id(void);
static cairo_surface_t *texture;
typedef struct {
    const unsigned char *p;
    size_t left;
} Reader;
static cairo_status_t read_png(void *data, unsigned char *dst, unsigned int n) {
    Reader *r = data;
    if (n > r->left)
        return CAIRO_STATUS_READ_ERROR;
    memcpy(dst, r->p, n);
    r->left -= n;
    r->p += n;
    return CAIRO_STATUS_SUCCESS;
}
void night_forget(void) {
    if (texture) {
        cairo_surface_destroy(texture);
        texture = NULL;
    }
}
void night_grab(void) {
    night_forget();
    const char *id = night_id();
    if (!id[0])
        return;
    g_autoptr(GSubprocess) p =
        g_subprocess_new(G_SUBPROCESS_FLAGS_STDOUT_PIPE | G_SUBPROCESS_FLAGS_STDERR_SILENCE, NULL,
                         "/usr/bin/timeout", ".4", "/usr/bin/grim", "-T", id, "-l", "1", "-", NULL);
    g_autoptr(GBytes) bytes = NULL;
    if (!p || !g_subprocess_communicate(p, NULL, NULL, &bytes, NULL, NULL) || !g_subprocess_get_successful(p))
        return;
    Reader r;
    r.p = g_bytes_get_data(bytes, &r.left);
    texture = cairo_image_surface_create_from_png_stream(read_png, &r);
    if (cairo_surface_status(texture) != CAIRO_STATUS_SUCCESS)
        night_forget();
}
void night_strip(double top, double bottom, double x, double y, double w, double end, double shadow) {
    y = round(y);
    end = round(end);
    if (end <= y || w < 1)
        return;
    cairo_save(pen);
    cairo_set_antialias(pen, CAIRO_ANTIALIAS_NONE);
    cairo_rectangle(pen, x, y, w, end - y);
    cairo_clip(pen);
    if (texture) {
        double iw = cairo_image_surface_get_width(texture), ih = cairo_image_surface_get_height(texture);
        cairo_translate(pen, x, y);
        cairo_scale(pen, w / iw, (end - y) / (ih * (bottom - top)));
        cairo_set_source_surface(pen, texture, 0, -top * ih);
        cairo_pattern_set_filter(cairo_get_source(pen), CAIRO_FILTER_BILINEAR);
        cairo_pattern_set_extend(cairo_get_source(pen), CAIRO_EXTEND_PAD);
        cairo_paint(pen);
    } else {
        cairo_set_source_rgb(pen, .95, .90, .81);
        cairo_paint(pen);
    }
    if (shadow > 0)
        cairo_set_source_rgba(pen, .11, .06, .17, shadow);
    else
        cairo_set_source_rgba(pen, 1.0, .98, .91, -shadow);
    cairo_paint(pen);
    cairo_restore(pen);
}

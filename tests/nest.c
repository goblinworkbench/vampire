// Lets Hyprland 0.57 run nested inside sway 1.12 (oma-use bg), which offers an older xdg_wm_base.
// gcc -shared -fPIC -o shim.so nest-hyprland-shim.c -lwayland-client -ldl
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdarg.h>
#include <stdint.h>
#include <string.h>
struct wl_interface{const char*name;int version;int mc;const void*m;int ec;const void*e;};
union wl_argument{int32_t i;uint32_t u;int32_t f;const char*s;void*o;uint32_t n;void*a;int32_t h;};
extern void*wl_proxy_marshal_array_flags(void*,uint32_t,const struct wl_interface*,uint32_t,uint32_t,union wl_argument*);
extern const char*wl_proxy_get_class(void*);
struct wl_message{const char*name;const char*sig;const struct wl_interface**t;};
struct wl_object_i{const struct wl_interface*iface;};
void*wl_proxy_marshal_flags(void*p,uint32_t op,const struct wl_interface*in,uint32_t v,uint32_t fl,...){
  const struct wl_interface*pi=((struct wl_object_i*)p)->iface; const char*s=((const struct wl_message*)pi->m)[op].sig;
  union wl_argument a[20]; int n=0; va_list ap; va_start(ap,fl);
  for(;*s;s++){ if(*s=='?'||(*s>='0'&&*s<='9'))continue; switch(*s){case'i':a[n++].i=va_arg(ap,int32_t);break;case'u':a[n++].u=va_arg(ap,uint32_t);break;case'f':a[n++].f=va_arg(ap,int32_t);break;case's':a[n++].s=va_arg(ap,const char*);break;case'o':a[n++].o=va_arg(ap,void*);break;case'n':a[n++].o=va_arg(ap,void*);break;case'a':a[n++].a=va_arg(ap,void*);break;case'h':a[n++].h=va_arg(ap,int32_t);break;}}
  va_end(ap);
  if(!strcmp(pi->name,"wl_registry")&&in&&!strcmp(in->name,"xdg_wm_base")&&v>5){v=5;a[2].u=5;}
  return wl_proxy_marshal_array_flags(p,op,in,v,fl,a);
}

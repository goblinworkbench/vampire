hl.monitor({ output="", mode="1920x1080@60", position="0x0", scale=1 })
hl.monitor({ output="HEADLESS-1", mode="1600x1000@60", position="1920x0", scale=1.25 })
hl.config({
    misc={ disable_hyprland_logo=true, disable_splash_rendering=true, background_color="rgb(47345e)" },
    general={ border_size=0, gaps_out=0, gaps_in=0 },
    decoration={ rounding=16, blur={ enabled=false }, shadow={ enabled=true, range=32, render_power=3 } },
    animations={ enabled=false }, xwayland={ enabled=false }
})
hl.window_rule({name="meal",match={class=".*[Cc]hromium.*"},float=true,size="824 582",move="548 264"})

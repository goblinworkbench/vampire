hl.monitor({ output="",mode="1920x1080@60",position="0x0",scale=1 })
hl.monitor({ output="HEADLESS-1",mode="1600x1000@60",position="1920x0",scale=1.25 })
hl.config({
    misc={disable_hyprland_logo=true,disable_splash_rendering=true,background_color="rgb(0c1219)"},
    general={gaps_in=8,gaps_out=16,border_size=3,col={active_border="rgba(f2ae63f2)",inactive_border="rgba(283544ff)"}},
    decoration={rounding=10,blur={enabled=false},shadow={enabled=true,range=20,render_power=3}},
    animations={enabled=false},xwayland={enabled=false}
})
local function tile(id,class,x,y,w,h)
    hl.window_rule({name=id,match={class=class},float=true,size=w.." "..h,move=x.." "..y})
end
tile("editor","shift-editor",19,19,499,1007)
tile("ram","shift-ram",540,19,840,96)
tile("support","shift-support",540,137,840,363)
tile("terminal","shift-agents",540,522,840,153)
tile("agents","shift-vitals",1402,322,499,704)
tile("movie","shift-film",1402,19,499,281)
tile("meal",".*[Cc]hromium.*",540,697,840,329)
hl.curve("back", { type="bezier",points={{0.22,1.38},{0.33,1}} })
hl.animation({leaf="windowsMove",enabled=true,speed=4.2,bezier="back"})
function relayout(wide)
    local function rect(id,x,y,w,h)
        local win=hl.get_window("class:^shift-"..id.."$")
        if not win then return end
        hl.dispatch(hl.dsp.window.resize({x=w,y=h,relative=false,window=win}))
        hl.dispatch(hl.dsp.window.move({x=x,y=y,relative=false,window=win}))
    end
    if wide then
        rect("editor",19,19,619,1007)
        rect("agents",660,522,720,504)
        rect("support",660,137,720,363)
        rect("ram",660,19,720,96)
    else
        rect("editor",19,19,499,1007)
        rect("agents",540,522,840,153)
        rect("support",540,137,840,363)
        rect("ram",540,19,840,96)
    end
end

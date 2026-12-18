"""Interactive, resizable Pygame UI. All values are produced by the live algorithms."""
import math
import pygame as pg
from simulation.robot import Simulator

W,H=1440,900
BG=(12,19,34); PANEL=(23,34,53); LINE=(51,68,95)
WHITE=(235,242,252); MUTED=(155,173,195); CYAN=(81,215,236)
COLORS={"unknown":(42,53,72),"queue":(117,89,26),"consistent":(22,93,78),"changed":(166,79,25),"processed":(31,92,173),"blocked":(130,37,52)}
PURPLE=(180,144,255); PATH=(49,226,187)
def fmt(x): return "∞" if math.isinf(x) else str(int(x))
def kfmt(k): return "["+", ".join(map(fmt,k))+"]"

class App:
    def __init__(self):
        pg.init(); pg.font.init()
        self.screen=pg.display.set_mode((min(W,pg.display.Info().current_w),min(H,pg.display.Info().current_h)),pg.RESIZABLE)
        pg.display.set_caption("Dynamic Path Planning | Nhóm 1")
        self.canvas=pg.Surface((W,H))
        fam=pg.font.match_font("segoeui") or pg.font.match_font("dejavusans")
        self.fonts={(s,b):pg.font.Font(fam,s) for s in (14,15,16,17,18,19,20,22,24,27,32,35) for b in (False,True)}
        for (s,b),f in self.fonts.items(): f.set_bold(b)
        self.sim=Simulator(); self.auto=False; self.speed=420; self.last_tick=0; self.scroll=0
        self.cells={}; self.buttons=[]; self.selected_size=0; self.sizes=[(5,3),(20,20),(50,50),(100,100)]
        self.queue_lines=[]
    def rect(self,r,color,border=None,radius=9):
        pg.draw.rect(self.canvas,color,r,border_radius=radius)
        if border: pg.draw.rect(self.canvas,border,r,1,border_radius=radius)
    def txt(self,text,x,y,size=18,color=WHITE,bold=False):
        self.canvas.blit(self.fonts[size,bold].render(str(text),True,color),(x,y))
    def wrap(self,text,x,y,width,size=17,color=WHITE,bold=False):
        f=self.fonts[size,bold]; line=""
        for word in str(text).split():
            candidate=(line+" "+word).strip()
            if line and f.size(candidate)[0]>width:
                self.txt(line,x,y,size,color,bold); y+=size+6; line=word
            else: line=candidate
        if line: self.txt(line,x,y,size,color,bold); y+=size+6
        return y
    def button(self,label,x,y,w,fn,active=False):
        r=pg.Rect(x,y,w,42); self.rect(r,(28,99,120) if active else (34,48,70),CYAN if active else LINE)
        f=self.fonts[17,True]; tw=f.size(label)[0]
        self.txt(label,x+(w-tw)//2,y+10,17,WHITE,True); self.buttons.append((r,fn))
    def reset(self,algorithm=None,cycle=False,guide=None):
        if cycle:self.selected_size=(self.selected_size+1)%len(self.sizes)
        self.sim=Simulator(algorithm or self.sim.algorithm,self.sizes[self.selected_size],self.sim.guided if guide is None and not cycle else (True if guide is None else guide))
        self.auto=False; self.scroll=0
    def next(self):
        self.scroll=0
        if not self.sim.step(): self.auto=False
    def toggle_auto(self): self.auto=not self.auto; self.last_tick=pg.time.get_ticks()
    def draw(self):
        c=self.canvas; c.fill(BG); self.buttons=[]; self.cells={}
        s=self.sim; a=s.search; g=s.grid
        self.txt("DYNAMIC PATH PLANNING",27,18,32,WHITE,True)
        self.txt("Nhóm 1  /  D* Lite & Lifelong Planning A*  /  Mô phỏng trực quan",29,60,16,MUTED)
        self.button("D* Lite",28,91,114,lambda:self.reset("D* Lite",guide=True),a.backward)
        self.button("LPA*",150,91,102,lambda:self.reset("LPA*",guide=True),not a.backward)
        self.button("Lưới: "+f"{g.height}×{g.width}",260,91,133,lambda:self.reset(cycle=True))
        self.button("V5: "+("Bật" if s.guided else "Tắt"),401,91,105,lambda:self.reset(guide=not s.guided),s.guided)
        self.button("Bước ▶",514,91,111,self.next)
        self.button("Dừng" if self.auto else "Tự chạy",633,91,108,self.toggle_auto,self.auto)
        self.button("Đặt lại",749,91,108,lambda:self.reset())
        self.button("Tốc độ: "+("Nhanh" if self.speed==80 else "Chậm"),865,91,147,self.flip_speed)
        self.txt("Chuột trái: vật cản  •  Chuột phải: xem ô",1027,102,15,MUTED)
        self.rect((25,150,875,60),PANEL,LINE)
        self.txt(s.phase+f"  ·  Vòng {s.round}",40,160,20,CYAN,True)
        self.txt(f"Robot {g.name(s.robot)}   |   Đích {g.name(g.goal)}   |   "+(f"km = {a.km}" if a.backward else "S cố định"),40,185,16,MUTED)
        self.txt(f"Pop: {a.pops}   |   Mở rộng: {a.expanded}   |   U: {len(a.U)}",530,171,17,WHITE)
        self.rect((25,222,875,440),PANEL,LINE)
        path=s.path(); pathset=set(path)
        last=s.last["node"] if s.last else None
        small=(g.width,g.height)==(5,3)
        ox,oy=72,258
        if small: cw,ch=157,122
        else:
            cw=ch=min(815/g.width,374/g.height)
            ox=round(25+(875-cw*g.width)/2); oy=258
        for x in range(g.width):
            if small:self.txt(x,ox+x*cw+72,232,17,MUTED,True)
        if small:
            self.txt("Y",39,232,15,MUTED,True); self.txt("X",863,232,15,MUTED,True)
        for y in reversed(range(g.height)):
            if small:self.txt(y,40,oy+(g.height-1-y)*ch+50,17,MUTED,True)
            for x in range(g.width):
                u=(x,y); px=round(ox+x*cw); py=round(oy+(g.height-1-y)*ch)
                r=pg.Rect(px+1,py+1,max(1,round(ox+(x+1)*cw)-px-2),max(1,round(oy+(g.height-y)*ch)-py-2))
                self.cells[u]=r
                status="blocked" if u in g.blocked else "processed" if u==last else "changed" if u in s.changed else "queue" if u in a.U else "consistent" if a.g[u]!=math.inf and a.g[u]==a.rhs[u] else "unknown"
                border=PURPLE if u==s.robot else PATH if u in pathset else CYAN if u==s.selected else None
                self.rect(r,COLORS[status],border,7 if small else 1)
                if border and small: pg.draw.rect(c,border,r,3,border_radius=7)
                if small:
                    self.txt(f"{g.name(u)} ({x},{y})",px+10,py+7,19,WHITE,True)
                    if u in g.blocked:self.txt("VẬT CẢN",px+10,py+31,16,(255,198,205),True)
                    else:self.txt(f"g: {fmt(a.g[u])}   rhs: {fmt(a.rhs[u])}",px+10,py+31,17)
                    if u in g.blocked:self.txt(f"g: {fmt(a.g[u])}   rhs: {fmt(a.rhs[u])}",px+10,py+52,15)
                    else:self.txt(f"m: {fmt(min(a.g[u],a.rhs[u]))}    h: {a.h(u)}",px+10,py+55,16)
                    self.txt("Key "+kfmt(a.key(u)),px+10,py+79,16,WHITE,True)
                    if u==s.robot:self.txt("ROBOT",px+10,py+101,14,PURPLE,True)
                    elif u==g.goal:self.txt("ĐÍCH",px+10,py+101,14,PATH,True)
                else:
                    if u==s.robot:pg.draw.rect(c,PURPLE,r)
                    elif u==g.goal:pg.draw.rect(c,PATH,r)
                    elif u in pathset and r.w>=3:pg.draw.circle(c,PATH,r.center,max(1,r.w//4))
        self.rect((25,675,875,200),PANEL,LINE)
        self.txt("Trạng thái và đường đi",40,686,19,WHITE,True)
        y=self.wrap(s.message,40,713,845,17,CYAN)
        if not a.pending():
            desc=(" → ".join(g.name(u) for u in path) if small else f"{len(path)-1} cạnh") if path else "Không có đường"
            y=self.wrap(("Đường tối ưu còn lại: " if a.backward else "Đường tối ưu: ")+desc+(f"  |  {len(path)-1} cạnh" if small and path else ""),40,y+3,845,17,WHITE,True)
        else:y=self.wrap("Đang tính: chưa kết luận đường đi tối ưu.",40,y+3,845,16,MUTED)
        if small and a.backward:y=self.wrap("Đã đi: "+" → ".join(g.name(u) for u in s.walk)+f"  ({len(s.walk)-1} cạnh)",40,y+2,845,16,PURPLE)
        legends=[("processed","Vừa xử lý"),("changed","rhs đổi"),("queue","Đang chờ"),("consistent","Nhất quán"),("blocked","Vật cản"),("unknown","Chưa biết")]
        x=40
        for k,label in legends:
            self.rect((x,840,15,15),COLORS[k],None,3); self.txt(label,x+20,837,14,MUTED); x+=139
        # right panel: queue and scrolling explanations
        self.rect((914,150,501,725),PANEL,LINE)
        self.txt("Priority Queue  /  Key lưu",930,163,20,WHITE,True)
        entries=a.U.entries()
        if not entries:self.txt("U = ∅",930,193,17,MUTED)
        elif small:
            for i,(u,k) in enumerate(entries[:12]):
                x=930+(i%3)*157; yy=193+(i//3)*24
                self.txt(g.name(u)+" "+kfmt(k),x,yy,16,CYAN if i==0 else WHITE,i==0)
            if len(entries)>12:self.txt(f"+ {len(entries)-12} đỉnh khác",1225,278,14,MUTED)
        else:
            for i,(u,k) in enumerate(entries[:4]):self.txt(g.name(u)+" "+kfmt(k),930,193+i*21,16,CYAN if i==0 else WHITE)
            if len(entries)>4:self.txt(f"+ {len(entries)-4} đỉnh",1190,256,15,MUTED)
        pg.draw.line(c,LINE,(930,299),(1398,299))
        self.txt("Điều kiện dừng",930,310,19,WHITE,True)
        t=a.target
        self.txt(f"g({g.name(t)}) = {fmt(a.g[t])}     rhs = {fmt(a.rhs[t])}",930,337,17)
        self.txt(f"TopKey = {kfmt(a.U.top_key())}   Key({g.name(t)}) = {kfmt(a.key(t))}",930,361,15,MUTED)
        self.txt("TIẾP TỤC" if a.pending() else "DỪNG COMPUTE SHORTEST PATH",930,386,17,(255,195,92) if a.pending() else PATH,True)
        pg.draw.line(c,LINE,(930,413),(1398,413))
        self.txt("Giải thích phép tính  ·  cuộn để xem",930,425,19,CYAN,True)
        clip=pg.Rect(930,458,470,400); c.set_clip(clip)
        y=458-self.scroll
        for line,bold,color in self.details():
            y=self.wrap(line,930,y,466,16,color,bold)
            if bold:y+=3
        c.set_clip(None); self.max_scroll=max(0,y+self.scroll-858)
        if self.max_scroll:
            self.scroll=min(self.scroll,self.max_scroll)
            self.rect((1403,458+int(350*self.scroll/self.max_scroll),5,50),CYAN,None,3)
        sw,sh=self.screen.get_size(); self.screen.blit(pg.transform.smoothscale(c,(sw,sh)),(0,0)); pg.display.flip()
    def details(self):
        s=self.sim; a=s.search; g=s.grid; u=s.selected
        def item(v,b=False,col=WHITE):return (v,b,col)
        yield item(f"Ô {g.name(u)} {u}",True,CYAN)
        m=min(a.g[u],a.rhs[u]); h=a.h(u)
        yield item(f"g = {fmt(a.g[u])}; rhs = {fmt(a.rhs[u])}; m = min(g,rhs) = {fmt(m)}")
        t=a.target
        yield item(f"h = |{u[0]}−{t[0]}| + |{u[1]}−{t[1]}| = {h}")
        yield item(f"k₁ = {fmt(m)} + {h}"+(f" + {a.km}" if a.backward else "")+f" = {fmt(a.key(u)[0])}; k₂ = m = {fmt(m)}")
        yield item("Key tính lại = "+kfmt(a.key(u)),True)
        if u in a.U:yield item("Key lưu trong U = "+kfmt(a.U.active[u][0]),False,MUTED)
        z=s.last
        if z:
            yield item(f"Lấy {g.name(z['node'])}: Key lưu {kfmt(z['old_key'])}; Key mới {kfmt(z['new_key'])}",True,CYAN)
            yield item(f"g trước = {fmt(z['g_before'])}, rhs trước = {fmt(z['rhs_before'])}")
            old_m=min(z["g_before"],z["rhs_before"])
            yield item(f"m trước = {fmt(old_m)}; h = {z['h']}; k₁ = {fmt(old_m)} + {z['h']}"+(f" + {z['km']}" if a.backward else "")+f" = {fmt(z['new_key'][0])}; k₂ = {fmt(old_m)}")
            yield item({"rekey":"Key cũ < Key mới: đưa lại U; không đổi g.","lower":"g > rhs: g ← rhs, cập nhật các đỉnh liên quan.","raise":"g < rhs: g ← ∞, tính lại rhs và lan truyền."}[z["action"]])
        for log in s.event_log:
            v=log['node']
            yield item(f"UpdateVertex({g.name(v)})",True,(255,195,92))
            if not log['terms']:yield item("rhs = 0 vì là gốc tìm kiếm.")
            for n,cost,gv in log['terms']:
                name=g.name(n)
                formula=f"c({g.name(v)},{name}) + g({name}) = {fmt(cost)} + {fmt(gv)}" if a.backward else f"g({name}) + c({name},{g.name(v)}) = {fmt(gv)} + {fmt(cost)}"
                yield item(formula+" = "+fmt(cost+gv))
            yield item(f"rhs: {fmt(log['old_rhs'])} → {fmt(log['rhs'])}; g = {fmt(log['g'])}")
            yield item(f"m = {fmt(min(log['g'],log['rhs']))}; h = {log['h']}; Key = {kfmt(log['key'])}")
            yield item("g ≠ rhs: đưa vào U" if log['g']!=log['rhs'] else "g = rhs: loại khỏi U",False,MUTED)
    def flip_speed(self):self.speed=80 if self.speed==420 else 420
    def event(self,e):
        if e.type==pg.QUIT:return False
        if e.type==pg.KEYDOWN:
            if e.key==pg.K_ESCAPE:return False
            if e.key in (pg.K_RIGHT,pg.K_SPACE):self.next()
            if e.key==pg.K_RETURN:self.toggle_auto()
            if e.key==pg.K_r:self.reset()
        if e.type==pg.MOUSEWHEEL:self.scroll=max(0,min(getattr(self,"max_scroll",0),self.scroll-e.y*55))
        if e.type==pg.MOUSEBUTTONDOWN and e.button in (1,3):
            sw,sh=self.screen.get_size(); p=(e.pos[0]*W/sw,e.pos[1]*H/sh)
            if e.button==1:
                for r,f in self.buttons:
                    if r.collidepoint(p): f(); return True
            for u,r in self.cells.items():
                if r.collidepoint(p):
                    self.scroll=0
                    if e.button==3:self.sim.selected=u
                    else:self.auto=False; self.sim.toggle(u)
                    break
        return True

def run():
    app=App(); clock=pg.time.Clock(); live=True
    while live:
        for e in pg.event.get():
            if not app.event(e):live=False; break
        if app.auto and pg.time.get_ticks()-app.last_tick>=app.speed:
            app.next(); app.last_tick=pg.time.get_ticks()
        app.draw(); clock.tick(30)
    pg.quit()

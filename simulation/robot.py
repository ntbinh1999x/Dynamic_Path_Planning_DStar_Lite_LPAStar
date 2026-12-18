"""Controller for the interactive V5 study scenario."""
from algorithms.dstar_lite import DStarLite
from algorithms.lpa_star import LPAStar
from core.grid import GridMap
from core.heuristic import manhattan

class Simulator:
    def __init__(self,algorithm="D* Lite",size=(5,3),guided=True):
        self.algorithm=algorithm; self.size=size
        self.guided=guided and size==(5,3)
        self.grid=GridMap(*size); self.robot=self.grid.start
        cls=DStarLite if algorithm=="D* Lite" else LPAStar
        self.search=cls(self.grid,trace=True)
        self.walk=[self.robot]; self.selected=self.search.root
        self.phase="Tìm đường ban đầu"; self.round=0; self.obstacle_done=False
        self.last=None; self.changed=set(); self.event_log=[]
        self.message=f"Khởi tạo: rhs({self.grid.name(self.search.root)}) = 0, các g = ∞."
    def path(self):
        return self.search.path()
    def toggle(self,u):
        if u in (self.grid.start,self.grid.goal,self.robot,self.search.start):
            self.message="Không thể chặn S, G hoặc vị trí robot."; return False
        self.change(u,u not in self.grid.blocked); return True
    def change(self,u,blocked):
        old_km=self.search.km; old_start=self.search.last_start
        self.event_log=self.search.change_cells({u:blocked})
        self.last=None; self.changed={item["node"] for item in self.event_log}
        self.selected=u; self.phase="Tìm đường lại"; self.round=0
        self.message=f"{'Thêm' if blocked else 'Gỡ'} vật cản {self.grid.name(u)}; cập nhật rhs các đỉnh liên quan."
        if self.search.backward:
            a=self.grid.name(old_start); b=self.grid.name(self.robot)
            self.message+=f" km = {old_km} + h({a},{b}) = {old_km} + {manhattan(old_start,self.robot)} = {self.search.km}."
    def step(self):
        a=self.search
        if a.pending():
            self.round+=1; self.last=a.step()
            self.event_log=self.last["updates"]
            self.changed={z["node"] for z in self.event_log if z["old_rhs"]!=z["rhs"]}
            self.selected=self.last["node"]
            self.message=f"{self.phase} · vòng {self.round}: lấy {self.grid.name(self.selected)} có Key lưu nhỏ nhất."
            if not a.pending():
                self.message+=" Điều kiện dừng đã thỏa."
            return True
        if self.guided and not self.obstacle_done:
            if self.algorithm=="LPA*" or self.robot==(2,1):
                self.obstacle_done=True; self.change((3,1),True); return True
        if a.backward and self.robot!=self.grid.goal and self.path():
            old=self.robot; self.robot=self.path()[1]
            a.move_start(self.robot); self.walk.append(self.robot)
            self.selected=self.robot; self.changed=set(); self.last=None; self.event_log=[]
            self.message=f"Robot: {self.grid.name(old)} → {self.grid.name(self.robot)}; chọn min(c+g). km giữ nguyên = {a.km}."
            if self.robot==self.grid.goal: self.message+=" Đã tới đích."
            return True
        self.message="Đã hoàn thành. Chọn ô để xem giá trị, hoặc thêm/gỡ vật cản." if self.path() else "Không có đường đi. Gỡ vật cản để tìm lại."
        return False

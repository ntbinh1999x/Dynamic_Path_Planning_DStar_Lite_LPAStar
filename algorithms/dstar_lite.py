from algorithms.base import IncrementalSearch

class DStarLite(IncrementalSearch):
    """Search from goal toward robot, repairing stored g/rhs as costs change."""
    backward=True
    def move_start(self,u):
        if self.grid.cost(self.start,u)!=1:
            raise ValueError("Robot can move only to an adjacent free cell")
        self.start=u
        # km advances at the next observed edge-cost change, not each move.

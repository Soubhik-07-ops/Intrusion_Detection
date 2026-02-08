import numpy as np
from scipy.spatial import distance as dist

class Tracker:
    def __init__(self, max_lost=30):
        self.next_id = 0
        self.objects = {}
        self.lost = {}
        self.max_lost = max_lost

    def register(self, box):
        self.objects[self.next_id] = box
        self.lost[self.next_id] = 0
        self.next_id += 1

    def deregister(self, tid):
        del self.objects[tid]
        del self.lost[tid]

    def update(self, boxes):
        if len(boxes) == 0:
            for tid in list(self.lost.keys()):
                self.lost[tid] += 1
                if self.lost[tid] > self.max_lost:
                    self.deregister(tid)
            return self.objects

        if len(self.objects) == 0:
            for b in boxes:
                self.register(b)
            return self.objects

        tids = list(self.objects.keys())
        old_boxes = list(self.objects.values())

        D = dist.cdist(np.array(old_boxes), np.array(boxes))
        rows = D.min(axis=1).argsort()
        cols = D.argmin(axis=1)[rows]

        used_rows, used_cols = set(), set()

        for r, c in zip(rows, cols):
            if r in used_rows or c in used_cols:
                continue
            tid = tids[r]
            self.objects[tid] = boxes[c]
            self.lost[tid] = 0
            used_rows.add(r)
            used_cols.add(c)

        for c in set(range(len(boxes))) - used_cols:
            self.register(boxes[c])

        return self.objects

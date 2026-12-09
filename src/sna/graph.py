"""Biểu diễn đồ thị vô hướng bằng danh sách kề."""


class Graph:
    def __init__(self):
        self.id_of = {}      # ten nguoi dung -> chi so dinh
        self.name_of = []    # chi so dinh -> ten nguoi dung
        self.adj = []        # chi so dinh -> tap ban be (set)

    def add_vertex(self, name):
        if name not in self.id_of:
            self.id_of[name] = len(self.name_of)
            self.name_of.append(name)
            self.adj.append(set())
        return self.id_of[name]

    def add_edge(self, a, b):
        u = self.add_vertex(a)
        v = self.add_vertex(b)
        if u == v:
            return               # bo khuyen (u-u)
        self.adj[u].add(v)       # set tu bo canh trung
        self.adj[v].add(u)       # vo huong: them ca hai chieu

    def num_vertices(self):
        return len(self.adj)

    def num_edges(self):
        return sum(len(s) for s in self.adj) // 2   # moi canh dem 2 lan

    def degree(self, u):
        return len(self.adj[u])

from copy import deepcopy


class DictionaryRootedGraph:
    def __init__(self, graph, roots):
        self._graph = graph
        self._roots = roots

    def roots(self):
        return self._roots

    def neighbors(self, vertex):
        if vertex not in self._graph.keys():
            return []
        return self._graph[vertex]


graph1 = DictionaryRootedGraph(
    {
        1: [2, 3], # parent: [children]
        2: [3, 4]
    },
    [1, 3]
)

graph2 = DictionaryRootedGraph(
    {
        1: [2, 3, 4],
        2: [5, 6],
        3: [7, 8],
    },
    [1]
)


def breadthFirstTraversal(rootedGraph, fct_lambda):
    # parcours en largeur
    I = True
    K = [] # noeuds visités
    F = [] # noeuds en attente
    signal_continue = True
    while (I or F != []) and signal_continue:
        if I: # 1er tour
            N = rootedGraph.roots() # noeuds racines
            I = False
        else: # autres tours
            noeud_parent = F.pop(0) # F.pop() pour parcours en profondeur
            N = rootedGraph.neighbors(noeud_parent)
        
        for n in N:
            if n not in K:
                K.append(n)
                F.append(n)
                signal_continue = fct_lambda(n)
    return K

bfs = breadthFirstTraversal(graph2, lambda x: print(x))


class EdgeListRootedGraph:
    def __init__(self, graph, roots):
        self._graph = graph
        self._roots = roots

    def roots(self):
        return self._roots

    def neighbors(self, vertex):
        neighbors = []
        for edge in self._graph:
            if edge[0] == vertex:
                neighbors.append(edge[1])
        return neighbors


graph1_edge = EdgeListRootedGraph(
    [
        (1, 2),
        (1, 3),
        (2, 3),
        (2, 4)
    ],
    [1, 3]
)


class Person:
    def __init__(self, first_name, family_name):
        self.first_name = first_name
        self.family_name = family_name

    def __eq__(self, other):
        return self.first_name == other.first_name and self.family_name == other.family_name

    def __hash__(self):
        return hash((self.first_name, self.family_name))


class Hanoi:
    def __init__(self, init_state):
        self.n_disks = len(init_state)
        # self._root = [0] * n_disks # tous les disques sur la tour 0, du plus grand (0) au plus petit (n_disks-1)
        self._root = [init_state]

    def roots(self):
        return self._root

    def neighbors(self, configuration):
        targets = []
        for i in range(self.n_disks):
            # on voit si on peut bouger le disque i vers une autre tour
            # est-ce que le disque est en haut de sa tour ?
            tower = configuration[i]
            i_is_on_top = True
            for j in range(i+1, self.n_disks):
                if j >= self.n_disks:
                    continue
                if configuration[j] == tower:
                    i_is_on_top = False
                    break
            if i_is_on_top:
                # est-ce que le disque peut aller sur une autre tour ?
                for new_tower in range(3):
                    if new_tower != tower:
                        # chercher le disque en haut de la nouvelle tour
                        disk_on_top_new_tower = None
                        for j in range(self.n_disks-1, -1, -1):
                            if configuration[j] == new_tower:
                                disk_on_top_new_tower = j
                                break
                        if disk_on_top_new_tower is None or disk_on_top_new_tower < i:
                            # le disque i peut aller sur la nouvelle tour
                            new_configuration = deepcopy(configuration)
                            new_configuration[i] = new_tower
                            targets.append(new_configuration)
        return targets


state0 = [0, 0, 0, 0] # 4 disques sur la tour 0
hanoi = Hanoi(state0)

def lambda_hanoi(state):
    print(state)
    if state == [2, 2, 2, 2]: # tous les disques sur la tour 2
        return False
    return True

bfs_hanoi = breadthFirstTraversal(hanoi, lambda_hanoi)
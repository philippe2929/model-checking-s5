from collections import deque
from abc import ABC, abstractmethod

class RootedGraph(ABC):
    @abstractmethod
    def roots(self):
        return []

    @abstractmethod
    def neighbours(self, vertex):
        return []

class DictionaryRootedGraph(RootedGraph):
    def __init__(self, graph = None, roots = None):
        self._graph = graph if graph is not None else {}
        self._roots = roots if roots is not None else []

    def roots(self):
        return self._roots

    def neighbours(self, vertex):
        return self._graph[vertex]

class EdgeListRootedGraph(RootedGraph):
    def __init__(self, graph = None, roots = None):
        self._graph = graph if graph is not None else []
        self._roots = roots if roots is not None else []

    def roots(self):
        return self._roots

    def neighbours(self, vertex):
        nb = []
        return list(map(lambda tp: tp[1], filter(lambda tp: tp[0] == vertex, self._graph)))

    @classmethod
    def reader(cls, filepath):
        with open(filepath, "r") as f:
            roots = list(map(int, filter(lambda s: s.isnumeric(), f.readline().split())))
            graph = []
            for line in f.readlines():
                ln = line.split()
                graph.append((int(ln[0]), int(ln[1])))
        return cls(graph, roots)


class Person:
    def __init__(self, first_name, last_name):
        self.first_name = first_name
        self.last_name = last_name

    def __eq__(self, other):
        return self.__class__ == other.__class__ and self.first_name == other.first_name and self.last_name == other.last_name

    def __hash__(self) -> int:
        return hash((self.first_name, self.last_name))

    def __str__(self):
        return self.first_name + " " + self.last_name

    def __repr__(self) -> str:
        return self.__str__()

class Hanoi(RootedGraph):
    def __init__(self, n, roots: list):
        self.n = n # nombre de bits
        self._roots = roots # configurations possibles (mis à jour quand de nouvelles configurations sont calculées)

    def roots(self):
        return self._roots

    def neighbours(self, vertex):
        # vertex = une configuration possible du plateau
        tour_init = (vertex >> self.n*2) & ((1 << self.n)-1)
        tour_inter = (vertex >> self.n) & ((1 << self.n)-1)
        tour_finale = vertex & ((1 << self.n)-1)
        neighbours = []
        # pour avoir une configuration voisine, on essaie de déplacer chaque bit de la configuration actuelle sur un autre emplacement

        for i in range(self.n):
            # déplacement du bit n°i vers les autres tours, si possible
            bit_i_tour_init = (tour_init >> i) & 1
            bit_i_tour_inter = (tour_inter >> i) & 1
            bit_i_tour_finale = (tour_finale >> i) & 1

            disques_empechant_extraction = (1 << i) - 1 # disques de rangs < i, empêchant l'extraction du disque i s'ils sont présents sur la tour d'origine
            disques_non_posables = (1 << (i + 1)) - 1 # disques de rangs <= i, empêchant la pose du disque i s'ils sont présents sur la tour de destination


            # init -> inter
            if bit_i_tour_init and (tour_init & disques_empechant_extraction) == 0 and (tour_inter & disques_non_posables) == 0:
                tour_init_modifiee = tour_init & ~(1 << i)
                tour_inter_modifiee = tour_inter | (1 << i)
                conf = (tour_init_modifiee << self.n*2) | (tour_inter_modifiee << self.n) | tour_finale
                neighbours.append(conf)

            # init -> finale
            if bit_i_tour_init and (tour_init & disques_empechant_extraction) == 0 and (tour_finale & disques_non_posables) == 0:
                tour_init_modifiee = tour_init & ~(1 << i)
                tour_finale_modifiee = tour_finale | (1 << i)
                conf = (tour_init_modifiee << self.n*2) | (tour_inter << self.n) | tour_finale_modifiee
                neighbours.append(conf)

            # inter -> init
            if bit_i_tour_inter and (tour_inter & disques_empechant_extraction) == 0 and (tour_init & disques_non_posables) == 0:
                tour_inter_modifiee = tour_inter & ~(1 << i)
                tour_init_modifiee = tour_init | (1 << i)
                conf = (tour_init_modifiee << self.n*2) | (tour_inter_modifiee << self.n) | tour_finale
                neighbours.append(conf)

            # inter -> finale
            if bit_i_tour_inter and (tour_inter & disques_empechant_extraction) == 0 and (tour_finale & disques_non_posables) == 0:
                tour_inter_modifiee = tour_inter & ~(1 << i)
                tour_finale_modifiee = tour_finale | (1 << i)
                conf = (tour_init << self.n*2) | (tour_inter_modifiee << self.n) | tour_finale_modifiee
                neighbours.append(conf)

            # finale -> init
            if bit_i_tour_finale and (tour_finale & disques_empechant_extraction) == 0 and (tour_init & disques_non_posables) == 0:
                tour_finale_modifiee = tour_finale & ~(1 << i)
                tour_init_modifiee = tour_init | (1 << i)
                conf = (tour_init_modifiee << self.n*2) | (tour_inter << self.n) | tour_finale_modifiee
                neighbours.append(conf)

            # finale -> inter
            if bit_i_tour_finale and (tour_finale & disques_empechant_extraction) == 0 and (tour_inter & disques_non_posables) == 0:
                tour_finale_modifiee = tour_finale & ~(1 << i)
                tour_inter_modifiee = tour_inter | (1 << i)
                conf = (tour_init << self.n*2) | (tour_inter_modifiee << self.n) | tour_finale_modifiee
                neighbours.append(conf)
        return neighbours

    @classmethod
    def new_hanoi(cls, n: int):
        init = (2**n - 1) << 2*n
        goal = 2**n - 1
        return Hanoi(n, [init]), goal

class ParentTracer(RootedGraph):
    def __init__(self, operand: RootedGraph, parents=None):
        self.operand = operand
        self.parents = {} if parents is None else parents # liste des parents directs

    def roots(self):
        roots = self.operand.roots()
        for n in roots:
            self.parents[n] = None
        return roots

    def neighbours(self, vertex):
        neighbours = self.operand.neighbours(vertex)
        for n in neighbours:
            if n not in self.parents:
                self.parents[n] = vertex
        return neighbours

    def get_trace(self, dest):
        if dest not in self.parents:
            raise ValueError("ERREUR ERREUR ERREUR !!!!! Le sommet n'a pas été découvert.")
        trace = [dest]
        while self.parents[trace[-1]] is not None:
            trace.append(self.parents[trace[-1]])
        trace.reverse()
        return trace
            

# parcours en largeur s'assure qu'on trouve avec le moins de coups possibles

"""
Configuration, exemple avec 4 disques
plus grand 1111 plus petit
bas de la pile --> haut de la pile

initiale : 1111 0000 0000
voisins : 1101 0010 0000, 1110 0000 0010, etc.
conditions pour obtenir qu'une configuration soit un voisin :
 - doit différer d'un et d'un seul bit
 - le bit ajouté ne peut pas être ajouté sur un emplacement contenant déjà un bit de rang inférieur/un disque plus petit
   (i.e on doit avoir conf >> rang )
   exemple : on veut déplacer le bit de rang 1 vers 0001 --> il ne faut pas que ce soit autorisé
        (1 << rang + 1) - 1 = 0b11
        on veut (0b11 & 0b0001) == 0
        ici ce n'est pas le cas, donc la configuration n'est pas valide
        le test de validité est donc : ((1 << rang + 1) - 1) & tour_dest == 0
 - le bit extrait doit correspondre au disque supérieur (donc le plus petit) de la tour d'où il est extrait
    application d'un masque sur bit_i_tour_init

Obtenir la valeur du bit n°i pour une tour : bit n°1 pour 0010 : (0b0010 >> numéro_bit) & 1
Mettre à 0 bit n°i : 0010, bit n°N=1 -> 0b0010 & ~(1 << N)
Mettre à 1 bit n°i : 1000, bit n°N=1 -> 0b1000 | (1 << N)
"""

graph1 = DictionaryRootedGraph(
    {
        1: [2, 3],
        2: [3, 4],
        3: [],
        4: []
    },
    [1, 3]
)

graph2 = EdgeListRootedGraph(
    [
        (1, 2),
        (1, 3),
        (2, 3),
        (2, 4)
    ],
    [1,3]
)

graph3 = EdgeListRootedGraph.reader("edgegraph.txt")

graph4 = EdgeListRootedGraph(
    [
        (Person("Alexis", "Lamotte"), Person("Diane", "Lamotte")),
        (Person("Diane", "Lamotte"), Person("Margaux", "Pouliquen"))
    ],
    [Person("Alexis", "Lamotte")]
)

def breadthFirstTraversal(rootedGraph: RootedGraph):
    I = True
    K = set() # nœuds visités
    F = deque() # frontière : nœuds qu'on va visiter plus tard ; le haut de la pile est à gauche
    while len(F) > 0 or I:
        N = rootedGraph.roots() if I else rootedGraph.neighbours(F.popleft())
        I = False
        for n in N:
            if n not in K:
                K.add(n)
                F.append(n)
    return K

def breadthFirstSearch(graph, on_entry, opaque):
    I = True
    K = set()
    F = deque()
    while len(F) > 0 or I:
        N = graph.roots() if I else graph.neighbours(F.popleft())
        I = False
        for n in N:
            if n not in K:
                terminate = on_entry(n, opaque)
                if terminate:
                    return (opaque, K)
                K.add(n)
                F.append(n)
    return (opaque, K)

if __name__ == '__main__':
    nb_plates = 4

    hanoi, goal = Hanoi.new_hanoi(nb_plates)
    tracer = ParentTracer(hanoi)
    breadthFirstSearch(tracer, lambda x,_: x == goal, None)
    trace = tracer.get_trace(goal)
    for conf in trace:
        s=format(conf, f"0{3*nb_plates}b")
        print(s[:nb_plates], s[nb_plates:2*nb_plates], s[2*nb_plates:])
    print(f"Résolution possible en {len(trace)-1} coups.")
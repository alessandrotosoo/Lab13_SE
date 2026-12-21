import networkx as nx

from database.DAO import DAO


class Model:
    def __init__(self):
        self._lista_geni = []
        self._dizionario_geni = {}
        self._grafo = None


    # Legge i geni dal database, solo la prima volta
    def _leggi_geni(self):
        if len(self._lista_geni) == 0:
            self._lista_geni = DAO.read_all_genes()
            for g in self._lista_geni:  # Dalla lista costruisco anche il dizionario
                self._dizionario_geni[g.id_gene] = g


    # ESERCIZIO 1, GIÀ IMPLEMENTATO: costruzione del grafo.
    # Legge tutte le righe di interazione dal database ed elimina in Python
    # gli autoanelli e le coppie già inserite nell'altro verso
    def createGraph(self):
        self._leggi_geni()

        if self._grafo is not None:
            return self._grafo

        grafo = nx.Graph()
        grafo.add_nodes_from(self._lista_geni)

        for row in DAO.read_all_raw_interactions():
            gene1 = self._dizionario_geni[row["id_gene1"]]
            gene2 = self._dizionario_geni[row["id_gene2"]]
            if gene1 == gene2:  # Un gene che interagisce con se stesso: non è un arco
                continue
            if not grafo.has_edge(gene1, gene2):  # Se la coppia c'è già (nell'altro verso) non la inserisco di nuovo
                grafo.add_edge(gene1, gene2, correlazione=float(row["correlazione"]))

        self._grafo = grafo
        return self._grafo


    def ricerca_cammino(self, gene_sorgente, soglia):
        """
        ESERCIZIO 2: ricerca ricorsiva del cammino di costo massimo.
        :param gene_sorgente: il gene da cui partire
        :param soglia: soglia minima (esclusa) del peso degli archi
        :return: una tupla (cammino, costo), dove cammino è una lista di Gene.
                 Se non si può percorrere alcun arco, ([gene_sorgente], 0).
        """
        # TODO
        self.soluzione_finale=[]
        self.costo_massimo = float('-inf')

        n = gene_sorgente
        parziale = [n]
        archi_parziali = []
        self.ricorsione(parziale, archi_parziali, soglia)

        print(f'soluzione finale {self.soluzione_finale}')

        return self.soluzione_finale, self.costo_massimo

    def ricorsione(self, nodi_parziale, archi_parziali, soglia):

        if archi_parziali is not None:
            costo = self.calcola_costo_massimo(archi_parziali)

            if costo < self.costo_massimo:
                return

            if len(archi_parziali)>=2:
                self.costo_massimo = costo
                self.soluzione_finale = list(archi_parziali)

        ultimo_nodo = nodi_parziale[-1]
        vicini = self.vicini_ammissibili(ultimo_nodo, nodi_parziale, soglia)

        for v in vicini:
            peso_arco = self._grafo[ultimo_nodo][v]["correlazione"]
            nodi_parziale.append(v)
            archi_parziali.append((ultimo_nodo,v, peso_arco ))
            self.ricorsione(nodi_parziale, archi_parziali, soglia)
            nodi_parziale.pop()
            archi_parziali.pop()

    def vicini_ammissibili(self, nodo, nodi_parziale, soglia):
        vicini = []
        for v in self._grafo.neighbors(nodo):

            if v in nodi_parziale:
                continue
            peso = self._grafo[nodo][v]["correlazione"]

            #if peso is None and peso is {}:
                #8
            # continue

            if peso > soglia:
                vicini.append(v)

        return vicini

    def calcola_costo_massimo(self, archi):
        totale = 0

        for u, v, peso in archi:
            if peso is not None:
                totale += float(self._grafo[u][v]["correlazione"])

        return totale


    def ricerca_cammino_dijkstra(self, gene_sorgente, soglia):

        self.sub_G = nx.Graph()
        for u, v in self._grafo.edges():
            if self._grafo[u][v]["correlazione"] > soglia:
                self.sub_G.add_edge(u, v, correlazione='correlazione')

        cammini = nx.all_pairs_dijkstra(self.sub_G)
        print(f'print no ciclo {cammini}')
        cammino_migliore = []
        cammino_corretto = None
        for cammino in cammini:
            if cammino[0] == gene_sorgente:
                cammino_corretto = cammino[1]
                print(f'cammino corretto {cammino_corretto}')

        cammino_massimo = None
        max = float('-inf')
        for key in cammino_corretto[0]:
            print(f'dizionario {cammino_corretto[0][key]}')
            if cammino_corretto[0][key] > max:
                cammino_massimo = key
                max = cammino_corretto[0][key]
                print(f'cammino massimo {cammino_massimo} --> {max}')

        cammino_migliore= cammino_corretto[1][cammino_massimo]
        print(f'cammino migliore {cammino_migliore} --> {cammino_corretto[0][cammino_massimo]}')

        #return cammino_migliore, cammino_corretto[0][cammino_massimo]
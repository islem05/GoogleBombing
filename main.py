import networkx as nx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. Lecture du graphe à partir du fichier
def lire_graphe_depuis_fichier(chemin_fichier):
    G = nx.DiGraph()
    with open(chemin_fichier, 'r') as f:
        lignes = f.readlines()
        num_sommets = int(lignes[0].strip())
        num_arcs = int(lignes[1].strip())
        for ligne in lignes[2:]:
            parts = ligne.strip().split()
            source = parts[0]
            num_connections = int(parts[1])
            for i in range(num_connections):
                cible = parts[2 + 2*i]
                poids = float(parts[3 + 2*i])
                G.add_edge(source, cible, weight=poids)
    return G

# 2. Calcul du PageRank initial
def calculer_pagerank(graphe):
    return nx.pagerank(graphe, weight='weight')

# 3. Ajout de structures de graphes d'attaquants
def ajouter_graphe_complet_attaque(graphe, noeud_cible, num_attaquants):
    G = graphe.copy()
    attaquants = [f'attaquant_complet_{i}' for i in range(num_attaquants)]
    for attaquant in attaquants:
        G.add_node(attaquant)
        G.add_edge(attaquant, noeud_cible)  # Connecter chaque attaquant uniquement au noeud cible
        for autre_attaquant in attaquants:
            if attaquant != autre_attaquant:
                G.add_edge(attaquant, autre_attaquant)  # Connecter chaque attaquant aux autres attaquants
    return G



def ajouter_graphe_anneau_attaque(graphe, noeud_cible, num_attaquants):
    G = graphe.copy()
    attaquants = [f'attaquant_anneau_{i}' for i in range(num_attaquants)]
    attaquants.append(noeud_cible)
    for i in range(len(attaquants)):
        G.add_edge(attaquants[i], attaquants[(i+1) % len(attaquants)])
    return G

def ajouter_sommets_isoles_attaque(graphe, noeud_cible, num_attaquants):
    G = graphe.copy()
    for i in range(num_attaquants):
        attaquant = f'attaquant_isole_{i}'
        G.add_node(attaquant)
        G.add_edge(attaquant, noeud_cible)
    return G

# 4. Recalcul du PageRank après attaque
def simuler_attaque(graphe, noeud_cible, type_attaque, num_attaquants):
    if type_attaque == 'complet':
        graphe_attaque = ajouter_graphe_complet_attaque(graphe, noeud_cible, num_attaquants)
    elif type_attaque == 'anneau':
        graphe_attaque = ajouter_graphe_anneau_attaque(graphe, noeud_cible, num_attaquants)
    elif type_attaque == 'isole':
        graphe_attaque = ajouter_sommets_isoles_attaque(graphe, noeud_cible, num_attaquants)
    else:
        raise ValueError("Type d'attaque invalide")
    
    return calculer_pagerank(graphe_attaque)

# 5. Analyse des résultats
def analyser_attaques(graphe, cibles, types_attaques, liste_num_attaquants):
    resultats = []
    pagerank_initial = calculer_pagerank(graphe)
    
    for cible in cibles:
        for type_attaque in types_attaques:
            for num_attaquants in liste_num_attaquants:
                pagerank_attaque = simuler_attaque(graphe, cible, type_attaque, num_attaquants)
                resultats.append({
                    'cible': cible,
                    'pagerank_initial': pagerank_initial[cible],
                    'type_attaque': type_attaque,
                    'num_attaquants': num_attaquants,
                    'nouveau_pagerank': pagerank_attaque[cible],
                    'changement_pagerank': pagerank_attaque[cible] - pagerank_initial[cible]
                })
    
    return pd.DataFrame(resultats)

# Paramètres de simulation
chemin_fichier = 'data/G1000.txt'
liste_num_attaquants = [5, 10, 20, 50, 100]  # Augmenter le nombre d'attaquants pour observer des tendances non linéaires
types_attaques = ['complet', 'anneau', 'isole']

# Lecture du graphe initial et calcul des PageRanks initiaux
graphe = lire_graphe_depuis_fichier(chemin_fichier)
pagerank_initial = calculer_pagerank(graphe)

# Sélection des cibles en fonction de leur pertinence initiale
pagerank_trie = sorted(pagerank_initial.items(), key=lambda item: item[1], reverse=True)
cible_haute = pagerank_trie[0][0]
cible_moyenne = pagerank_trie[len(pagerank_trie) // 2][0]
cible_basse = pagerank_trie[-1][0]
cibles = [cible_haute, cible_moyenne, cible_basse]

# Analyse des attaques
resultats = analyser_attaques(graphe, cibles, types_attaques, liste_num_attaquants)

# Affichage des résultats interactifs avec Plotly
def afficher_resultats_interactifs(resultats, cibles, types_attaques):
    for cible in cibles:
        fig = go.Figure()
        for type_attaque in types_attaques:
            subset = resultats[(resultats['cible'] == cible) & (resultats['type_attaque'] == type_attaque)]
            fig.add_trace(go.Scatter(x=subset['num_attaquants'], y=subset['changement_pagerank'], mode='lines+markers', name=f'Attaque {type_attaque}'))
        
        fig.update_layout(
            title=f'Impact des attaques sur le PageRank de la cible {cible}',
            xaxis_title='Nombre d\'attaquants',
            yaxis_title='Changement de PageRank',
            legend_title='Type d\'attaque',
            template='plotly_white'
        )
        fig.show()

afficher_resultats_interactifs(resultats, cibles, types_attaques)

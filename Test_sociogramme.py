import plotly.graph_objects as go
import networkx as nx
from collections import Counter

#https://ciradfr.sharepoint.com/:x:/s/PhenoMEnECOPHY/EWHdAaIX7K9LvMD33Ehv8fcBrW8kG8SQex_iaC-q-xVoyw?e=2FDC1f
#https://chatgpt.com/c/68357755-b278-8006-8929-628eb34ae6f2
# === Données ===

# Nœuds
personnes = [
    "Myriam", "Bertrand", "Romain", "Camila", "Christophe", "Greg", "Lauriane",
    "Catherine", "Denis", "Michel", "Christine", "Alain", "Benoit", 
    "Fred", "Helene", "Raph", "Sylvie", "Valérie"
]

# Liens (avec redondances)
liens = [
    ('Bertrand', 'Camila'), ('Bertrand', 'Myriam'), ('Bertrand', 'Romain'),
    ('Camila', 'Myriam'), ('Camila', 'Romain'), ('Myriam', 'Romain'),
    ('Camila', 'Catherine'), ('Camila', 'Christine'), ('Camila', 'Christophe'),
    ('Camila', 'Denis'), ('Camila', 'Greg'), ('Camila', 'Lauriane'),
    ('Camila', 'Michel'), ('Camila', 'Myriam'), ('Camila', 'Romain'),
    ('Catherine', 'Christine'), ('Catherine', 'Christophe'), ('Catherine', 'Denis'),
    ('Catherine', 'Greg'), ('Catherine', 'Lauriane'), ('Catherine', 'Michel'),
    ('Catherine', 'Myriam'), ('Catherine', 'Romain'), ('Christine', 'Christophe'),
    ('Christine', 'Denis'), ('Christine', 'Greg'), ('Christine', 'Lauriane'),
    ('Christine', 'Michel'), ('Christine', 'Myriam'), ('Christine', 'Romain'),
    ('Christophe', 'Denis'), ('Christophe', 'Greg'), ('Christophe', 'Lauriane'),
    ('Christophe', 'Michel'), ('Christophe', 'Myriam'), ('Christophe', 'Romain'),
    ('Denis', 'Greg'), ('Denis', 'Lauriane'), ('Denis', 'Michel'),
    ('Denis', 'Myriam'), ('Denis', 'Romain'), ('Greg', 'Lauriane'),
    ('Greg', 'Michel'), ('Greg', 'Myriam'), ('Greg', 'Romain'),
    ('Lauriane', 'Michel'), ('Lauriane', 'Myriam'), ('Lauriane', 'Romain'),
    ('Michel', 'Myriam'), ('Michel', 'Romain'), ('Myriam', 'Romain'),
    ('Benoit', 'Camila'), ('Benoit', 'Romain'), ('Camila', 'Romain'),
    ('Benoit', 'Camila'), ('Benoit', 'Romain'), ('Camila', 'Romain'),
    ('Christine', 'Fred'), ('Christine', 'Helene'), ('Christine', 'Myriam'),
    ('Christine', 'Raph'), ('Fred', 'Helene'), ('Fred', 'Myriam'),
    ('Fred', 'Raph'), ('Helene', 'Myriam'), ('Helene', 'Raph'),
    ('Myriam', 'Raph'), ('Fred', 'Raph'), ('Michel', 'Raph'),
    ('Fred', 'Myriam'), ('Fred', 'Raph'), ('Myriam', 'Raph'),
    ('Fred', 'Myriam'), ('Fred', 'Raph'), ('Myriam', 'Raph'),
    ('Christophe', 'Romain'), ('Christophe', 'Fred'), ('Fred', 'Romain'),
    ('Alain', 'Denis'), ('Alain', 'Fred'), ('Alain', 'Greg'),
    ('Alain', 'Lauriane'), ('Alain', 'Romain'), ('Denis', 'Fred'),
    ('Denis', 'Greg'), ('Denis', 'Lauriane'), ('Denis', 'Romain'),
    ('Fred', 'Greg'), ('Fred', 'Lauriane'), ('Fred', 'Romain'),
    ('Greg', 'Lauriane'), ('Greg', 'Romain'), ('Lauriane', 'Romain'),
    ('Alain', 'Denis'), ('Alain', 'Fred'), ('Alain', 'Greg'),
    ('Alain', 'Lauriane'), ('Alain', 'Romain'), ('Denis', 'Fred'),
    ('Denis', 'Greg'), ('Denis', 'Lauriane'), ('Denis', 'Romain'),
    ('Fred', 'Greg'), ('Fred', 'Lauriane'), ('Fred', 'Romain'),
    ('Greg', 'Lauriane'), ('Greg', 'Romain'), ('Lauriane', 'Romain'),
    ('Christophe', 'Romain'), ('Benoit', 'Camila'), ('Benoit', 'Romain'),
    ('Camila', 'Romain'), ('Denis', 'Fred'), ('Denis', 'Greg'),
    ('Denis', 'Lauriane'), ('Denis', 'Michel'), ('Denis', 'Romain'),
    ('Fred', 'Greg'), ('Fred', 'Lauriane'), ('Fred', 'Michel'),
    ('Fred', 'Romain'), ('Greg', 'Lauriane'), ('Greg', 'Michel'),
    ('Greg', 'Romain'), ('Lauriane', 'Michel'), ('Lauriane', 'Romain'),
    ('Michel', 'Romain'), ('Christophe', 'Romain')
]
liens_counts = Counter(liens)

# Groupes de chaque personne
groupes = {
    "Myriam": "MAPAS",
    "Bertrand": "MAPAS",
    "Romain": "MIA",
    "Camila": "MAPAS",
    "Christophe": "MIA",
    "Greg": "MIA",
    "Lauriane": "MIA",
    "Catherine": "PHYSIO",
    "Denis": "MIA",
    "Michel": "PHYSIO",
    "Christine": "PHYSIO",
    "Alain": "PHYSIO",
    "Benoit": "PHYSIO",
    "Fred": "MIA",
    "Helene": "MAPAS",
    "Raph": "MAPAS",
    "Sylvie": "PHYSIO",
    "Valérie": "PHYSIO",
}

# Couleurs associées à chaque groupe
couleurs_groupes = {
    "MIA": "#66b3ff",
    "PHYSIO": "#99e699",
    "MAPAS": "#ffcc99"
}

# === Construction du graphe ===

G = nx.Graph()
G.add_nodes_from(personnes)
for (a, b), poids in liens_counts.items():
    G.add_edge(a, b, weight=poids)

# Position des nœuds
G.remove_nodes_from(list(nx.isolates(G)))
pos = nx.spring_layout(G, seed=41,  k=2.0, iterations=1000)
pos = nx.circular_layout(G)
# === Arêtes ===

fig = go.Figure()

for u, v, d in G.edges(data=True):
    x0, y0 = pos[u]
    x1, y1 = pos[v]
    fig.add_trace(go.Scatter(
        x=[x0, x1], y=[y0, y1],
        mode='lines',
        line=dict(width=d['weight'] * 2, color='gray'),
        hoverinfo='text',
        text=f"{u} – {v}: {d['weight']} lien(s)",
        showlegend=False
    ))

# === Nœuds par groupe (avec légende) ===

for groupe, couleur in couleurs_groupes.items():
    noeuds_du_groupe = [n for n in G.nodes() if groupes.get(n) == groupe]
    if not noeuds_du_groupe:
        continue
    node_x = [pos[n][0] for n in noeuds_du_groupe]
    node_y = [pos[n][1] for n in noeuds_du_groupe]

    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=noeuds_du_groupe,
        textposition='middle center',
        marker=dict(size=50, color=couleur, line=dict(width=2, color='black')),
        name=groupe,
        hoverinfo='text'
    ))

# === Mise en page ===

fig.update_layout(
    title="Sociogramme dépôts de projets PhenoMEN de janvier a mai 2025",
    showlegend=True,
    legend_title_text="Axe",
    legend=dict(
        font=dict(size=13),  # ← taille du texte dans la légende
        itemsizing='constant'  # ← évite que la taille varie avec les marqueurs
    ),

    hovermode='closest',
    margin=dict(b=20, l=5, r=5, t=40),
    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
)

# === Export ===
fig.write_html("sociogramme_plotly.html")
import plotly.graph_objects as go

labels = [
    "Cotisations", "Subventions Publiques", "Subventions Privées", "Autres Produits",
    "Déficit Congrès", "Produit exceptionnel", "Cotisations internationales", "Roverway",
    "Budget",
    "Fonctionnement", "Actions CPO + FDVA", "Actions hors CPO", "Cotis diverses",
    "Cotis internationales", "Roverwa", "Excédent"
]

sources = [
    0, 1, 2, 3,     # revenus classiques
    4, 5,           # déficit et produit exceptionnel
    6, 7,           # cotisations internationales et Roverway
    8, 8, 8, 8,     # dépenses classiques
    8, 8, 8         # dépenses spéciales
]

targets = [
    8, 8, 8, 8,     # vers Budget
    8, 8,           # vers Budget
    8, 8,           # vers Budget
    9, 10, 11, 12,  # depuis Budget vers dépenses
    13, 14, 15      # autres dépenses
]

values = [
    54000, 74000, 40000, 12000,
    54000, 33000,
    142000, 211000,
    140000, 32000, 5000, 2000,
    139000, 211000, 91000
]
colors = [
    "rgba(85,168,104,0.7)", "rgba(85,168,104,0.7)", "rgba(85,168,104,0.7)", "rgba(85,168,104,0.7)",
    "rgba(255,99,71,0.7)", "rgba(255,160,122,0.7)",
    "rgba(70,130,180,0.7)", "rgba(255,165,0,0.7)",
    "rgba(34,139,34,0.3)", "rgba(34,139,34,0.3)", "rgba(34,139,34,0.3)", "rgba(34,139,34,0.3)"
]
fig = go.Figure(data=[go.Sankey(
    node=dict(
        pad=15,
        thickness=20,
        line=dict(color="black", width=0.5),
        label=[""] * len(values),# pas de texte dans les courbes
        color=["rgba(100,100,100,0.3)"] * len(labels),
    ),
    link=dict(
        source=sources,
        target=targets,
        value=values,
        color=colors
    ))])

fig.update_layout(title_text="Diagramme Sankey - Budget", font_size=10)
fig.show()



annotations = [
    dict(x=0.01, y=y, text=txt, showarrow=False, font=dict(size=10), xanchor='left')
    for y, txt in zip(
        [0.95, 0.85, 0.75, 0.65, 0.55, 0.45, 0.35, 0.25],
        ["54k€", "74k€", "40k€", "12k€", "54k€", "33k€", "142k€", "211k€"]
    )
]

fig.update_layout(
    title_text="Diagramme Sankey - Budget avec labels externes",
    font_size=10,
    annotations=annotations
)

fig.show()

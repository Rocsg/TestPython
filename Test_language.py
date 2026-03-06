import pandas as pd
import re

# Texte de la lettre de mission
mission_text = """
L’UMR AGAP focalise ses recherches sur l’amélioration génétique de l’adaptation des plantes en visant, à la fois, à approfondir les connaissances sur (i) les forces évolutives structurant la diversité des plantes, (ii) les bases génétiques des caractères d’intérêt agronomique, et (iii) les processus moléculaires et physiologiques, et les caractéristiques du phénotype, permettant à la plante de s’adapter à son environnement, et à délivrer des produits améliorés ayant un impact sur le terrain. Au sein d’AGAP, l’équipe Phenomen a pour objectif l’identification de caractères phénotypiques d’intérêt pour la sélection variétale et la conception d’ideotypes variétaux, ce, pour des contextes agronomiques et agro-écologiques cibles et pour trois espèces clés : riz, sorgho, palmier à huile. Pour cela, l’équipe mobilise des compétences en écophysiologie, biochimie, biostatistique et informatique pour le développement des outils de phénotypage et de modélisation des interactions Génotype X Environnement X Pratiques.
Au sein de ce projet d’équipe, votre mission est de mener des recherches en analyse d’images dédiée à la compréhension et au phénotypage du fonctionnement et de l’architecture des plantes. Vous mettrez au point des méthodologies d’analyse des phénotypes basées sur l’imagerie, ainsi que des pipelines permettant leur automatisation et leur portage à haut débit. Vous interviendrez dans le cadre de projets impliquant l’utilisation de l’imagerie pour le phénotypage au champ ou en plateforme plus contrôlée, à des échelles d’investigation variables (peuplement, plante, organe, tissu…). Les analyses de données comprendront des étapes de traitements de type filtrage/segmentation jusqu’à celles de l’identification de patterns par des techniques d’apprentissage (machine/deep learning) ou de modélisation probabiliste. Vous interagirez avec des collègues biologistes, au sein de l’équipe, de l’UMR et des instituts partenaires au sud comme au nord ainsi qu’avec les biostatisticiens et informaticiens d’AGAP et des unités partenaires, notamment AMAP.
Au sein de PhenoMEN, vos missions en tant que chercheur en analyse d’images sont:
• Le développement scientifique et méthodologique d’algorithmes originaux en analyse d’image à différentes échelles (tissus, organe, plante, peuplement) et multi-capteurs/multi-modalités.
• La mise en place et la maintenance de logiciels et de workflows d’analyse en collaboration avec les informaticiens de PhenoMEN.
• La contribution, à 20% de votre temps, à la mise en place d’un dispositif commun visant à mutualiser, intégrer, valoriser et orienter le développement de méthodes et modèles mathématiques et informatiques (MIA) dédiés à l’analyse du fonctionnement et de l’architecture des plantes dans des contextes agro-écologiques au sein du réseau MaCS4Plants.
• La participation à l’animation scientifique de l’équipe Phenomen et au montage de projets, à l’encadrement d’étudiants, de techniciens et de chercheur à la fois MIA et en biologie
• La valorisation de vos résultats sous formes de publications et de communications à congrès, tant sur les méthodes que vous développez que sur les applications.
"""

# Définitions des catégories de mots-clés à comparer
keywords_engineer_support = [
    "maintenance", "workflows", "mise en place", "logiciels", "collaboration", "traitements", "portage", "automatisation"
]
keywords_research_computer_science = [
    "développement scientifique", "méthodologique", "algorithmes originaux", "modélisation", "machine learning", "deep learning", "modèles mathématiques", "analyse probabiliste"
]

keywords_interdisciplinary = [
    "modélisation", "analyse d’image", "multi-capteurs", "mutualiser", "intégrer", "valoriser", "réseau", "mathématiques", "informatique", "machine learning", "deep learning", "méthodes"
]
keywords_agronomy_centered = [
    "sélection variétale", "adaptation des plantes", "caractères phénotypiques", "écophysiologie", "biochimie", "agroécologie", "riz", "sorgho", "palmier à huile", "environnement", "peuplement", "plante", "organe", "tissu", "phénotypage"
]

# Comptage des occurrences dans la lettre de mission
def count_occurrences(text, keywords):
    counts = {kw: len(re.findall(r"\b" + kw + r"\b", text, re.IGNORECASE)) for kw in keywords}
    return counts

count_engineer_support = count_occurrences(mission_text, keywords_engineer_support)
count_research_computer_science = count_occurrences(mission_text, keywords_research_computer_science)
count_interdisciplinary = count_occurrences(mission_text, keywords_interdisciplinary)
count_agronomy_centered = count_occurrences(mission_text, keywords_agronomy_centered)

# Création des tableaux de comparaison
df_engineer_vs_research = pd.DataFrame({
    "Terme": list(count_engineer_support.keys()) + list(count_research_computer_science.keys()),
    "Catégorie": ["Ingénieur Support"] * len(count_engineer_support) + ["Chercheur en Informatique"] * len(count_research_computer_science),
    "Occurrences": list(count_engineer_support.values()) + list(count_research_computer_science.values())
})

df_interdisciplinary_vs_agronomy = pd.DataFrame({
    "Terme": list(count_interdisciplinary.keys()) + list(count_agronomy_centered.keys()),
    "Catégorie": ["Interdisciplinaire"] * len(count_interdisciplinary) + ["Agronomie-Centrée"] * len(count_agronomy_centered),
    "Occurrences": list(count_interdisciplinary.values()) + list(count_agronomy_centered.values())
})

# Affichage des résultats
import ace_tools as tools

tools.display_dataframe_to_user(name="Comparaison Ingénieur vs Chercheur", dataframe=df_engineer_vs_research)
tools.display_dataframe_to_user(name="Comparaison Interdisciplinaire vs Agronomie", dataframe=df_interdisciplinary_vs_agronomy)
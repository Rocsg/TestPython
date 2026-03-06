import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
# Charger le fichier CSV
df = pd.read_csv('/home/rfernandez/Bureau/stage/Data/Results.csv')

# Extraire la 5ème colonne (index 4, car les indices commencent à 0)
values = df.iloc[:, 5]
print(values)
# Séparer les valeurs de racines et de feuilles
racines = values[::2].reset_index(drop=True)  # Valeurs impaires (racines)
feuilles = values[1::2].reset_index(drop=True)  # Valeurs paires (feuilles)

# Créer un graphique scatterplot
plt.figure(figsize=(8, 6))

# Tracer les points (racines vs feuilles)
plt.scatter(racines, feuilles, color='blue', label='Racines vs Feuilles')
coefficients = np.polyfit(racines, feuilles, 1)  # Degré 1 pour une droite
slope, intercept = coefficients
y_pred = slope * racines + intercept
plt.plot(racines, y_pred, color="red", label=f"Régression linéaire (y = {slope:.2f}x + {intercept:.2f})")


ss_total = np.sum((feuilles - np.mean(feuilles))**2)  # Somme des carrés totaux
ss_residual = np.sum((feuilles - y_pred)**2)   # Somme des carrés résiduels
r_squared = 1 - (ss_residual / ss_total)
print(r_squared)

# Ajouter des titres et des labels
plt.title('Graphique Scatterplot : Racines vs Feuilles')
plt.xlabel('Mesures de racines')
plt.ylabel('Mesures de feuilles')
plt.legend()
plt.xlim(0)  # Axe x commence à 0
plt.ylim(0)  # Axe y commence à 0
# Afficher le graphique
plt.grid(True)
plt.show()

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

# Données
racines = np.array([12, 11, 12, 6, 11, 12]).reshape(-1, 1)
tiges = np.array([45,  41, 58, 30, 50, 45])

# Modèle de régression linéaire
model = LinearRegression()
model.fit(racines, tiges)

# Prédiction et R²
tiges_pred = model.predict(racines)
a = model.coef_[0]
b = model.intercept_
r2 = r2_score(tiges, tiges_pred)

# Scatterplot
plt.figure(figsize=(6, 6))
plt.scatter(racines, tiges, color='blue', label='Données')

# Tracé de la droite de régression
x_line = np.linspace(0, max(racines)+5, 100).reshape(-1, 1)
y_line = model.predict(x_line)
plt.plot(x_line, y_line, color='red', label=f"y = {a:.2f}x + {b:.2f}\n$R^2$ = {r2:.2f}")

# Affichage de l'outlier (facultatif mais visuel)
plt.scatter([12], [58], color='orange', label='Outlier possible', zorder=5)

# Mise en forme
plt.xlabel("Taille des racines")
plt.ylabel("Taille de la tige")
plt.title("Régression linéaire : taille tige ~ taille racines")
plt.grid(True)
plt.xlim(left=0)
plt.ylim(bottom=0)
plt.legend()
plt.tight_layout()
plt.show()
pip
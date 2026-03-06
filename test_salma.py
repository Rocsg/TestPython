# Importer les bibliothèques nécessaires
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
#import seaborn as sns
from scipy.ndimage import uniform_filter1d

# Charger les données (Assurez-vous de remplacer 'data.csv' par votre fichier)
file_path = "/home/rfernandez/Bureau/A_Test/Density_salma/Density_genotypes.xlsx"
data = pd.read_excel(file_path)

# Fonction pour appliquer la moyenne glissante
def apply_moving_average(x, window_size=8):
    return uniform_filter1d(x, size=window_size, mode='nearest')




# Supposons que ton DataFrame `data` a les colonnes 'Species', 'Depth', et 'Density'
##### WARNING

# Step A: Calculer la moyenne pour chaque espèce à chaque profondeur
data_avg = data.groupby(['Species', 'Depth'])['Density'].mean().reset_index()
data_avg.rename(columns={'Density': 'mean_density'}, inplace=True)

# Step B: Calculer l'écart type pour chaque espèce à chaque profondeur
data_std = data.groupby(['Species', 'Depth'])['Density'].std().reset_index()
data_std.rename(columns={'Density': 'sd_density'}, inplace=True)

# Fusionner les moyennes et écarts-types
data_combined = pd.merge(data_avg, data_std, on=['Species', 'Depth'])

# Step C: Lisser la moyenne avec une fenêtre de 8 pour chaque espèce
def apply_moving_average(series, window_size=8):
    return uniform_filter1d(series, size=window_size, mode='nearest')

data_combined['mean_density_smooth'] = data_combined.groupby('Species')['mean_density'].transform(
    lambda x: apply_moving_average(x, window_size=8)
)
data_combined['sd_density_smooth'] = data_combined.groupby('Species')['sd_density'].transform(
    lambda x: apply_moving_average(x, window_size=8)
)

# Step D: Calculer le maximum de chaque espèce
species_max = data_combined.groupby('Species')['mean_density_smooth'].max().reset_index()
species_max.rename(columns={'mean_density_smooth': 'max_density'}, inplace=True)

# Step E: Normaliser les courbes de moyenne en divisant par le maximum pour chaque espèce
data_combined = pd.merge(data_combined, species_max, on='Species')
data_combined['mean_density_normalized'] = data_combined['mean_density_smooth'] / data_combined['max_density']

# Step F: Normaliser les écarts-types en divisant par le maximum pour chaque espèce
data_combined['sd_density_normalized'] = data_combined['sd_density_smooth'] / (3*data_combined['max_density'])

# Visualisation des courbes lissées avec rubans représentant l'écart-type
plt.figure(figsize=(10, 6))

for species in data_combined['Species'].unique():
    species_data = data_combined[data_combined['Species'] == species]
    plt.plot(species_data['Depth'], species_data['mean_density_normalized'], label=f'{species} mean')
    plt.fill_between(species_data['Depth'],
                     species_data['mean_density_normalized'] - species_data['sd_density_normalized'],
                     species_data['mean_density_normalized'] + species_data['sd_density_normalized'],
                     alpha=0.1)

plt.title('Normalized Smoothed Density with Standard Deviation')
plt.xlabel('Depth (cm)')
plt.ylabel('Normalized Density')
plt.legend()
plt.show()


import time
time.sleep(10)
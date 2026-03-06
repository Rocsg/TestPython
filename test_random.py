import pandas as pd  

# Chemin du fichier Excel
file_path = '/home/rfernandez/Bureau/A_Test/Benoit_corr/complete_data_exp2.xlsx'

# Lire le fichier Excel
df = pd.read_excel(file_path)

colOne='R%LCA'
colTwo='Q%LMR'

# Sélectionner les colonnes spécifiques (F2:F121 et K2:K121)
col_F = df[colOne][1:121]
col_K = df[colTwo][1:121]

# Calculer la corrélation
correlation = col_F.corr(col_K) 

# Afficher le résultat
print(f"La corrélation de toute la pop est : {correlation}")

grouped_means_var = df.groupby('Variete')[[colOne, colTwo]].mean()
print(grouped_means_var)
correlation_var = grouped_means_var[colOne].corr(grouped_means_var[colTwo])
print(print(f"La corrélation variété par variété est : {correlation_var}"))


flooded_df = df[df['Irrigation'] == 'flooded']
grouped_means_flood = flooded_df.groupby('Variete')[[colOne, colTwo]].mean()
print(grouped_means_flood)
correlation_flood = grouped_means_flood[colOne].corr(grouped_means_flood[colTwo])
print(print(f"La corrélation flooded variété par variété est : {correlation_flood}"))


kpa_df = df[df['Irrigation'] == '-20kPa']
grouped_means_kpa = kpa_df.groupby('Variete')[[colOne, colTwo]].mean()
print(grouped_means_kpa)
correlation_kpa = grouped_means_kpa[colOne].corr(grouped_means_kpa[colTwo])
print(print(f"La corrélation 20kpa variété par variété est : {correlation_kpa}"))


aero_df = df[df['Irrigation'] == 'aerobic']
grouped_means_aero = aero_df.groupby('Variete')[[colOne, colTwo]].mean()
print(grouped_means_aero)
correlation_aero = grouped_means_aero[colOne].corr(grouped_means_aero[colTwo])
print(print(f"La corrélation aerobic variété par variété est : {correlation_aero}"))


import numpy as np
from PIL import Image

def create_mask_voronoi(X, Y, Z, segments, rayon):
    """
    Crée un masque binaire uint8 de shape (Z, Y, X) :
     - X, Y, Z : dimensions du volume.
     - segments : liste de tuples ((x0,y0,z0), (x1,y1,z1)), coordonnées entières ou flottantes.
     - rayon : entier (seuil en pixels).
    
    Pour chaque tranche z, on :
      1. sélectionne les segments dont min(z0,z1) <= z <= max(z0,z1),
      2. calcule la projection 2D (x', y') sur la tranche z par interpolation linéaire,
      3. pour chaque pixel (x,y), on trouve la distance 2D minimale à l'un des points projetés,
      4. on marque à 1 si cette distance² <= rayon².
    """
    print("Preprocessing")
    mask = np.zeros((Z, Y, X), dtype=np.uint8)
    segments_vol = np.zeros((Z, Y, X), dtype=np.uint8)
    r2 = rayon * rayon
    r_seg = 5
    r_seg2 = r_seg * r_seg  # 25

    # Pré-création des grilles XY pour accélérer les différences de coordonnées
    xv, yv = np.meshgrid(np.arange(X), np.arange(Y), indexing='xy')


    # Collecte des informations des segments
    N_seg = len(segments)
    z0_arr = np.zeros(N_seg, dtype=np.float32)
    z1_arr = np.zeros(N_seg, dtype=np.float32)
    for i_seg, ((x0, y0, z0), (x1, y1, z1)) in enumerate(segments):
        z0_arr[i_seg] = min(z0, z1)
        z1_arr[i_seg] = max(z0, z1)


    print("Loop")
    for z in range(Z):
        print("Slice "+str(z)+" / "+str(Z))
        # Construire la liste des points projetés pour la tranche z
        proj_points = []
        for idx, ((x0, y0, z0), (x1, y1, z1)) in enumerate(segments):
            z_min, z_max = min(z0, z1), max(z0, z1)
            if z1 == z0:
                x_proj, y_proj = x0, y0
            else:
                t = (z - z0) / (z1 - z0)
                x_proj = x0 + t * (x1 - x0)
                y_proj = y0 + t * (y1 - y0)
            proj_points.append((x_proj, y_proj))

        # Conversion en tableaux NumPy de shape (N,)
        proj_arr = np.array(proj_points, dtype=np.float32)  # shape (N, 2)
        x_proj_arr = proj_arr[:, 0][:, None, None]  # shape (N, 1, 1)
        y_proj_arr = proj_arr[:, 1][:, None, None]  # shape (N, 1, 1)


        for i in range(N_seg):
            (x_proj, y_proj) = proj_arr[i]
            z00 = z0_arr[i]
            z11 = z1_arr[i]

            if(z>= z00 and z<=z11):
                # définir la fenêtre 2D autour du centre (x_proj, y_proj)
                x_min_seg = max(0, int(np.floor(x_proj - r_seg)))
                x_max_seg = min(X - 1, int(np.ceil(x_proj + r_seg)))
                y_min_seg = max(0, int(np.floor(y_proj - r_seg)))
                y_max_seg = min(Y - 1, int(np.ceil(y_proj + r_seg)))

                # balayer cette fenêtre et activer le disque
                for xi in range(x_min_seg, x_max_seg + 1):
                    dx2 = (xi - x_proj) ** 2
                    if dx2 > r_seg2:
                        continue
                    for yi in range(y_min_seg, y_max_seg + 1):
                        if dx2 + (yi - y_proj) ** 2 <= r_seg2:
                            segments_vol[z, yi, xi] = 1

    # Pour chaque pixel de la tranche z, on :
    # 1. selectionne les segments dont min(z0,z1) <= z <= max(z0,z1),

        # Calcul des distances² 2D pour chaque point projeté
        # D2 shape = (N, Y, X)
        dx2 = (xv[None, :, :] - x_proj_arr) ** 2
        dy2 = (yv[None, :, :] - y_proj_arr) ** 2
        D2 = dx2 + dy2

        # seuil : on met 1 si min_d2 <= rayon²
        # 1) on récupère pour chaque pixel (y,x) l'indice du segment le plus proche en XY
        idx_clo = np.argmin(D2, axis=0)  # shape (Y, X)
        min_d2 = np.min(D2, axis=0)  # shape (Y, X)
        # 2) on n'active (1) que si le z courant est bien entre z0 et z1 de ce segment
        valid_z   = (z >= z0_arr[idx_clo]) & (z <= z1_arr[idx_clo])
        mask[z, :, :] = ((min_d2 <= r2) & valid_z).astype(np.uint8)

    return mask, segments_vol

def save_mask_tiff(mask, chemin_fichier):
    """
    Sauve le masque (shape Z, Y, X, uint8) en TIFF multipages :
      - chaque slice est convertie en image « L » (0 ou 255).
    """
    Z, Y, X = mask.shape
    pages = []
    for z in range(Z):
        arr = (mask[z, :, :] * 255).astype(np.uint8)
        pages.append(Image.fromarray(arr, mode='L'))

    pages[0].save(
        chemin_fichier,
        save_all=True,
        append_images=pages[1:],
        compression="tiff_deflate"
    )

def test_create_mask_voronoi():
    """
    Test avec 10 segments principalement verticaux, sans toucher les bords :
      - Volume : 500×500×500
      - Marges de 50 pixels sur chaque face
      - Chaque segment part d'un z0 entre 50 et 100, monte vers un z1 entre 400 et 450
        avec un décalage x,y ≤ ±3
      - Rayon = 5
    """
    #Seuil de distance où la proximité est ignorée
    rayon = 80

    print("Generation")
    #Parametres pour la generation du test aléatoire de la fonction
    Nb_segments = 20
    X = Y = Z = 500
    margin = 50
    np.random.seed(42)
    segments = []

    for _ in range(Nb_segments):
        # Point de départ (x0,y0) dans la zone centrale, z0 ∈ [50,100)
        x0 = np.random.randint(margin, X - margin)
        y0 = np.random.randint(margin, Y - margin)
        z0 = np.random.randint(margin, margin + 50)

        # Point d'arrivée : z1 ∈ [400,450), dx,dy ∈ [-3,3]
        z1 = np.random.randint(Z - margin - 50, Z - margin)
        dx = np.random.randint(-3, 4)
        dy = np.random.randint(-3, 4)
        x1 = np.clip(x0 + dx, margin, X - margin - 1)
        y1 = np.clip(y0 + dy, margin, Y - margin - 1)

        segments.append(((x0, y0, z0), (x1, y1, z1)))

    print("Calcul")
    mask,segments_vol = create_mask_voronoi(X, Y, Z, segments, rayon)

    print(f"Shape du masque    : {mask.shape}")
    print(f"Voxels à 1         : {np.count_nonzero(mask)}")
    print(f"Shape segments_vol : {segments_vol.shape}")
    print(f"Voxels segments     : {np.count_nonzero(segments_vol)}")

    save_mask_tiff(mask, "/home/rfernandez/Bureau/masque_test_vertical_500.tiff")
    save_mask_tiff(segments_vol, "/home/rfernandez/Bureau/segments_test_vertical_500.tiff")
    print("Volumes enregistrés sous 'masque_test_vertical_500.tiff' et 'segments_test_vertical_500.tiff'")

if __name__ == "__main__":
    test_create_mask_voronoi()

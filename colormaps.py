import numpy as np

# Exemple : 20 couleurs RGB normalisées
base_colors = np.array([
    [0.97647059, 0.97254902, 1.0],
    [0.96078431, 0.93725490, 0.96862745],
    [0.90980392, 0.89411765, 1.0],
    [0.74901961, 0.73333333, 0.93725490],
    [0.65490196, 0.63529412, 0.89803922],
    [0.50196078, 0.58039216, 0.86274510],
    [0.19215686, 0.38823529, 0.69411765],
    [0.04313725, 0.30588235, 0.62745098],
    [0.10196078, 0.20000000, 0.27058824],
    [0.03137255, 0.06274510, 0.08235294],
    
    [0.12941176, 0.00392157, 0.00392157],
    [0.29803922, 0.01176471, 0.01568627],
    [0.45882353, 0.05882353, 0.06274510],
    [0.64705882, 0.18431373, 0.19215686],
    [0.65098039, 0.29803922, 0.30588235],
    [0.69411765, 0.42745098, 0.39607843],
    [0.92941176, 0.82745098, 0.75686275],
    [0.94901961, 0.88627451, 0.87058824],
    [1.0,       0.96862745, 0.88627451],
    [1.0,       0.99215686, 0.97254902]
])
positions = np.linspace(0, 1, len(base_colors))

from skimage import color
lab = color.rgb2lab(base_colors.reshape(1,-1,3)).reshape(-1,3)
xi = np.linspace(0, len(lab)-1, 256)
interp_lab = np.vstack([
    np.interp(xi, np.arange(len(lab)), lab[:,i]) for i in range(3)
]).T
rgb_interp = color.lab2rgb(interp_lab.reshape(1,-1,3)).reshape(-1,3)
lut_lab = (np.clip(rgb_interp,0,1)*255).astype(np.uint8)

np.savetxt('/home/rfernandez/Bureau/A_Test/Colormaps/frozen_1.lut', lut_lab, fmt='%d')





# Exemple : 20 couleurs RGB normalisées
base_colors = np.array([

    
    [0.12941176, 0.00392157, 0.00392157],
    [0.29803922, 0.01176471, 0.01568627],
    [0.45882353, 0.05882353, 0.06274510],
    [0.64705882, 0.18431373, 0.19215686],
    [0.65098039, 0.29803922, 0.30588235],
    [0.69411765, 0.42745098, 0.39607843],
    [0.92941176, 0.82745098, 0.75686275],
    [0.94901961, 0.88627451, 0.87058824],
    [1.0,       0.96862745, 0.88627451],
    [1.0,       0.99215686, 0.97254902],
    
    [0.97647059, 0.97254902, 1.0],
    [0.96078431, 0.93725490, 0.96862745],
    [0.90980392, 0.89411765, 1.0],
    [0.74901961, 0.73333333, 0.93725490],
    [0.65490196, 0.63529412, 0.89803922],
    [0.50196078, 0.58039216, 0.86274510],
    [0.19215686, 0.38823529, 0.69411765],
    [0.04313725, 0.30588235, 0.62745098],
    [0.10196078, 0.20000000, 0.27058824],
    [0.03137255, 0.06274510, 0.08235294]
])
positions = np.linspace(0, 1, len(base_colors))

from skimage import color
lab = color.rgb2lab(base_colors.reshape(1,-1,3)).reshape(-1,3)
xi = np.linspace(0, len(lab)-1, 256)
interp_lab = np.vstack([
    np.interp(xi, np.arange(len(lab)), lab[:,i]) for i in range(3)
]).T
rgb_interp = color.lab2rgb(interp_lab.reshape(1,-1,3)).reshape(-1,3)
lut_lab = (np.clip(rgb_interp,0,1)*255).astype(np.uint8)

np.savetxt('/home/rfernandez/Bureau/A_Test/Colormaps/frozen_2.lut', lut_lab, fmt='%d')

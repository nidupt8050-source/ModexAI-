import cv2
import numpy as np
from sklearn.cluster import KMeans
from PIL import Image

def extract_dominant_colors(pil_image: Image.Image, box, n_colors: int = 2):
    # Crop the clothing region
    x1, y1, x2, y2 = map(int, box)
    crop = pil_image.crop((x1, y1, x2, y2))
    img = np.array(crop)

    # Resize for speed
    img = cv2.resize(img, (100, 100))
    pixels = img.reshape(-1, 3)

    # K-Means
    kmeans = KMeans(n_clusters=n_colors, n_init=5, random_state=42)
    kmeans.fit(pixels)

    colors = []
    for center in kmeans.cluster_centers_:
        r, g, b = map(int, center)
        hex_color = f"#{r:02x}{g:02x}{b:02x}"
        colors.append({"rgb": [r, g, b], "hex": hex_color})

    return colors
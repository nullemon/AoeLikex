# python3 pieces.py picture.png out  : the picture cut into six pieces, each enlarged, to look for faults as a stranger does
import sys; from PIL import Image
p = Image.open(sys.argv[1]).convert('RGB'); k = 0
for j in range(2):
    for i in range(3): p.crop((i * 640, j * 540, i * 640 + 640, j * 540 + 540)).resize((1920, 1620), Image.LANCZOS).save(f'{sys.argv[2]}_{k}.jpg', quality=88); k += 1

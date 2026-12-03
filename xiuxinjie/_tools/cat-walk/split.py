# 把 FrolicForge 走路条（3072×256，12 帧，朝右）拆成 f00–f11.png：水平镜像成朝左，按十二帧并集裁边 (20,47,248,219)
# 用法：python3 split.py <走路条.png>   ——素材本身不进仓库（许可不允许单独分发）
import sys
from PIL import Image
im=Image.open(sys.argv[1])
for i in range(12):
    im.crop((i*256,0,i*256+256,256)).transpose(Image.FLIP_LEFT_RIGHT).crop((20,47,248,219)).save('f%02d.png'%i)

# 从 ../../index.html 取出原画：old-cat-wa.png（原画走路猫）、old-cat-idle.png、old-cat-sit.png、bg.png（寺院底图 1120×2240）
import re,base64,io,sys
from PIL import Image
h=open(sys.argv[1] if len(sys.argv)>1 else '../../index.html').read()
for k in ['cat-wa','cat-idle','cat-sit']:
    i=h.index('id="%s"'%k); m=re.search(r'src="data:image/(\w+);base64,([^"]+)"',h[i:i+3000000])
    Image.open(io.BytesIO(base64.b64decode(m.group(2)))).save('old-%s.png'%k)
i=h.index('<div id="temple-world">'); m=re.search(r'src="data:image/webp;base64,([^"]+)"',h[i:])
Image.open(io.BytesIO(base64.b64decode(m.group(1)))).save('bg.png')

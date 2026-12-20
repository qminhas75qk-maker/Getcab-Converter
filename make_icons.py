from PIL import Image, ImageDraw
def icon(size, scale=1.0, maskable=False):
    S=1024; im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
    if maskable: d.rectangle([0,0,S,S],fill="#0B1F3A")
    else: d.rounded_rectangle([0,0,S,S],radius=224,fill="#0B1F3A")
    r=int(240*scale); w=int(112*scale); c=S//2; box=[c-r,c-r,c+r,c+r]
    d.arc(box,0,320,fill="#FFB400",width=w)
    d.rectangle([c,c-w//2,c+r+w//2-1,c+w//2],fill="#FFB400")
    return im.resize((size,size),Image.LANCZOS)
icon(192).save("static/icon-192.png"); icon(512).save("static/icon-512.png")
icon(512,0.75,True).save("static/icon-maskable-512.png")

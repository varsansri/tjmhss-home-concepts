"""Contact sheets of the full-page shots: python tools/sheet.py <slug>"""
import sys; from PIL import Image
for s in sys.argv[1:]:
    a=Image.open(f'_shots/{s}-desk.png').convert('RGB'); h=-(-a.height//3)
    o=Image.new('RGB',(3*700+40,int(h*700/1366)),'#888')
    for i in range(3):
        p=a.crop((0,i*h,1366,min(a.height,(i+1)*h))); o.paste(p.resize((700,int(p.height*700/1366)),Image.LANCZOS),(i*720,0))
    o.save(f'_shots/{s}-sheet.jpg',quality=88)
    a=Image.open(f'_shots/{s}-mob.png').convert('RGB'); n=6; h=-(-a.height//n); o=Image.new('RGB',(n*360,int(h*350/390)),'#888')
    for i in range(n):
        p=a.crop((0,i*h,390,min(a.height,(i+1)*h))); o.paste(p.resize((350,int(p.height*350/390)),Image.LANCZOS),(i*360,0))
    o.save(f'_shots/{s}-msheet.jpg',quality=88)

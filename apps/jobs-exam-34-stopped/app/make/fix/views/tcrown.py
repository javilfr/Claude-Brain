from all import *
S=Image.new('RGB',(1500,760),(200,170,130)); 
for n,st in enumerate(STATES):
    for j in (0,1):
        q=cut(st,3,bool(j)); im=Image.fromarray(np.uint8(np.clip(q,0,1)*255+.5)); bg=Image.new('RGBA',(240,240),((225,190,140,255),(52,62,108,255))[j]); bg.alpha_composite(im.resize((240,240),1)); S.paste(bg.convert('RGB'),(n*250,j*245))
        s=Image.new('RGBA',(180,180),((225,190,140,255),(52,62,108,255))[j]); s.alpha_composite(im); S.paste(s.convert('RGB').resize((60,60),1),(n*100+j*700,500)); S.paste(s.convert('RGB').resize((120,120),1),(n*122+j*745,580))
S.save('/tmp/nora/fix/tmp/crown.png')

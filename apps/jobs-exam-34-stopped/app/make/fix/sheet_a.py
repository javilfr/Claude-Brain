from PIL import Image
import subprocess
g=lambda p:Image.open(p).convert('RGB'); T='/tmp/nora/fix/tmp/'
S=Image.new('RGB',(1560,1640),'white')
S.paste(g(T+'crown.png').crop((0,0,1500,560)).resize((1000,373)),(0,0))
S.paste(g(T+'ss.png').crop((0,615,1580,820)).resize((1000,130)),(0,376)); S.paste(g(T+'ss.png').crop((0,1132,1580,1230)).resize((1000,62)),(0,508))
S.paste(g(T+'m/ground/desk.png').resize((1000,625)),(0,572)); S.paste(g(T+'m/ground/desk-night.png').crop((740,500,1440,900)).resize((752,430)),(0,1200))
S.paste(g(T+'o/phone.png').crop((200,640,780,1688)).resize((555,1003)),(1003,0))
S.paste(g(T+'m/ground/desk.png').crop((860,620,1120,900)).resize((580,625)),(800,1010))
S.save(T+'a.png')

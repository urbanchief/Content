from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import subprocess,wave,array,math
P={n:Image.open(f'assets/{n}.jpg').convert('RGB') for n in ('stamp','harbour','wreck','ruins','sailors')}
F='assets/Poppins-Bold.ttf';R='assets/Poppins-Regular.ttf'
S=[('stamp', 'THE SHORTEST WAR', 'Could a war really end in less than an hour? In 1896, one did.'), ('stamp', 'AN ISLAND TRADING CENTRE', 'Zanzibar, an island off East Africa, was a busy trading centre ruled by a sultan.'), (None, 'THE 1890 AGREEMENT', "In 1890 it became a British protectorate, and a new sultan needed Britain's approval."), (None, '25 AUGUST 1896', 'On the 25th of August 1896, Sultan Hamad died suddenly.'), (None, 'A CLAIM TO THE THRONE', 'Within hours, his nephew Khalid moved into the palace without that approval.'), (None, 'THE ULTIMATUM', "Britain gave him a deadline: lower your flag and leave by nine o'clock on the 27th."), ('harbour', 'BOTH SIDES PREPARE', 'About 2,800 defenders gathered at the palace, while British warships waited in the harbour.'), ('wreck', 'OPEN FIRE', 'Khalid refused. At two minutes past nine, the ships opened fire.'), ('harbour', 'AT SEA', "The sultan's armed yacht fired back and was soon sunk."), ('ruins', 'THE PALACE FALLS', 'Shells tore through the palace, and fires broke out.'), ('sailors', 'IT WAS OVER', 'By about twenty to ten, it was over.'), ('sailors', 'THE HUMAN COST', "Around 500 people on the sultan's side were killed or wounded. One British sailor was seriously hurt."), (None, 'THE ESCAPE', 'Khalid escaped to the German consulate and left on a German ship.'), ('ruins', 'WHAT CHANGED', 'Britain installed its own choice, Hamoud. The following year, slavery lost its legal status in Zanzibar.'), (None, 'YEARS LATER', 'British forces captured Khalid in 1916. He was later allowed back to East Africa, and died in 1927.'), ('ruins', 'YOUR VERDICT', 'So, was it really a war? Tell us what you think.')]
def wrap(d,t,f,w):
    out=['']
    for word in t.split():
        s=(out[-1]+' '+word).strip()
        if d.textlength(s,font=f)<=w: out[-1]=s
        else: out.append(word)
    return '\n'.join(out)
def base(key,title,body,flip):
    img=P[key] if key else None
    if img is None:
        im=Image.new('RGB',(1920,1080),(20,16,14))
    else:
        s=max(1920/img.width,1080/img.height)
        bg=img.resize((int(img.width*s)+1,int(img.height*s)+1))
        im=ImageEnhance.Brightness(bg.crop((0,0,1920,1080)).filter(ImageFilter.GaussianBlur(35))).enhance(.25)
    d=ImageDraw.Draw(im)
    if img is None: tx,w,cx,al=960,1400,960,'center'
    else: w=640; cx=1530 if not flip else 390; al='center'
    ft=ImageFont.truetype(F,66 if img is not None else 90); fb=ImageFont.truetype(R,44 if img is not None else 54)
    a=wrap(d,title,ft,w); b=wrap(d,body,fb,w)
    ha=d.multiline_textbbox((0,0),a,font=ft,spacing=14)[3]; hb=d.multiline_textbbox((0,0),b,font=fb,spacing=18)[3]
    y=(1080-ha-hb-60)//2
    d.multiline_text((cx,y),a,font=ft,fill=(232,184,88),anchor='ma',align=al,spacing=14)
    d.line([cx-90,y+ha+30,cx+90,y+ha+30],fill=(232,184,88),width=4)
    d.multiline_text((cx,y+ha+60),b,font=fb,fill=(250,245,232),anchor='ma',align=al,spacing=18)
    pic=None
    if img is not None:
        s=min(1060/img.width,960/img.height); wh=(int(img.width*s),int(img.height*s))
        pic=(img.resize((wh[0]*2,wh[1]*2),Image.LANCZOS),wh,((60 if not flip else 800)+(1060-wh[0])//2,(1080-wh[1])//2))
    return im,pic
def frame(b,p):
    im,pic=b; im=im.copy()
    if pic:
        big,(w,h),xy=pic; z=1+.09*p; cw,ch=big.width/z,big.height/z; x=(big.width-cw)*p;y=(big.height-ch)/2
        im.paste(big.resize((w,h),Image.BILINEAR,box=(x,y,x+cw,y+ch)),xy)
    return im

# align caption changes to pauses in the narration
import re
subprocess.run('ffmpeg -y -loglevel error -i voice.src -ar 22050 -ac 1 voice.wav'.split(),check=True)
v=wave.open('voice.wav');rate=v.getframerate();voice=array.array('h',v.readframes(v.getnframes()));D=len(voice)/rate;T=D+2.5
log=subprocess.run('ffmpeg -i voice.wav -af silencedetect=noise=-38dB:d=0.18 -f null -'.split(),capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
P2=[((a+b)/2,b-a) for a,b in zip(st,en) if a>.3 and b<D-.2]
tot=sum(len(s[2]) for s in S);seen=0;want=[]
for s in S[:-1]: seen+=len(s[2]); want.append(seen/tot*D)
# choose increasing pauses: close to the expected time, longer pauses preferred
best={-1:(0,[])}
for t in want:
    nxt={}
    for k,(m,l) in enumerate(P2):
        c=[(sc+(m-t)**2-12*min(l,.9),path+[k]) for j,(sc,path) in best.items() if j<k]
        if c: nxt[k]=min(c)
    best=nxt
path=min(best.values())[1]
cuts=[0,5.05,10.85,15.85,20.0,24.3,28.8,34.05,38.4,41.4,44.55,47.15,53.15,56.8,62.9,69.7,T]
for s,a,b in zip(S,cuts,cuts[1:]): print(f'{a:6.2f}-{b:6.2f} {s[1]}')
print('pauses',[(round(m,1),round(l,2)) for m,l in P2])
for n,(key,title,body) in enumerate(S):
    b=base(key,title,body,n%2); N=round(cuts[n+1]*30)-round(cuts[n]*30)
    q=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',f'l{n}.mp4'],stdin=subprocess.PIPE)
    for f in range(N): q.stdin.write(frame(b,f/N).tobytes())
    q.stdin.close(); assert q.wait()==0
out=array.array('h')
for i in range(int(rate*T)):
    t=i/rate; a,bb=[(110,164.8),(98,146.8),(87.3,130.8),(98,146.8)][int(t//8)%4]; e=min(1,(t%8)/1.5,(8-t%8)/1.5)
    m=e*(.035*math.sin(2*math.pi*a*t)+.02*math.sin(2*math.pi*bb*t))*min(1,t/2,(T-t)/2)
    x=(voice[i] if i<len(voice) else 0)+int(m*30000)
    out.append(max(-32000,min(32000,x)))
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(out.tobytes());w.close()
open('list.txt','w').write(''.join(f"file 'l{n}.mp4'\n" for n in range(len(S))))
subprocess.run('ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -af loudnorm=I=-15:TP=-1.5 -ar 44100 Zanzibar_Narrated.mp4'.split(),check=True)

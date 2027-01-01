"""contact sheets of the grey film for the vice-president -> grey/vp_sheet_1.jpg and _2.jpg (shot and time are printed in each picture)"""
import subprocess,json,os,tempfile,glob,shutil
from PIL import Image
C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../bounce/clips/sparkly_footprints')
N=[n for n in range(1,27) if n!=21]
cells=[];f0=0
for i,n in enumerate(N):
    m=len(glob.glob(C+'/grey/segs/%02d/frames/*.png'%i))
    for u in ((0.03,0.35,0.97) if n in (1,4,14,20) else (0.12,0.85)): cells.append((n,f0+min(m-1,int(u*m))))
    f0+=m
print(f0,len(cells))
t=tempfile.mkdtemp()
sel='+'.join('eq(n\\,%d)'%f for _,f in cells)
subprocess.run(['ffmpeg','-v','error','-i',C+'/grey.mp4','-vf',"select='%s'"%sel,'-vsync','0',t+'/%03d.png'],check=True)
ps=sorted(glob.glob(t+'/*.png')); print(len(ps))
w,h=216,384
for k in range(2):
    part=list(zip(cells,ps))[k*27:(k+1)*27]
    im=Image.new('RGB',(9*w,3*h),'white')
    for j,((n,f),p) in enumerate(part):
        im.paste(Image.open(p).resize((w,h)),(j%9*w,j//9*h))
    im.save(C+'/grey/vp_sheet_%d.jpg'%(k+1),quality=86)
shutil.rmtree(t)

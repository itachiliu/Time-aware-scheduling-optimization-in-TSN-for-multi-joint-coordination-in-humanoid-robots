from pathlib import Path
import csv
root=Path(__file__).resolve().parent
with (root/'jcws_gcl.csv').open(encoding='utf-8') as f: rows=list(csv.reader(f))
s,e=[int(z)/1000 for z in rows[2][:2]]
assert (s,e)==(19,34)
o=['''<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="74mm" viewBox="0 0 900 832.5">
<title>多关节反馈的 JCWS 门控配置与发送时序</title>
<desc>离线计算门控列表，配置交换机的两个队列。第 7 帧最晚在 26 微秒入队，19 微秒开门可使 12 帧连续发送。</desc>
<defs>
<pattern id="video" patternUnits="userSpaceOnUse" width="12" height="12"><path d="M-3 3L3 -3 M0 12L12 0 M9 15L15 9" stroke="#444" stroke-width="2"/></pattern>
<marker id="end" viewBox="0 0 12 10" refX="10" refY="5" markerWidth="6" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L12 5L0 10Z"/></marker>
</defs><rect width="900" height="832.5" fill="white"/>
<g font-family="Noto Serif CJK SC,SimSun,Songti SC,sans-serif" fill="#111" text-anchor="middle">''']
def t(x,y,a,sz=30,b=0):
 o.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{700 if b else 400}">{a}</text>')
def box(x,y,w,h,fill='white',sw=2.4,extra=''):
 o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#161616" stroke-width="{sw}" {extra}/>')
def path(d,ar=False,sw=2.5,extra=''):
 o.append(f'<path d="{d}" stroke="#111" fill="none" stroke-width="{sw}" '+('marker-end="url(#end)"' if ar else '')+' '+extra+'/>')
for x,w,a,b,c in [(8,228,'入队时间上界','第 1 组　4 μs','第 2 组 26 μs'),(293,285,'JCWS 离线计算','排序与下界计算','取整与可行性判定'),(635,257,'门控列表','反馈窗 [19, 34) μs','其余时段开视频门')]:
 box(x,7,w,132)
 t(x+w/2,45,a,31,1);path(f'M{x} 60h{w}',False,1.6)
 t(x+w/2,94,b,28); t(x+w/2,128,c,28)
path('M236 73H288',True);path('M578 73H630',True)
path('M720 139V174H605V208',True,2.8,'stroke-dasharray="10 6"')
t(784,183,'配置',27)
box(211,212,496,208,'white',2.2,'stroke-dasharray="10 7"')
t(458,251,'TSN 交换机共享出口',31,1)
for y,a,b,c in [(299,'12 个关节','反馈队列','反馈门'),(380,'相机','视频队列','视频门')]:
 box(8,y-30,159,60);t(87.5,y+10,a,30)
 path(f'M167 {y}H243',True)
 box(248,y-29,183,58);t(339.5,y+10,b)
 path(f'M431 {y}H502',True)
 box(507,y-29,157,58,'white');t(585.5,y+10,c)
 path(f'M664 {y}H738V340')
path('M738 340H778',True)
box(783,282,109,116);t(837.5,351,'主控器')
t(450,467,'（a）离线配置与运行时转发',31)
path('M10 494H890',False,1.4)
for x,fill,a,tx in [(27,'#222','反馈发送',151),(279,'white','反馈窗内空闲',430),(620,'url(#video)','视频门开启',756)]:
 box(x,521,46,26,fill,2);t(tx,544,a,28)
def x(t):return 154+t*21.35
for k in [0,4,11.104,19,26,34]:
 path(f'M{x(k)} 567V728',False,1.7,'stroke-dasharray="5 5" stroke-opacity=".65"')
 t(x(k),758,str(k),28)
for y,name,start in [(577,'宽窗口',0),(666,'JCWS',s)]:
 t(72,y+32,name,31,1)
 box(x(0),y,x(e)-x(0),46)
 if start:box(x(0),y,x(start)-x(0),46,'url(#video)',2)
 cur=start
 for a in [4]*6+[26]*6:
  cur=max(a,cur)
  box(x(cur),y+1,x(cur+1.184)-x(cur),44,'#222',0)
  path(f'M{x(cur)} {y+1}v44',False,1.6,'style="stroke:#fff"')
  cur+=1.184
 if start:assert abs(cur-33.208)<1e-6
 if not start:t(x((11.104+26)/2),y+33,'批间空闲 14.896 μs',28)

t(65,758,'t / μs',28)
t(450,816,'（b）两组反馈均在最晚时刻入队时的发送时序',31)
o.append('</g></svg>')
(root/'figure1.svg').write_text('\n'.join(o),encoding='utf-8')

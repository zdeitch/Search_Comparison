# Authorship and AI use: OpenAI Codex generated this poster draft and layout.
# Run with Python plus reportlab and pypdf. Coordinates are inches from the top left.
from pathlib import Path
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pypdf import PdfReader, PdfWriter, Transformation
root = Path(__file__).resolve().parent
buf = BytesIO()
c = Canvas(buf, pagesize=(2592,1728))
navy, teal, orange = '#153449','#00776D','#B54814'
def text(x,y,s,size=23,b=False,color=navy):
    c.setFillColor(HexColor(color))
    c.setFont('Helvetica-Bold' if b else 'Helvetica',size)
    for j,line in enumerate(s.split('|')):
        c.drawString(72*x,72*(24-y)-j*size*1.30,line.replace('¦','|'))
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x*72,(24-y-h)*72,w*72,h*72,fill=1,stroke=0)
def head(x,y,s):
    text(x,y,s,32,True,teal)
rect(0,0,36,2.85,navy)
text(1.5,1.22,'How much of a road network does A* need to explore?',66,True,'#ffffff')
text(1.54,2.17,'With four farthest-first landmarks, A* expanded 78–81% fewer nodes than Dijkstra on average across three towns.',29,False,'#baf2e7')
text(1.5,3.4,'DICKINSON COLLEGE     /     ARTIFICIAL INTELLIGENCE                                      [Team members]                                               RESEARCH POSTER DRAFT',19,True)
x=1.5
head(x,4.36,'What is a landmark?')
text(x,5.02,'A landmark is a reference vertex. Before searching, we|run Dijkstra from it to every vertex. We save the distances|and reuse them for different starts and destinations.')
rect(x,6.24,10,5.22,'#edf5f5')
text(1.86,6.91,'How far is A from G?',29,True)
text(1.86,7.48,'Numbers on edges are travel costs.',20)
points={'C':(2.8,9.34),'A':(6.3,8.42),'G':(10.1,9.34),'D':(6.3,10.49)}
for a,b in ['CA','AG','CD','DG']:
    c.setStrokeColor(HexColor('#67808a'))
    c.setLineWidth(3)
    c.line(*[u*72 for n in (a,b) for u in (points[n][0],24-points[n][1])])
for n,(u,v) in points.items():
    c.setFillColor(HexColor({'C':navy,'A':teal,'G':orange,'D':'#536d78'}[n]))
    c.circle(u*72,(24-v)*72,27,stroke=0,fill=1)
    text(u-.135,v+.13,n,27,True,'#ffffff')
for u,v,s in [(4.23,8.62,'4'),(8.1,8.62,'10'),(4.2,10.45,'8'),(8.2,10.45,'5')]:
    text(u,v,s,26,True)
text(1.94,9.99,'Landmark',19,True)
text(9.73,10.05,'Goal',19,True,orange)
text(5.63,7.87,'Current',19,True,teal)
text(x,12.15,'From C, the shortest costs to A and G are 4 and 13.|If A could reach G for 8, going via A would cost 12.|That would beat 13. So A needs at least 9.')
text(x,13.94,'Lower bound = ¦13 – 4¦ = 9     Actual cost = 10',28,True,teal)
head(x,15.13,'How A* chooses the next node')
text(x,15.83,'Each landmark gives a lower bound. Take the largest.|For node v, landmark L and destination t,')
text(x+.32,17.06,'h(v) = max over L of ¦d(L,v) – d(L,t)¦',29,True)
text(x,17.78,'A* expands the node with the smallest g(v) + h(v).|Dijkstra uses only the cost so far, g(v). We count a node|when we examine its neighbors and exclude the goal.')
head(x,19.78,'What does preprocessing cost?')
text(x,20.47,'Each landmark adds one full Dijkstra run, a distance|per vertex and another comparison per estimate.|Repeated trips reuse the tables. Fewer expansions|alone cannot establish a runtime improvement.')
head(13,4.36,'How we tested placement')
text(13,5.02,'We sampled 500 ordered trips of at least 500 m per|town. Each strategy used the same trips and 20 seeds.|We doubled the landmark count from 1 to 32.')
text(13,13.32,'Random placement samples distinct nodes. Farthest-first|adds the node farthest by road from its nearest landmark.|Both start at the same node for each seed.',22)
text(13,21.65,'All 360,000 A* searches matched the reference distances.|The comparison above shows one trip, not an average.',22)
head(24.5,4.36,'What changed across towns?')
text(24.5,11.76,'Four farthest-first landmarks reduced the mean from|267 to 52 expansions in Carlisle and 874 to 195 in|Harrisburg. The graph below compares all six counts.',22)
head(24.5,20.34,'Placement mattered')
text(24.5,21.03,'Farthest-first had the lower mean in all three towns at|4, 8, 16 and 32 landmarks. With two in Harrisburg,|random placement won, averaging 310 versus 334.',22)
rect(1.5,22.66,33,.03,teal)
text(1.5,23.22,'Undirected graphs weighted by road length     /     Data © OpenStreetMap contributors via OSMnx     /     Goldberg & Harrelson (2004)     /     AI-assisted code, analysis and design',18)
c.save()
page=PdfReader(buf).pages[0]
for name,x,y in [('placement',13,6.23),('search',13,14.72),('baseline',24.5,4.78),('quantity',24.5,12.92)]:
    chart=PdfReader(root/(name+'.pdf')).pages[0]
    assert (chart.mediabox.width,chart.mediabox.height)==(720,468)
    page.merge_transformed_page(chart,Transformation().translate(x*72,(24-y-6.5)*72))
writer=PdfWriter()
writer.add_page(page)
writer.write(str(root/'Poster.pdf'))

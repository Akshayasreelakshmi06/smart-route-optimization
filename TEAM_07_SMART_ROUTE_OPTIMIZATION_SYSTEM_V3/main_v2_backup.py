import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import heapq
import math

LOCATIONS={'Chennai':(80,80),'Guindy':(210,150),'T Nagar':(360,100),'Adyar':(500,190),'Velachery':(350,300),'Tambaram':(150,390),'Porur':(40,260),'Anna Nagar':(510,70)}
ROADS=[('Chennai','Guindy',8),('Chennai','Porur',11),('Guindy','T Nagar',6),('Guindy','Velachery',9),('T Nagar','Adyar',7),('T Nagar','Anna Nagar',8),('Adyar','Velachery',6),('Velachery','Tambaram',12),('Velachery','Porur',10),('Porur','Tambaram',15),('Anna Nagar','Adyar',13)]

def build_graph():
    g=nx.Graph()
    for n,p in LOCATIONS.items(): g.add_node(n,pos=p)
    for a,b,d in ROADS: g.add_edge(a,b,weight=d)
    return g
G=build_graph()

def heuristic(n,goal):
    x1,y1=LOCATIONS[n]; x2,y2=LOCATIONS[goal]
    return math.hypot(x2-x1,y2-y1)

def a_star(graph,start,goal):
    heap=[(heuristic(start,goal),0,start)]; came={}; score={n:float('inf') for n in graph.nodes}; score[start]=0; visited=set()
    while heap:
        _,_,cur=heapq.heappop(heap)
        if cur in visited: continue
        visited.add(cur)
        if cur==goal:
            path=[cur]
            while cur in came: cur=came[cur]; path.append(cur)
            return path[::-1],score[goal],visited
        for nb in graph.neighbors(cur):
            ng=score[cur]+graph[cur][nb]['weight']
            if ng<score[nb]:
                came[nb]=cur; score[nb]=ng
                heapq.heappush(heap,(ng+heuristic(nb,goal),ng,nb))
    return [],float('inf'),visited

class App:
    def __init__(self,root):
        self.root=root; root.title('Smart Route Optimization System'); root.geometry('1100x760'); root.minsize(900,650); root.configure(bg='#eef3f8')
        s=ttk.Style(); s.theme_use('clam')
        s.configure('Title.TLabel',font=('Segoe UI',24,'bold'),foreground='#17324d',background='#eef3f8')
        s.configure('Sub.TLabel',font=('Segoe UI',10),foreground='#617789',background='#eef3f8')
        s.configure('Card.TFrame',background='white'); s.configure('Card.TLabel',font=('Segoe UI',9,'bold'),foreground='#65798a',background='white'); s.configure('Action.TButton',font=('Segoe UI',10,'bold'),padding=(16,8))
        ttk.Label(root,text='SMART ROUTE OPTIMIZATION SYSTEM',style='Title.TLabel').pack(pady=(20,3))
        ttk.Label(root,text='A* based route planning using graph theory and priority queue',style='Sub.TLabel').pack()
        controls=ttk.Frame(root,style='Card.TFrame'); controls.pack(fill='x',padx=35,pady=15); inner=ttk.Frame(controls,style='Card.TFrame'); inner.pack(fill='x',padx=20,pady=16)
        ttk.Label(inner,text='SOURCE',style='Card.TLabel').grid(row=0,column=0,sticky='w'); ttk.Label(inner,text='DESTINATION',style='Card.TLabel').grid(row=0,column=2,sticky='w')
        self.source=ttk.Combobox(inner,values=list(LOCATIONS),state='readonly',width=20); self.dest=ttk.Combobox(inner,values=list(LOCATIONS),state='readonly',width=20); self.source.grid(row=1,column=0,pady=5); self.dest.grid(row=1,column=2,pady=5); self.source.current(0); self.dest.current(2)
        ttk.Button(inner,text='FIND BEST ROUTE',style='Action.TButton',command=self.find_route).grid(row=1,column=3,padx=20); ttk.Button(inner,text='RESET',command=self.reset).grid(row=1,column=4)
        stats=tk.Frame(root,bg='#eef3f8'); stats.pack(fill='x',padx=35); self.route=self.card(stats,'BEST ROUTE','Select locations'); self.distance=self.card(stats,'TOTAL DISTANCE','-- km'); self.nodes=self.card(stats,'NODES EXPLORED','--')
        for c in (self.route,self.distance,self.nodes): c.pack(side='left',fill='both',expand=True,padx=5)
        frame=tk.Frame(root,bg='white',highlightbackground='#d9e2ea',highlightthickness=1); frame.pack(fill='both',expand=True,padx=35,pady=12); self.canvas=tk.Canvas(frame,bg='#fbfdff',highlightthickness=0); self.canvas.pack(fill='both',expand=True,padx=10,pady=10); self.canvas.bind('<Configure>',lambda e:self.draw_graph())
        ttk.Label(root,text='Algorithm: A*  |  Graph: NetworkX  |  Priority Queue: heapq  |  GUI: Tkinter',style='Sub.TLabel').pack(pady=(0,10)); self.draw_graph()
    def card(self,parent,title,value):
        f=tk.Frame(parent,bg='white',highlightbackground='#d9e2ea',highlightthickness=1); tk.Label(f,text=title,font=('Segoe UI',9,'bold'),fg='#65798a',bg='white').pack(anchor='w',padx=14,pady=(10,2)); v=tk.Label(f,text=value,font=('Segoe UI',11,'bold'),fg='#17324d',bg='white',wraplength=300,justify='left'); v.pack(anchor='w',padx=14,pady=(0,11)); f.value=v; return f
    def pos(self,p):
        w=max(self.canvas.winfo_width(),850); h=max(self.canvas.winfo_height(),420); xs=[p[0] for p in LOCATIONS.values()]; ys=[p[1] for p in LOCATIONS.values()]; return 55+(p[0]-min(xs))/(max(xs)-min(xs))*(w-110),40+(p[1]-min(ys))/(max(ys)-min(ys))*(h-80)
    def draw_graph(self,route=None):
        self.canvas.delete('all'); edges={frozenset((route[i],route[i+1])) for i in range(len(route)-1)} if route else set()
        for a,b,d in ROADS:
            x1,y1=self.pos(LOCATIONS[a]); x2,y2=self.pos(LOCATIONS[b]); active=frozenset((a,b)) in edges; self.canvas.create_line(x1,y1,x2,y2,fill='#e4573d' if active else '#aebdca',width=5 if active else 2); self.canvas.create_text((x1+x2)/2,(y1+y2)/2-8,text=f'{d} km',font=('Segoe UI',8),fill='#607586')
        for name,p in LOCATIONS.items():
            x,y=self.pos(p); fill='#b9d8ed'; outline='#376f99'
            if route and name in route: fill,outline=('#8ed6bd','#187653') if name==route[0] else (('#f3c58e','#b5651d') if name==route[-1] else ('#f2aaa0','#b63b2a'))
            self.canvas.create_oval(x-22,y-22,x+22,y+22,fill=fill,outline=outline,width=2); self.canvas.create_text(x,y,text=name[:2],font=('Segoe UI',9,'bold'),fill='#17324d'); self.canvas.create_text(x,y+34,text=name,font=('Segoe UI',9,'bold'),fill='#41586b')
    def find_route(self):
        a,b=self.source.get(),self.dest.get()
        if a==b: messagebox.showwarning('Invalid Route','Source and destination must be different.'); return
        path,d,visited=a_star(G,a,b); self.route.value.config(text=' → '.join(path) if path else 'No route found'); self.distance.value.config(text=f'{d:g} km' if path else '-- km'); self.nodes.value.config(text=str(len(visited)) if path else '--'); self.draw_graph(path or None)
    def reset(self):
        self.source.current(0); self.dest.current(2); self.route.value.config(text='Select locations'); self.distance.value.config(text='-- km'); self.nodes.value.config(text='--'); self.draw_graph()

if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()

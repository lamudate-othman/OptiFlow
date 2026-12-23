"""Interface de saisie et comparaison des deux plannings."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from optimizer import compare_td2, TD2, DUE, EXAMPLE, SETUPS, optimize, schedule

COLORS = ['#2158a3','#077969','#ab481a','#78499e','#a12b51','#16718a','#526723','#844e31','#425385']


class FlowShopApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FlowShop  •  Gestion de production")
        self.geometry("1020x695")
        self.minsize(820, 665)
        self.count = tk.StringVar(value='4')
        self.setup = tk.BooleanVar()
        self.jobs, self.matrices = [], []
        self.plans = []
        tk.Label(self, text="  FlowShop     /     Ordonnancement M1 → M2",
                 bg='#162d47', fg='white', font=('Arial',16,'bold'), anchor='w', pady=14).pack(fill='x')
        top = ttk.Frame(self, padding=10)
        top.pack(fill='x')
        ttk.Button(top, text="Exemple du rapport", command=self.demo).pack(side='left')
        ttk.Button(top, text='Comparer le TD2', command=self.td2).pack(side='left',padx=10)
        ttk.Button(top, text="Calculer et comparer", command=self.run_optimizer).pack(side='right')
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill='both', expand=True, padx=12, pady=6)
        config, data, setup, result = [ttk.Frame(self.tabs, padding=10) for _ in range(4)]
        for page, title in zip((config,data,setup,result),("Configuration","Durées","Préparations","Résultats")):
            self.tabs.add(page, text='  '+title+'  ')
        ttk.Label(config,text="Nombre de tâches").pack(anchor='w',pady=6)
        ttk.Combobox(config, values=list(range(2,10)),textvariable=self.count,
                     state='readonly',width=8).pack(anchor='w')
        ttk.Checkbutton(config,text="Avec préparations dépendant de la séquence (SDST)",
                        variable=self.setup).pack(anchor='w',pady=14)
        ttk.Label(config,text="Les modifications sont immédiates. Les valeurs masquées restent en mémoire.\n"
                  "Le premier réglage est nul. Sur M2, le réglage attend la sortie de M1.").pack(anchor='w')
        ttk.Button(config,text="Saisir les durées",command=lambda:self.tabs.select(1)).pack(anchor='w',pady=14)
        ttk.Label(data,text="Durées entières positives, dans une même unité de temps.").pack(anchor='w')
        grid = ttk.Frame(data)
        grid.pack(anchor='w',pady=10)
        for k,title in enumerate(("Tâche","M1","M2")):
            ttk.Label(grid,text=title).grid(row=0,column=k)
        for i in range(9):
            self.jobs.append(self.row(grid,i,EXAMPLE[i] if i<4 else (3,4)))
        ttk.Label(setup,text="Ligne = tâche précédente    •    Colonne = tâche suivante    •    Entiers ≥ 0").pack(anchor='w')
        book = ttk.Notebook(setup)
        book.pack(fill='both',expand=True,pady=8)
        for m in range(2):
            page = ttk.Frame(book,padding=8)
            book.add(page,text=f" Machine M{m+1} ")
            for j in range(9):
                ttk.Label(page,text=f"J{j+1}").grid(row=0,column=j+1)
            self.matrices.append([self.row(page,i,[0]*9,True) for i in range(9)])
        self.grids = [grid]+list(book.winfo_children())
        self.summary = ttk.Label(result,font=('Arial',11,'bold'))
        self.summary.pack(anchor='w')
        self.canvas = tk.Canvas(result,bg='white',height=300,highlightthickness=0)
        self.canvas.pack(fill='both',expand=True,pady=8)
        self.canvas.bind('<Configure>', self.draw)
        ttk.Label(result,text="Gris = préparation     •     Couleur = traitement     •     Blanc = attente").pack(side='left')
        ttk.Button(result,text="Exporter les horaires CSV",command=self.export).pack(side='right')
        for var in (self.setup,self.count):
            var.trace_add('write',self.refresh)
        self.refresh()

    def row(self,parent,i,values,matrix=False):
        ttk.Label(parent,text=f'J{i+1}').grid(row=i+1,column=0,padx=6)
        cells = []
        for j,value in enumerate(values):
            var = tk.StringVar(value=str(value))
            var.trace_add('write',self.invalidate)
            e = ttk.Entry(parent,textvariable=var,width=5 if matrix else 15,justify='center')
            if matrix and i==j:
                e.configure(state='disabled')
            e.grid(row=i+1,column=j+1,padx=4,pady=3)
            cells.append(var)
        return cells

    def invalidate(self,*args):
        self.plans = []
        self.tabs.tab(3,state='disabled')

    def refresh(self,*args):
        self.invalidate()
        n = int(self.count.get())
        self.tabs.tab(2,state='normal' if self.setup.get() else 'disabled')
        for grid in self.grids:
            for w in grid.winfo_children():
                w.grid()
                pos = w.grid_info()
                if int(pos['row'])>n or int(pos['column'])>n:
                    w.grid_remove()

    def demo(self):
        if not messagebox.askyesno("Exemple","Remplacer la saisie par les données du rapport ?"):
            return
        self.count.set('4')
        self.setup.set(True)
        for i,pair in enumerate(EXAMPLE):
            for v,x in zip(self.jobs[i],pair):
                v.set(str(x))
        for grid,values in zip(self.matrices,SETUPS):
            for i,row in enumerate(grid):
                for j,v in enumerate(row):
                    v.set(str(values[i][j] if max(i,j)<4 else 0))
        self.run_optimizer()

    def read_inputs(self):
        n = int(self.count.get())
        jobs = []
        for i,row in enumerate(self.jobs[:n]):
            a,b = (int(v.get()) for v in row)
            if min(a,b)<1:
                raise ValueError
            jobs.append((f'J{i+1}',a,b))
        if not self.setup.get():
            return jobs,None
        matrices = []
        for grid in self.matrices:
            matrix = {(a[0],b[0]):int(grid[i][j].get()) for i,a in enumerate(jobs)
                      for j,b in enumerate(jobs)}
            if min(matrix.values())<0:
                raise ValueError
            matrices.append(matrix)
        return jobs,matrices

    def run_optimizer(self):
        try:
            jobs,m = self.read_inputs()
        except ValueError:
            messagebox.showerror("Saisie","Durées entières strictement positives et réglages entiers ≥ 0 requis.")
            return
        order,method = optimize(jobs,m)
        self.plans = [schedule(seq,m) for seq in (jobs,order)]
        a,b = [plan[1] for plan in self.plans]
        seq = ' → '.join(j[0] for j in order)
        self.summary.config(text=f"{method}    |    {seq}\nCmax  {a} → {b}     Gain  {a-b}  ({100*(a-b)/a:.2f} %)")
        self.tabs.tab(3,state='normal')
        self.tabs.select(3)
        self.after_idle(self.draw)

    def draw(self,event=None):
        c = self.canvas
        c.delete('all')
        if not self.plans:
            return
        width = c.winfo_width()-100
        scale = width/self.plans[0][1]
        for k,(ops,end) in enumerate(self.plans):
            y = 18+k*145
            c.create_text(12,y,anchor='w',text=('Initial' if k==0 else 'Optimal')+f'    Cmax = {end}')
            for t in range(0,self.plans[0][1]+1,max(1,(self.plans[0][1]+9)//10)):
                x = 60+t*scale
                c.create_line(x,y+16,x,y+91,fill='#e2e8f0')
                c.create_text(x,y+103,text=str(t))
            for machine in (1,2):
                top = y+20+(machine-1)*37
                c.create_text(28,top+15,text=f'M{machine}')
                for op in ops:
                    a,b,d = [60+t*scale for t in op[machine]]
                    if b>a:
                        c.create_rectangle(a,top,b,top+30,fill='#97a5b6',outline='white')
                    c.create_rectangle(b,top,d,top+30,fill=COLORS[int(op[0][1:])-1],outline='white')
                    if d-b>23:
                        c.create_text((b+d)/2,top+15,text=op[0],fill='white')

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')])
        if not path:
            return
        try:
            with open(path,'w',encoding='utf-8-sig',newline='') as f:
                w = csv.writer(f,delimiter=';')
                w.writerow(['Plan','Tâche','Machine','Début préparation','Début traitement','Fin','Cmax'])
                for label,(ops,end) in zip(('Initial','Optimal'),self.plans):
                    for name,m1,m2 in ops:
                        for machine,step in zip(('M1','M2'),(m1,m2)):
                            w.writerow([label,name,machine,*step,end])
        except OSError as exc:
            messagebox.showerror("Export",str(exc))

    def td2(self):
        win = tk.Toplevel(self)
        win.title('TD2 • Atelier à deux machines')
        body = ttk.Frame(win,padding=15)
        body.pack(fill='both',expand=True)
        ttk.Label(body,text='TD2    /    Données fixes du sujet, sans préparation',
                  font=('Arial',13,'bold')).pack(anchor='w')
        def line(title,values):
            text = f'{title:<11}' + ''.join(f'{str(v):>5}' for v in values)
            ttk.Label(body,text=text,font='TkFixedFont').pack(anchor='w')
        line('Tâche',[a for a,b,c in TD2])
        line('M1',[b for a,b,c in TD2])
        line('M2',[c for a,b,c in TD2])
        line('Échéance',DUE.values())
        for rule,ops,end,tft,tt in compare_td2():
            ttk.Separator(body).pack(fill='x',pady=7)
            ttk.Label(body,text=f'{rule}     Cmax = {end}     TFT = {tft}     TT = {tt}',
                      font=('Arial',11,'bold')).pack(anchor='w')
            line('Ordre',[a for a,b,c in ops])
            line('Fin M1',[b[2] for a,b,c in ops])
            line('Fin M2',[c[2] for a,b,c in ops])
            line('Retard',[max(0,c[2]-DUE[a]) for a,b,c in ops])
        ttk.Label(body,text='LPT • En cas d’égalité, J4 précède J3 comme dans le corrigé.').pack(pady=8)

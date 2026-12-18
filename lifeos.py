"""LifeOS — local desktop planner. Python 3.10+, standard library only."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3, json, os, uuid, datetime as dt, calendar, shutil
from pathlib import Path

APPDIR=Path(os.environ.get('LOCALAPPDATA', Path.home()/'.local'/'share'))/'LifeOS'
APPDIR.mkdir(parents=True,exist_ok=True)
TODAY=lambda: dt.date.today()
def iso(d): return d.isoformat()
def parse(s): return dt.date.fromisoformat(s)
def uid(): return uuid.uuid4().hex
AREAS=['Career','Health','Finance','Learning','Relationships','Lifestyle','Wellness','Growth']

class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, kind TEXT NOT NULL, data TEXT NOT NULL)')
        self.db.execute('CREATE INDEX IF NOT EXISTS kind_idx ON items(kind)')
        self.db.execute('CREATE TABLE IF NOT EXISTS logs (kind TEXT, item_id TEXT, period TEXT, data TEXT NOT NULL, PRIMARY KEY(kind,item_id,period), FOREIGN KEY(item_id) REFERENCES items(id) ON DELETE CASCADE)')
        self.db.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)'); self.db.commit()
    def all(self,kind): return [dict(json.loads(d),id=i) for i,d in self.db.execute('SELECT id,data FROM items WHERE kind=? ORDER BY rowid',(kind,))]
    def put(self,kind,data):
        data=dict(data); i=data.pop('id',uid()); self.db.execute('INSERT INTO items VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data',(i,kind,json.dumps(data))); self.db.commit(); return i
    def delete(self,i): self.db.execute('DELETE FROM items WHERE id=?',(i,)); self.db.commit()
    def log(self,k,i,p,default=None):
        r=self.db.execute('SELECT data FROM logs WHERE kind=? AND item_id=? AND period=?',(k,i,p)).fetchone(); return json.loads(r[0]) if r else default
    def setlog(self,k,i,p,v): self.db.execute('INSERT INTO logs VALUES(?,?,?,?) ON CONFLICT(kind,item_id,period) DO UPDATE SET data=excluded.data',(k,i,p,json.dumps(v))); self.db.commit()
    def logs(self,k,i=None):
        q='SELECT item_id,period,data FROM logs WHERE kind=?'; args=[k]
        if i: q+=' AND item_id=?'; args.append(i)
        return [(a,b,json.loads(c)) for a,b,c in self.db.execute(q,args)]
    def setting(self,k,d):
        r=self.db.execute('SELECT value FROM settings WHERE key=?',(k,)).fetchone(); return json.loads(r[0]) if r else d
    def set(self,k,v): self.db.execute('INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(k,json.dumps(v))); self.db.commit()
    def export(self): return {'items':[{'id':i,'kind':k,'data':json.loads(d)} for i,k,d in self.db.execute('SELECT * FROM items')], 'logs':[{'kind':k,'item_id':i,'period':p,'data':json.loads(d)} for k,i,p,d in self.db.execute('SELECT * FROM logs')], 'settings':{k:json.loads(v) for k,v in self.db.execute('SELECT * FROM settings')}}

LIGHT=dict(bg='#F5F2EB',panel='#FFFEFA',side='#302B27',sidefg='#EDE6DA',fg='#302B27',muted='#736C63',accent='#597E70',soft='#E1E9DF',blue='#DCE7EF',line='#E5E0D6',danger='#A44646')
DARK=dict(bg='#242725',panel='#303532',side='#191C1A',sidefg='#E9E5DC',fg='#F0EEE6',muted='#B6BBB2',accent='#91B8A4',soft='#3C5146',blue='#364A5A',line='#444C46',danger='#F29D9D')
class App:
    def __init__(self,root,store):
        self.root=root; self.s=store; self.page='Home'; self.day=TODAY(); self.week=False; self.year=TODAY().year; self.dark=self.s.setting('dark',False); self.p=DARK if self.dark else LIGHT
        root.title('LifeOS | Your personal workspace'); root.geometry('1220x800'); root.minsize(850,600); root.option_add('*Font','{Segoe UI} 10'); root.protocol('WM_DELETE_WINDOW',self.close)
        self.render()
    def close(self): self.s.db.close(); self.root.destroy()
    def frame(self,parent,bg=None,**kw): return tk.Frame(parent,bg=bg or self.p['bg'],**kw)
    def label(self,parent,text='',size=11,bold=False,color=None,bg=None,**kw): return tk.Label(parent,text=text,bg=bg or parent.cget('bg'),fg=color or self.p['fg'],font=('Segoe UI',size,'bold' if bold else 'normal'),**kw)
    def button(self,parent,text,cmd,primary=False,**kw):
        return tk.Button(parent,text=text,command=cmd,bg=self.p['accent'] if primary else self.p['soft'],fg=('#192A22' if self.dark else 'white') if primary else self.p['fg'],activebackground=self.p['blue'],activeforeground=self.p['fg'],relief='flat',bd=0,padx=12,pady=7,cursor='hand2',**kw)
    def card(self,parent,title=None):
        outer=self.frame(parent,self.p['panel'],highlightbackground=self.p['line'],highlightthickness=1); outer.pack(fill='x',pady=(0,12)); inner=self.frame(outer,self.p['panel']); inner.pack(fill='both',expand=True,padx=16,pady=14)
        if title: self.label(inner,title,13,True).pack(anchor='w',pady=(0,10))
        return inner
    def line(self,parent): self.frame(parent,self.p['line'],height=1).pack(fill='x',pady=6)
    def text(self,parent,text): self.label(parent,text,color=self.p['muted'],wraplength=770,justify='left').pack(anchor='w',pady=3)
    def nav(self,page): self.page=page; self.render()
    def render(self):
        for w in self.root.winfo_children(): w.destroy()
        self.p=DARK if self.dark else LIGHT; self.root.configure(bg=self.p['bg'])
        sidebar=self.frame(self.root,self.p['side'],width=202); sidebar.pack(side='left',fill='y'); sidebar.pack_propagate(False)
        self.label(sidebar,'lifeOS.',25,True,self.p['sidefg']).pack(anchor='w',padx=22,pady=(22,3)); self.label(sidebar,'YOUR PERSONAL SPACE',8,False,'#BEB3A4').pack(anchor='w',padx=23,pady=(0,17))
        for group,pages in [('WORKSPACE',['Home','Plan','Habits','Routines','Projects','Notes','Reset']),('VISION',['Your Year','Goals','Bucket List']),('LIFESTYLE',['Workouts','Meals','Money','Library','Learning','Travel','Household','People','Challenges'])]:
            self.label(sidebar,group,8,True,'#BEB3A4').pack(anchor='w',padx=22,pady=(8,2))
            for name in pages:
                active=self.page==name
                tk.Button(sidebar,text=name,anchor='w',command=lambda n=name:self.nav(n),bg='#DCE7EF' if active else self.p['side'],fg='#283B43' if active else self.p['sidefg'],activebackground='#DCE7EF',activeforeground='#283B43',relief='flat',bd=0,padx=17,pady=2,cursor='hand2',font=('Segoe UI',10,'bold' if active else 'normal')).pack(fill='x',padx=9,pady=1)
        tk.Button(sidebar,text='Settings',anchor='w',command=lambda:self.nav('Settings'),bg=self.p['side'],fg=self.p['sidefg'],relief='flat',bd=0,padx=19,pady=6).pack(side='bottom',fill='x',padx=8,pady=8)
        main=self.frame(self.root); main.pack(side='left',fill='both',expand=True)
        top=self.frame(main); top.pack(fill='x',padx=26,pady=(16,5)); quick=tk.Entry(top,bg=self.p['panel'],fg=self.p['fg'],insertbackground=self.p['fg'],relief='flat',font=('Segoe UI',11)); quick.pack(side='left',fill='x',expand=True,ipady=8); quick.insert(0,'');
        self.label(top,'Quick capture',9,color=self.p['muted']).pack(side='left',padx=8)
        def capture():
            if quick.get().strip(): self.s.put('task',{'title':quick.get().strip(),'date':'','time':'','end':'','priority':'Normal','done':False,'goal':'','amount':0}); self.render()
        quick.bind('<Return>',lambda e:capture()); self.button(top,'+ Inbox',capture).pack(side='left')
        canvas=tk.Canvas(main,bg=self.p['bg'],highlightthickness=0); sb=ttk.Scrollbar(main,orient='vertical',command=canvas.yview); sb.pack(side='right',fill='y'); canvas.pack(fill='both',expand=True); canvas.configure(yscrollcommand=sb.set)
        body=self.frame(canvas); window=canvas.create_window((0,0),window=body,anchor='nw'); body.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind('<Configure>',lambda e:canvas.itemconfigure(window,width=e.width)); canvas.bind('<Enter>',lambda e:canvas.bind_all('<MouseWheel>',lambda ev:canvas.yview_scroll(int(-ev.delta/120),'units'))); canvas.bind('<Leave>',lambda e:canvas.unbind_all('<MouseWheel>'))
        self.body=self.frame(body); self.body.pack(fill='both',expand=True,padx=26,pady=18)
        self.label(self.body,self.page,27,True).pack(anchor='w'); self.label(self.body,{'Home':TODAY().strftime('%A, %d %B %Y'),'Plan':'Make space for what matters.','Habits':'Small actions, repeated.','Routines':'Create rhythms that support you.','Goals':'Turn intentions into action.','Your Year':'A wider view of your life.'}.get(self.page,'Your space, your pace.'),11,color=self.p['muted']).pack(anchor='w',pady=(3,18))
        fn={'Home':self.home,'Plan':self.plan,'Habits':self.habits,'Routines':self.routines,'Goals':self.goals,'Notes':self.notes,'Reset':self.reset,'Your Year':self.yearpage,'Workouts':self.workouts,'Money':self.money,'Settings':self.settings}.get(self.page,self.collection); fn()
    def dialog(self,title,fields,save,initial=None):
        initial=initial or {}; win=tk.Toplevel(self.root); win.title(title); win.transient(self.root); win.grab_set(); win.configure(bg=self.p['panel']); win.geometry('490x'+str(min(750,150+len(fields)*72+sum(45 for _,_,k,_ in fields if k=='text')))); area=self.frame(win,self.p['panel']); area.pack(fill='both',expand=True,padx=22,pady=15); widgets={}
        for key,label,kind,default in fields:
            self.label(area,label,10,True).pack(anchor='w',pady=(4,3)); val=initial.get(key,default)
            if kind=='text':
                w=tk.Text(area,height=4,bg=self.p['bg'],fg=self.p['fg'],insertbackground=self.p['fg'],relief='flat',wrap='word'); w.insert('1.0',str(val)); w.pack(fill='x'); widgets[key]=lambda w=w:w.get('1.0','end-1c')
            else:
                v=tk.StringVar(value=str(val)); w=ttk.Combobox(area,textvariable=v,values=kind,state='readonly') if isinstance(kind,list) else ttk.Entry(area,textvariable=v); w.pack(fill='x',ipady=4); widgets[key]=v.get
        def submit():
            try: save({k:v() for k,v in widgets.items()}); win.destroy(); self.render()
            except (ValueError,TypeError) as e: messagebox.showerror('Check your input',str(e),parent=win)
        self.button(area,'Save',submit,True).pack(anchor='e',pady=12)
    def delete(self,i):
        if messagebox.askyesno('Delete','Delete this item and its associated logs?'): self.s.delete(i); self.render()
    def actions(self,row,edit,delete):
        self.button(row,'Edit',edit).pack(side='right',padx=3); self.button(row,'Delete',delete).pack(side='right',padx=3)
    def toggle_task(self,t):
        t=dict(t); t['done']=not t.get('done',False); t['completed']=iso(TODAY()) if t['done'] else ''; self.s.put('task',t); self.render()
    def taskform(self,t=None):
        t=t or {}; gs=self.s.all('goal'); opts=['']+[g['title']+' ['+g['id'][:8]+']' for g in gs]; init=dict(t); init['goal_choice']=next((o for o,g in zip(opts[1:],gs) if g['id']==t.get('goal')),'')
        def save(d):
            if not d['title'].strip(): raise ValueError('Enter a title.')
            if d['date']: parse(d['date'])
            for k in ['time','end']:
                if d[k]: dt.datetime.strptime(d[k],'%H:%M')
            if d['end'] and (not d['time'] or d['end']<=d['time']): raise ValueError('End must be after start (HH:MM).')
            d['amount']=float(d['amount'] or 0)
            if not 0<=d['amount']<1e12: raise ValueError('Contribution must be non-negative and finite.')
            d['goal']=next((g['id'] for o,g in zip(opts[1:],gs) if o==d['goal_choice']),''); d.pop('goal_choice'); self.s.put('task',dict(t,**d))
        self.dialog('Task / time block',[('title','Task','entry',''),('date','Date YYYY-MM-DD (blank = inbox)','entry',iso(self.day)),('time','Start HH:MM (optional)','entry',''),('end','End HH:MM (optional)','entry',''),('priority','Priority',['Normal','Top','Low'],'Normal'),('goal_choice','Linked goal',opts,''),('amount','Goal contribution when complete','entry',0)],save,init)
    def taskrow(self,c,t):
        r=self.frame(c,c.cget('bg')); r.pack(fill='x',pady=3); v=tk.BooleanVar(value=t.get('done',False)); tk.Checkbutton(r,variable=v,command=lambda:self.toggle_task(t),bg=r.cget('bg'),activebackground=r.cget('bg'),selectcolor=self.p['soft']).pack(side='left'); text=(t.get('time','')+'  ' if t.get('time') else '')+t['title']+('  ★' if t.get('priority')=='Top' else ''); self.label(r,text,10,color=self.p['muted'] if t.get('done') else self.p['fg'],wraplength=470,justify='left').pack(side='left'); self.actions(r,lambda:self.taskform(t),lambda:self.delete(t['id']))
    def daybar(self):
        r=self.frame(self.body); r.pack(fill='x',pady=(0,12)); self.button(r,'‹',lambda:self.shift(-7 if self.page in ('Workouts','Reset') or (self.page=='Plan' and self.week) else -1)).pack(side='left'); self.label(r,self.day.strftime('%a, %d %b %Y'),13,True).pack(side='left',padx=12); self.button(r,'›',lambda:self.shift(7 if self.page in ('Workouts','Reset') or (self.page=='Plan' and self.week) else 1)).pack(side='left'); self.button(r,'Today',lambda:self.setday(TODAY())).pack(side='left',padx=8); return r
    def shift(self,n): self.setday(self.day+dt.timedelta(days=n))
    def setday(self,d): self.day=d; self.render()
    def plan(self):
        r=self.daybar(); self.button(r,'Week' if not self.week else 'Day',self.toggleweek).pack(side='left'); self.button(r,'+ Task / block',self.taskform,True).pack(side='right')
        tasks=self.s.all('task'); start=self.day-dt.timedelta(days=self.day.weekday()) if self.week else self.day
        for i in range(7 if self.week else 1):
            d=start+dt.timedelta(days=i); items=[t for t in tasks if t.get('date')==iso(d)]; c=self.card(self.body,d.strftime('%A · %d %B') if self.week else 'Today’s plan · priorities & schedule');
            for t in sorted(items,key=lambda t:(t.get('priority')!='Top',t.get('time') or '99:99')): self.taskrow(c,t)
            if not items: self.text(c,'Nothing scheduled. Add a task or time block.')
        c=self.card(self.body,'Inbox · unscheduled'); inbox=[t for t in tasks if not t.get('date')];
        for t in inbox: self.taskrow(c,t)
        if not inbox:self.text(c,'Your inbox is clear.')
    def toggleweek(self): self.week=not self.week; self.render()
    def eligible(self,h,d): return d>=parse(h.get('start',iso(TODAY()))) and (h.get('frequency','Daily')=='Daily' or d.weekday()<5)
    def habitdone(self,h,d): return float(self.s.log('habit',h['id'],iso(d),0))>=float(h.get('target',1))
    def streak(self,h,d):
        count=0; d=min(d,TODAY());
        if self.eligible(h,d) and not self.habitdone(h,d): d-=dt.timedelta(days=1)
        start=parse(h.get('start',iso(TODAY())))
        while d>=start:
            if self.eligible(h,d):
                if not self.habitdone(h,d): break
                count+=1
            d-=dt.timedelta(days=1)
        return count
    def habitform(self,h=None):
        h=h or {}
        def save(d):
            if not d['title'].strip(): raise ValueError('Enter a habit name.')
            d['target']=float(d['target']);
            if not 0<d['target']<1e12: raise ValueError('Target must be positive and finite.')
            parse(d['start']); self.s.put('habit',dict(h,**d))
        self.dialog('Habit',[('title','Habit name','entry',''),('frequency','Frequency',['Daily','Weekdays'],'Daily'),('target','Daily target (1 for checkbox)','entry',1),('unit','Unit (e.g. pages, minutes)','entry','times'),('start','Start date YYYY-MM-DD','entry',iso(TODAY()))],save,h)
    def habitrow(self,c,h,d):
        r=self.frame(c,c.cget('bg')); r.pack(fill='x',pady=4); val=self.s.log('habit',h['id'],iso(d),0); target=float(h.get('target',1)); eligible=self.eligible(h,d) and d<=TODAY()
        def toggle(): self.s.setlog('habit',h['id'],iso(d),0 if self.habitdone(h,d) else target); self.render()
        self.button(r,'✓' if self.habitdone(h,d) else '○',toggle if eligible else lambda:None).pack(side='left',padx=(0,8)); self.label(r,h['title'],11,True).pack(side='left'); self.label(r,f'  {val:g}/{target:g} {h.get("unit","")} · {self.streak(h,d)} streak' if isinstance(val,(int,float)) else '',9,color=self.p['muted']).pack(side='left')
        if eligible:
            def log():
                def save(x):
                    v=float(x['v']);
                    if not 0<=v<1e12: raise ValueError('Enter a non-negative finite amount.')
                    self.s.setlog('habit',h['id'],iso(d),v)
                self.dialog('Log habit',[('v','Amount','entry',val)],save)
            self.button(r,'Log',log).pack(side='right',padx=3)
        else:self.label(r,'Not scheduled',9,color=self.p['muted']).pack(side='right')
        self.actions(r,lambda:self.habitform(h),lambda:self.delete(h['id']))
    def habits(self):
        r=self.daybar(); self.button(r,'+ Habit',self.habitform,True).pack(side='right'); c=self.card(self.body,'Daily check-in'); hs=self.s.all('habit')
        for h in hs:self.habitrow(c,h,self.day)
        if not hs:self.text(c,'Create a habit to start building your history.')
        c=self.card(self.body,'Last 12 weeks · completion'); self.heatmap(c,TODAY()-dt.timedelta(days=83),84)
    def routineform(self,r=None):
        r=r or {}
        def save(d):
            if not d['title'].strip():raise ValueError('Enter a routine name.')
            old={x['title']:x['id'] for x in r.get('steps',[])}; titles=[x.strip() for x in d.pop('lines').splitlines() if x.strip()]
            if not titles or len(set(titles))!=len(titles):raise ValueError('Enter unique checklist steps, one per line.')
            d['steps']=[{'id':old.get(x,uid()),'title':x} for x in titles]; self.s.put('routine',dict(r,**d))
        self.dialog('Routine',[('title','Routine name','entry',''),('frequency','Reset schedule',['Daily','Weekly','Monthly'],'Daily'),('lines','Checklist steps, one per line','text','')],save,dict(r,lines='\n'.join(x['title'] for x in r.get('steps',[]))))
    def period(self,r,d):
        f=r.get('frequency'); return iso(d-dt.timedelta(days=d.weekday())) if f=='Weekly' else d.strftime('%Y-%m') if f=='Monthly' else iso(d)
    def routinecard(self,parent,r,d):
        c=self.card(parent,r['title']+' · '+r.get('frequency','Daily')); p=self.period(r,d); done=self.s.log('routine',r['id'],p,[]); self.text(c,f'{sum(x["id"] in done for x in r["steps"])} of {len(r["steps"])} steps · period {p}')
        for x in r['steps']:
            v=tk.BooleanVar(value=x['id'] in done)
            def change(x=x):
                cur=self.s.log('routine',r['id'],p,[]); cur=[z for z in cur if z!=x['id']] if x['id'] in cur else cur+[x['id']]; self.s.setlog('routine',r['id'],p,cur); self.render()
            tk.Checkbutton(c,text=x['title'],variable=v,command=change,bg=c.cget('bg'),fg=self.p['fg'],activebackground=c.cget('bg'),activeforeground=self.p['fg'],selectcolor=self.p['soft'],anchor='w').pack(fill='x')
        bar=self.frame(c,c.cget('bg'));bar.pack(fill='x');self.actions(bar,lambda:self.routineform(r),lambda:self.delete(r['id']))
    def routines(self):
        r=self.daybar(); self.button(r,'+ Routine',self.routineform,True).pack(side='right'); rs=self.s.all('routine')
        for x in rs:self.routinecard(self.body,x,self.day)
        if not rs:self.text(self.body,'Add morning, evening or weekly reset routines.')
    def goalform(self,g=None):
        g=g or {}
        def save(d):
            if not d['title'].strip():raise ValueError('Enter a goal title.')
            d['target']=float(d['target']); d['base']=float(d['base']);
            if not 0<d['target']<1e12 or not 0<=d['base']<1e12:raise ValueError('Target must be positive; manual progress non-negative.')
            if d['deadline']:parse(d['deadline'])
            self.s.put('goal',dict(g,**d))
        self.dialog('Goal',[('title','Goal title','entry',''),('area','Life area',AREAS,'Career'),('target','Target amount (1 for yes/no)','entry',100),('base','Manual progress (excludes linked tasks)','entry',0),('unit','Unit','entry','%'),('deadline','Deadline YYYY-MM-DD','entry','')],save,g)
    def goalvalue(self,g): return float(g.get('base',0))+sum(float(t.get('amount',0)) for t in self.s.all('task') if t.get('goal')==g['id'] and t.get('done'))
    def progress(self,c,v):
        bar=self.frame(c,self.p['line'],height=8);bar.pack(fill='x',pady=6); bar.pack_propagate(False); f=self.frame(bar,self.p['accent']); f.place(relwidth=min(1,max(0,v)),relheight=1)
    def goalcard(self,parent,g,actions=True):
        c=self.card(parent,g['title']); value=self.goalvalue(g); target=float(g['target']); self.text(c,f'{g.get("area", "")}  ·  {value:g} / {target:g} {g.get("unit", "")}  ·  {value/target:.0%}'+('  ·  Due '+g['deadline'] if g.get('deadline') else '')); self.progress(c,value/target)
        if actions:
            for m in [t for t in self.s.all('task') if t.get('goal')==g['id']]:self.taskrow(c,m)
            r=self.frame(c,c.cget('bg'));r.pack(fill='x'); self.button(r,'+ Milestone task',lambda:self.taskform({'goal':g['id'],'amount':1})).pack(side='left'); self.actions(r,lambda:self.goalform(g),lambda:self.delete(g['id']))
    def goals(self):
        self.button(self.body,'+ Goal',self.goalform,True).pack(anchor='e',pady=(0,10)); gs=self.s.all('goal')
        for g in gs:self.goalcard(self.body,g)
        if not gs:self.text(self.body,'Set a measurable goal, then connect tasks to it.')
    def heatmap(self,c,start,n):
        hs=self.s.all('habit'); logs={(i,p):v for i,p,v in self.s.logs('habit')}; cols=(n+6)//7; w= max(360,cols*13+50); cv=tk.Canvas(c,width=w,height=128,bg=c.cget('bg'),highlightthickness=0,scrollregion=(0,0,w,128)); cv.pack(fill='x'); colors=['#E4E7E5','#CBDCD3','#A5C3B3','#709F89','#407763'];
        for i in range(n):
            d=start+dt.timedelta(days=i); elig=[h for h in hs if self.eligible(h,d) and d<=TODAY()]; rate=sum(float(logs.get((h['id'],iso(d)),0))>=float(h['target']) for h in elig)/len(elig) if elig else 0; x=30+(i//7)*13;y=24+(i%7)*13
            cv.create_rectangle(x,y,x+10,y+10,fill=colors[min(4,int(rate*4+.01))],outline='')
            if i==0 or (d.day<=7 and i%7==0):cv.create_text(x,10,text=d.strftime('%b'),anchor='w',fill=self.p['muted'],font=('Segoe UI',8))
        if cols>28:
            sb=ttk.Scrollbar(c,orient='horizontal',command=cv.xview); sb.pack(fill='x');cv.configure(xscrollcommand=sb.set)
        self.text(c,'Pale = no completed scheduled habits; dark = all scheduled habits completed.')
    def home(self):
        self.label(self.body,'Good '+('morning' if dt.datetime.now().hour<12 else 'afternoon' if dt.datetime.now().hour<18 else 'evening')+', '+self.s.setting('name','Prerak')+'.',21,True).pack(anchor='w',pady=(0,14))
        ts=[t for t in self.s.all('task') if t.get('date')==iso(TODAY())]; hs=[h for h in self.s.all('habit') if self.eligible(h,TODAY())]; gs=self.s.all('goal'); grid=self.frame(self.body); grid.pack(fill='x',pady=(0,12))
        for i,(name,value,detail) in enumerate([('TASKS',f'{sum(t.get("done",False) for t in ts)}/{len(ts)}','Today'),('HABITS',f'{sum(self.habitdone(h,TODAY()) for h in hs)}/{len(hs)}','Today'),('GOALS',str(len(gs)),'Tracked')]):
            grid.columnconfigure(i,weight=1); cell=self.frame(grid,self.p['soft'] if i!=1 else self.p['blue']);cell.grid(row=0,column=i,sticky='nsew',padx=4);self.label(cell,name,9,True).pack(anchor='w',padx=15,pady=(12,3));self.label(cell,value,25,True).pack(anchor='w',padx=15);self.label(cell,detail,9,color=self.p['muted']).pack(anchor='w',padx=15,pady=(0,12))
        c=self.card(self.body,'Today · top priorities & schedule');
        for t in sorted(ts,key=lambda x:(x.get('priority')!='Top',x.get('time') or '99:99')):self.taskrow(c,t)
        self.button(c,'+ Add task',lambda:self.taskform({'date':iso(TODAY())}),True).pack(anchor='w',pady=6)
        c=self.card(self.body,'Today’s habits');
        for h in hs:self.habitrow(c,h,TODAY())
        if not hs:self.text(c,'No habits scheduled today.');self.button(c,'Create a habit',self.habitform).pack(anchor='w')
        for g in gs[:3]:self.goalcard(self.body,g,False)
    def noteform(self,n=None):
        n=n or {}
        def save(d):
            if not d['title'].strip():raise ValueError('Enter a note title.')
            self.s.put('note',dict(n,**d,updated=dt.datetime.now().isoformat(timespec='minutes')))
        self.dialog('Note',[('title','Title','entry',''),('tags','Tags (comma-separated)','entry',''),('content','Note','text','')],save,n)
    def notes(self):
        bar=self.frame(self.body);bar.pack(fill='x',pady=(0,12)); q=tk.StringVar();ttk.Entry(bar,textvariable=q).pack(side='left',fill='x',expand=True,ipady=4);self.button(bar,'+ Note',self.noteform,True).pack(side='right',padx=5);holder=self.frame(self.body);holder.pack(fill='x')
        def search(*_):
            for w in holder.winfo_children():w.destroy()
            for n in reversed(self.s.all('note')):
                if q.get().lower() not in ' '.join([n['title'],n.get('tags',''),n.get('content','')]).lower():continue
                c=self.card(holder,n['title']);self.text(c,n.get('tags',''));self.label(c,n.get('content',''),wraplength=720,justify='left').pack(anchor='w',pady=4); r=self.frame(c,c.cget('bg'));r.pack(fill='x');self.actions(r,lambda n=n:self.noteform(n),lambda n=n:self.delete(n['id']))
        q.trace_add('write',search);search()
    def weekly(self,d):
        start=d-dt.timedelta(days=d.weekday());end=start+dt.timedelta(days=6); ts=[t for t in self.s.all('task') if t.get('date') and iso(start)<=t['date']<=iso(min(end,TODAY()))]; hs=self.s.all('habit'); eligible=[(h,start+dt.timedelta(days=i)) for i in range(7) for h in hs if start+dt.timedelta(days=i)<=TODAY() and self.eligible(h,start+dt.timedelta(days=i))];return start,end,ts,eligible
    def reset(self):
        self.daybar(); start,end,ts,eligible=self.weekly(self.day); c=self.card(self.body,f'Weekly reset · {start:%d %b} – {end:%d %b}'); self.text(c,f'Tasks: {sum(t.get("done",False) for t in ts)}/{len(ts)} · Habits: {sum(self.habitdone(h,d) for h,d in eligible)}/{len(eligible)}'); saved=self.s.setting('review:'+iso(start),{}); widgets={}
        for key,title in [('wins','What went well?'),('improve','What can improve?'),('next','What matters next week?')]:
            self.label(c,title,11,True).pack(anchor='w',pady=(8,3)); t=tk.Text(c,height=3,bg=self.p['bg'],fg=self.p['fg'],insertbackground=self.p['fg'],relief='flat',wrap='word');t.insert('1.0',saved.get(key,''));t.pack(fill='x');widgets[key]=t
        scores=self.s.setting('scores:'+iso(start),{a:5 for a in AREAS}); v={}; wheel=self.card(self.body,'Wheel of life · self reflection'); self.text(wheel,'Rate satisfaction from 1 to 10. These are personal reflections, not objective health scores.')
        for a in AREAS:
            r=self.frame(wheel,wheel.cget('bg'));r.pack(fill='x');self.label(r,a,10,width=15,anchor='w').pack(side='left'); v[a]=tk.IntVar(value=scores.get(a,5));tk.Scale(r,from_=1,to=10,orient='horizontal',variable=v[a],bg=r.cget('bg'),fg=self.p['fg'],highlightthickness=0,troughcolor=self.p['soft']).pack(side='left',fill='x',expand=True)
        def save():self.s.set('review:'+iso(start),{k:t.get('1.0','end-1c') for k,t in widgets.items()});self.s.set('scores:'+iso(start),{a:x.get() for a,x in v.items()});messagebox.showinfo('Saved','Your weekly reflection is saved.')
        self.button(self.body,'Save weekly reset',save,True).pack(anchor='e')
    def yearpage(self):
        bar=self.frame(self.body);bar.pack(fill='x');self.button(bar,'‹',lambda:self.changeyear(-1)).pack(side='left');self.label(bar,str(self.year),17,True).pack(side='left',padx=15);self.button(bar,'›',lambda:self.changeyear(1)).pack(side='left');c=self.card(self.body,'Annual habit heatmap');self.heatmap(c,dt.date(self.year,1,1),366 if calendar.isleap(self.year) else 365)
        c=self.card(self.body,'Life wheel · latest saved review'); dates=[k for k in self.s.export()['settings'] if k.startswith('scores:'+str(self.year))]; scores=self.s.setting(max(dates),{}) if dates else {}; import math
        cv=tk.Canvas(c,width=510,height=340,bg=c.cget('bg'),highlightthickness=0);cv.pack(anchor='w');cx,cy=250,165
        for i,a in enumerate(AREAS):
            start=90-i*45;rad=110*int(scores.get(a,0))/10
            cv.create_arc(cx-110,cy-110,cx+110,cy+110,start=start-45,extent=45,style='pieslice',outline=self.p['line'],fill=self.p['bg']);
            if rad:cv.create_arc(cx-rad,cy-rad,cx+rad,cy+rad,start=start-45,extent=45,fill=self.p['accent'],outline=c.cget('bg'))
            angle=math.radians(start-22.5);cv.create_text(cx+143*math.cos(angle),cy-143*math.sin(angle),text=a+' '+str(scores.get(a,'—')),fill=self.p['fg'],font=('Segoe UI',9))
        if not scores:self.text(c,'Complete a weekly reset to populate your life wheel.')
        for g in self.s.all('goal'):self.goalcard(self.body,g,False)
    def changeyear(self,n):self.year=max(1900,min(2100,self.year+n));self.render()
    def workoutform(self,w=None):
        w=w or {}
        def save(d):
            if not d['title'].strip():raise ValueError('Enter workout title.')
            parse(d['date']);d['minutes']=int(d['minutes']);
            if not 0<=d['minutes']<=1440:raise ValueError('Minutes must be between 0 and 1440.')
            self.s.put('workout',dict(w,**d))
        self.dialog('Workout',[('title','Workout name','entry',''),('date','Date YYYY-MM-DD','entry',iso(self.day)),('category','Type',['Strength','Cardio','Mobility','Other'],'Strength'),('minutes','Minutes','entry',45),('status','Status',['Planned','Done'],'Planned'),('notes','Exercises / sets / reps','text','')],save,w)
    def workouts(self):
        bar=self.daybar();self.button(bar,'+ Workout',self.workoutform,True).pack(side='right');start=self.day-dt.timedelta(days=self.day.weekday()); ws=[w for w in self.s.all('workout') if iso(start)<=w['date']<=iso(start+dt.timedelta(days=6))];c=self.card(self.body,'Weekly training');self.text(c,f'{sum(w["status"]=="Done" for w in ws)} of {len(ws)} sessions done · {sum(w["minutes"] for w in ws if w["status"]=="Done")} minutes completed')
        for i in range(7):
            d=start+dt.timedelta(days=i);c=self.card(self.body,d.strftime('%A · %d %B')); day=[w for w in ws if w['date']==iso(d)]
            for w in day:
                r=self.frame(c,c.cget('bg'));r.pack(fill='x');self.label(r,f'{w["title"]} · {w["minutes"]} min · {w["status"]}',10).pack(side='left');self.actions(r,lambda w=w:self.workoutform(w),lambda w=w:self.delete(w['id']));self.text(c,w.get('notes',''))
            if not day:self.text(c,'Rest / no session planned.')
    def money(self):
        rows=self.s.all('money');month=self.day.strftime('%Y-%m');data=[r for r in rows if r['date'].startswith(month)];income=sum(r['amount'] for r in data if r['type']=='Income');expense=sum(r['amount'] for r in data if r['type']=='Expense');
        def form(r=None):
            r=r or {}
            def save(d):
                if not d['title'].strip():raise ValueError('Enter a description.')
                parse(d['date']);d['amount']=float(d['amount']);
                if not 0<d['amount']<1e12:raise ValueError('Amount must be positive and finite.')
                self.s.put('money',dict(r,**d))
            self.dialog('Transaction',[('title','Description','entry',''),('date','Date YYYY-MM-DD','entry',iso(self.day)),('type','Type',['Expense','Income'],'Expense'),('amount','Amount INR','entry',0),('category','Category','entry','General')],save,r)
        bar=self.frame(self.body);bar.pack(fill='x',pady=(0,10));self.button(bar,'‹ Month',lambda:self.monthshift(-1)).pack(side='left');self.label(bar,self.day.strftime('%B %Y'),13,True).pack(side='left',padx=10);self.button(bar,'Month ›',lambda:self.monthshift(1)).pack(side='left');self.button(bar,'+ Transaction',form,True).pack(side='right');c=self.card(self.body,'Monthly cash flow');self.text(c,f'Income ₹{income:,.2f}   ·   Expenses ₹{expense:,.2f}   ·   Balance ₹{income-expense:,.2f}')
        c=self.card(self.body,'Transactions');
        for r in sorted(data,key=lambda x:x['date'],reverse=True):
            line=self.frame(c,c.cget('bg'));line.pack(fill='x',pady=3);self.label(line,f'{r["date"]} · {r["title"]} · {r["type"]} ₹{r["amount"]:,.2f}',10).pack(side='left');self.actions(line,lambda r=r:form(r),lambda r=r:self.delete(r['id']))
    def monthshift(self,n):
        y,m=divmod(self.day.year*12+self.day.month-1+n,12);self.setday(dt.date(y,m+1,1))
    def collection(self):
        page=self.page; kind='collection:'+page; specs={'Projects':('Project','Milestones / next steps'),'Bucket List':('Experience','Details / motivation'),'Meals':('Meal','Ingredients / meal plan'),'Library':('Book','Author / reading notes'),'Learning':('Course or skill','Resources / study notes'),'Travel':('Trip','Itinerary / budget notes'),'Household':('Chore','Instructions'),'People':('Person','Contact notes / occasion'),'Challenges':('Challenge','Rules / daily plan')}; title,details=specs.get(page,('Item','Details'))
        def form(item=None):
            item=item or {}
            def save(d):
                if not d['title'].strip():raise ValueError('Enter a title.')
                if d['date']:parse(d['date'])
                self.s.put(kind,dict(item,**d))
            self.dialog(title,[('title',title,'entry',''),('date','Target / event date YYYY-MM-DD (optional)','entry',''),('status','Status',['Planned','In progress','Done'],'Planned'),('details',details,'text','')],save,item)
        self.button(self.body,'+ '+title,form,True).pack(anchor='e',pady=(0,12)); rows=self.s.all(kind)
        for item in rows:
            c=self.card(self.body,item['title']);self.text(c,item['status']+(' · '+item['date'] if item.get('date') else ''));self.text(c,item.get('details',''));r=self.frame(c,c.cget('bg'));r.pack(fill='x');self.actions(r,lambda item=item:form(item),lambda item=item:self.delete(item['id']))
        if not rows:self.text(self.body,'Create your first '+title.lower()+'. This is a lightweight personal collection.')
    def settings(self):
        c=self.card(self.body,'Preferences'); name=tk.StringVar(value=self.s.setting('name','Prerak'));self.label(c,'Display name',10,True).pack(anchor='w');ttk.Entry(c,textvariable=name).pack(fill='x',pady=6);self.button(c,'Save name',lambda:(self.s.set('name',name.get().strip() or 'Prerak'),self.render())).pack(anchor='w');self.button(c,'Switch to light mode' if self.dark else 'Switch to dark mode',self.theme).pack(anchor='w',pady=6)
        c=self.card(self.body,'Local data');self.text(c,'Your database stays on this computer. Back up regularly. Database and exported notes are not encrypted.');self.text(c,str(APPDIR/'lifeos.db'))
        def export():
            path=filedialog.asksaveasfilename(defaultextension='.json',initialfile='lifeos-export.json',filetypes=[('JSON','*.json')]);
            if path:
                try:Path(path).write_text(json.dumps(self.s.export(),indent=2,ensure_ascii=False),encoding='utf-8');messagebox.showinfo('Exported','Data exported.')
                except OSError as e:messagebox.showerror('Export failed',str(e))
        def backup():
            path=filedialog.asksaveasfilename(defaultextension='.db',initialfile='lifeos-backup.db',filetypes=[('SQLite database','*.db')]);
            if path:
                try:
                    if Path(path).resolve()==(APPDIR/'lifeos.db').resolve():raise ValueError('Choose a different location.')
                    with sqlite3.connect(path) as dst:self.s.db.backup(dst)
                    messagebox.showinfo('Backed up','Database backup created.')
                except (OSError,sqlite3.Error,ValueError) as e:messagebox.showerror('Backup failed',str(e))
        self.button(c,'Export JSON',export).pack(anchor='w',pady=5);self.button(c,'Back up SQLite database',backup).pack(anchor='w',pady=5)
        self.text(c,'LifeOS v2.0 · Local personal edition · no account or internet required.')
    def theme(self):self.dark=not self.dark;self.s.set('dark',self.dark);self.render()

# Version 2 desktop presentation layer; the v1 Store schema is unchanged.
class DesktopV2(App):
    def __init__(self,root,store):
        self.shell=None; self.last_page=None; self.motion=None; self.selected_task=None
        self.habit_filter='All habits'; self.goal_filter='All areas'; self.photos=[]
        super().__init__(root,store)
        root.title('LifeOS 2.0 — Personal Edition'); root.geometry('1320x850'); root.minsize(920,650)
    def label(self,parent,text='',size=11,bold=False,color=None,bg=None,**kw):
        return tk.Label(parent,text=text,bg=bg or parent.cget('bg'),fg=color or self.p['fg'],font=('Georgia' if size>=23 else 'Segoe UI',size,'bold' if bold else 'normal'),**kw)
    def close(self):
        if self.motion is not None:
            self.root.after_cancel(self.motion);self.motion=None
        super().close()
    def nav(self,page):
        if page==self.page:return
        self.page=page;self.selected_task=None;self.render()
    def render(self):
        changed=self.last_page!=self.page; self.p=DARK if self.dark else LIGHT
        if self.motion is not None:
            self.root.after_cancel(self.motion);self.motion=None
        if self.shell is None or self.shell_theme!=self.dark:
            for w in self.root.winfo_children():w.destroy()
            self.root.configure(bg=self.p['bg']); self.shell_theme=self.dark
            self.shell=self.frame(self.root,self.p['side'],width=195);self.shell.pack(side='left',fill='y');self.shell.pack_propagate(False)
            self.label(self.shell,'lifeOS.',27,True,self.p['sidefg']).pack(anchor='w',padx=18,pady=(20,0));self.label(self.shell,'PERSONAL EDITION  /  02',8,color='#BEB3A4').pack(anchor='w',padx=18,pady=(0,12))
            sc=tk.Canvas(self.shell,bg=self.p['side'],highlightthickness=0,width=190);sc.pack(fill='both',expand=True);menu=self.frame(sc,self.p['side']);mw=sc.create_window(0,0,window=menu,anchor='nw');menu.bind('<Configure>',lambda e:sc.configure(scrollregion=sc.bbox('all')));sc.bind('<Configure>',lambda e:sc.itemconfigure(mw,width=e.width));sc.bind('<Enter>',lambda e:sc.bind_all('<MouseWheel>',lambda ev:sc.yview_scroll(-int(ev.delta/120),'units')));sc.bind('<Leave>',lambda e:sc.unbind_all('<MouseWheel>'))
            self.navbuttons={}
            groups=[('WORKSPACE',['Home','Plan','Habits','Routines','Projects','Notes','Reset']),('VISION',['Your Year','Goals','Bucket List']),('SELF-CARE',['Challenges','Workouts','Meals']),('LIFESTYLE',['Money','Library','Learning','Travel','Household','People'])]
            symbols=['⌂','▦','✓','↻','▣','≡','↶','◉','◎','☆','◇','＋','◌','₹','▤','▧','↗','⌂','♧']; j=0
            for group,names in groups:
                self.label(menu,group,8,True,'#BEB3A4').pack(anchor='w',padx=18,pady=(8,3))
                for name in names:
                    b=tk.Button(menu,text=f'{symbols[j]}   {name}',anchor='w',command=lambda n=name:self.nav(n),relief='flat',bd=0,highlightthickness=0,padx=12,pady=3,cursor='hand2',font=('Segoe UI',10));b.pack(fill='x',padx=9,pady=1);self.navbuttons[name]=b;j+=1
            b=tk.Button(self.shell,text='⚙   Settings',anchor='w',command=lambda:self.nav('Settings'),relief='flat',bd=0,highlightthickness=0,padx=12,pady=7);b.pack(side='bottom',fill='x',padx=9,pady=8);self.navbuttons['Settings']=b
            self.main=self.frame(self.root);self.main.pack(side='left',fill='both',expand=True)
            top=self.frame(self.main);top.pack(fill='x',padx=24,pady=(17,8));self.quick=tk.Entry(top,bg=self.p['panel'],fg=self.p['fg'],insertbackground=self.p['fg'],relief='flat',font=('Segoe UI',11));self.quick.pack(side='left',fill='x',expand=True,ipady=9);self.label(top,'Quick capture',9,color=self.p['muted']).pack(side='left',padx=10)
            def capture(event=None):
                if self.quick.get().strip():self.s.put('task',{'title':self.quick.get().strip(),'date':'','time':'','end':'','priority':'Normal','done':False,'goal':'','amount':0});self.quick.delete(0,'end');self.render()
            self.quick.bind('<Return>',capture);self.button(top,'+ Inbox',capture).pack(side='left');self.button(top,'Light' if self.dark else 'Dark',self.theme).pack(side='left',padx=5)
            self.canvas=tk.Canvas(self.main,bg=self.p['bg'],highlightthickness=0);sb=ttk.Scrollbar(self.main,orient='vertical',command=self.canvas.yview);sb.pack(side='right',fill='y');self.canvas.pack(fill='both',expand=True);self.canvas.configure(yscrollcommand=sb.set)
            self.canvas.bind('<Configure>',lambda e:self.canvas.itemconfigure(self.window,width=e.width) if hasattr(self,'window') else None)
            self.canvas.bind('<Enter>',lambda e:self.canvas.bind_all('<MouseWheel>',lambda ev:self.canvas.yview_scroll(-int(ev.delta/120),'units')));self.canvas.bind('<Leave>',lambda e:self.canvas.unbind_all('<MouseWheel>'))
            self.root.bind('<Control-k>',lambda e:self.quick.focus_set());self.root.bind('<Control-n>',lambda e:self.taskform())
            self.pageframe=None
        y=self.canvas.yview()[0] if not changed else 0
        for name,b in self.navbuttons.items():
            active=name==self.page;b.configure(bg=self.p['blue'] if active else self.p['side'],fg=self.p['fg'] if active and self.dark else '#283B43' if active else self.p['sidefg'],activebackground=self.p['blue'],activeforeground=self.p['fg'])
        if self.pageframe is not None:self.pageframe.destroy();self.canvas.delete('page')
        self.photos=[];self.pageframe=self.frame(self.canvas);self.window=self.canvas.create_window(0,0,window=self.pageframe,anchor='nw',width=max(1,self.canvas.winfo_width()),tags='page')
        self.pageframe.bind('<Configure>',lambda e:self.canvas.configure(scrollregion=(0,0,max(self.canvas.winfo_width(),1),max(self.pageframe.winfo_reqheight(),self.canvas.winfo_height()))))
        self.body=self.frame(self.pageframe);self.body.pack(fill='both',expand=True,padx=24,pady=16)
        self.label(self.body,self.page,28,True).pack(anchor='w');self.label(self.body,{'Plan':'Everything for the week in one place.','Routines':'Small rituals, repeated with intention.','Your Year':'See the bigger picture.','Goals':'Three to five is plenty. Small steps count.','Workouts':'Make movement a part of your week.','Home':TODAY().strftime('%A, %d %B %Y')}.get(self.page,'Your space, your pace.'),11,color=self.p['muted']).pack(anchor='w',pady=(3,16))
        {'Home':self.home,'Plan':self.plan,'Habits':self.habits,'Routines':self.routines,'Goals':self.goals,'Notes':self.notes,'Reset':self.reset,'Your Year':self.yearpage,'Workouts':self.workouts,'Money':self.money,'Settings':self.settings}.get(self.page,self.collection)()
        self.root.update_idletasks();self.canvas.yview_moveto(y);self.last_page=self.page
        if changed and self.s.setting('motion',True):
            win=self.window
            def tick(i=0):
                if not self.canvas.winfo_exists() or win!=self.window:return
                self.canvas.coords(win,round(24*(1-i/8)**3),0)
                if i<8:self.motion=self.root.after(15,lambda:tick(i+1))
                else:self.motion=None
            tick()
    def button(self,parent,text,cmd,primary=False,**kw):
        b=super().button(parent,text,cmd,primary,**kw);base=b.cget('bg');b.bind('<Enter>',lambda e:b.configure(bg=self.p['blue']));b.bind('<Leave>',lambda e:b.configure(bg=base));return b
    def gridcards(self,parent,count=2):
        g=self.frame(parent);g.pack(fill='x',pady=(0,10));
        for i in range(count):g.columnconfigure(i,weight=1,uniform='cards')
        return g
    def tile(self,g,i,title,value,sub='',cols=3):
        f=self.frame(g,self.p['blue'] if i%2 else self.p['soft']);f.grid(row=i//cols,column=i%cols,sticky='nsew',padx=4,pady=4);self.label(f,title.upper(),9,True).pack(anchor='w',padx=12,pady=(10,2));self.label(f,str(value),23,True).pack(anchor='w',padx=12);self.label(f,sub,9,color=self.p['muted']).pack(anchor='w',padx=12,pady=(0,10))
    def bars(self,parent,values,labels,suffix=''):
        cv=tk.Canvas(parent,height=168,bg=parent.cget('bg'),highlightthickness=0);cv.pack(fill='x');
        def draw(e=None):
            cv.delete('all');w=max(cv.winfo_width(),250);step=(w-20)/len(values);peak=max([1]+values)
            for i,(v,label) in enumerate(zip(values,labels)):
                x=10+step*(i+.5);height=104*v/peak;bw=min(30,step*.44);cv.create_rectangle(x-bw/2,130-height,x+bw/2,130,fill=self.p['accent'],outline='');cv.create_text(x,120-height,text=f'{v:g}{suffix}',fill=self.p['muted'],font=('Segoe UI',9));cv.create_text(x,146,text=label,fill=self.p['muted'],font=('Segoe UI',9))
        cv.bind('<Configure>',draw)
    @staticmethod
    def minutes(value):
        h,m=map(int,value.split(':'));return h*60+m
    @staticmethod
    def clock(value):return f'{value//60:02d}:{value%60:02d}'
    def move_task(self,t,day,minute):
        duration=self.minutes(t['end'])-self.minutes(t['time']) if t.get('time') and t.get('end') else 30
        duration=max(15,min(1439,duration));minute=max(0,min((1439-duration)//15*15,minute//15*15));self.s.put('task',dict(t,date=iso(day),time=self.clock(minute),end=self.clock(minute+duration)));self.selected_task=None;self.render()
    def plan(self):
        r=self.daybar();self.button(r,'Day view' if self.week else 'Week view',self.toggleweek).pack(side='left');self.button(r,'+ Task',self.taskform,True).pack(side='right')
        tasks=self.s.all('task');start=self.day-dt.timedelta(days=self.day.weekday()) if self.week else self.day;days=[start+dt.timedelta(days=i) for i in range(7 if self.week else 1)];dates={iso(d) for d in days};scheduled=[t for t in tasks if t.get('date') in dates and t.get('time')];unscheduled=[t for t in tasks if t.get('date') in dates and not t.get('time')];inbox=[t for t in tasks if not t.get('date')]
        layout=self.frame(self.body);layout.pack(fill='both',expand=True);layout.columnconfigure(0,weight=3);layout.columnconfigure(1,weight=1,minsize=245)
        left=self.frame(layout);left.grid(row=0,column=0,sticky='nsew',padx=(0,10));right=self.frame(layout);right.grid(row=0,column=1,sticky='nsew');c=self.card(left,'THE WEEK’S SCHEDULE' if self.week else 'THE DAY’S SCHEDULE');self.text(c,'Drag blocks to reschedule • Select an inbox task, then click a time • Double-click a block to edit')
        early=min([360]+[self.minutes(t['time'])//60*60 for t in scheduled]);late=max([1320]+[min(1440,((self.minutes(t.get('end') or t['time'])+59)//60+1)*60) for t in scheduled]);scale=.72;hh=36;gutter=47;H=int(hh+(late-early)*scale+10);cv=tk.Canvas(c,height=min(630,H),bg=c.cget('bg'),highlightthickness=0);scroll=ttk.Scrollbar(c,orient='vertical',command=cv.yview);scroll.pack(side='right',fill='y');cv.pack(fill='both',expand=True);cv.configure(yscrollcommand=scroll.set);self.drag=None;self.calendar_canvas=cv
        def point(x,y):
            lane=max(0,min(len(days)-1,int((x-gutter)/max(1,(cv.winfo_width()-gutter-3)/len(days)))));minute=round((early+(y-hh)/scale)/15)*15;return days[lane],max(0,min(1425,minute))
        def drop(e):
            if self.drag:
                t,x,y=self.drag;self.drag=None
                if abs(e.x-x)+abs(e.y-y)>5:
                    d,_=point(e.x,cv.canvasy(e.y));minute=self.minutes(t['time'])+round((e.y-y)/scale/15)*15;self.move_task(t,d,minute)
            elif self.selected_task:self.move_task(self.selected_task,*point(e.x,cv.canvasy(e.y)))
        def drag(e):
            if self.drag:
                t,_,_=self.drag;cv.delete('ghost');d,_=point(e.x,cv.canvasy(e.y));m=max(0,min(1425,self.minutes(t['time'])+round((e.y-self.drag[2])/scale/15)*15));cv.create_text(max(gutter+40,e.x),cv.canvasy(e.y),text=f'{d:%a} {self.clock(m)}',fill=self.p['accent'],font=('Segoe UI',12,'bold'),tags='ghost')
        def draw(e=None):
            cv.delete('all');w=max(cv.winfo_width(),250);col=(w-gutter-3)/len(days);cv.configure(scrollregion=(0,0,w,H));
            for i,d in enumerate(days):
                x=gutter+i*col;cv.create_rectangle(x,0,x+col,hh,fill=self.p['soft'] if d==TODAY() else self.p['bg'],outline=self.p['line']);cv.create_text(x+col/2,hh/2,text=d.strftime('%a %d'),font=('Segoe UI',9,'bold'),fill=self.p['fg']);cv.create_line(x,hh,x,H,fill=self.p['line'])
            for m in range(early,late+1,60):
                y=hh+(m-early)*scale;cv.create_line(gutter,y,w,y,fill=self.p['line']);cv.create_text(2,y+2,text=self.clock(m),anchor='nw',fill=self.p['muted'],font=('Segoe UI',8))
            for t in scheduled:
                i=days.index(parse(t['date']));a=self.minutes(t['time']);b=self.minutes(t['end']) if t.get('end') else a+30;x=gutter+i*col+3;y=hh+(a-early)*scale;h=max(22,(b-a)*scale);tag='task_'+t['id'];color=self.p['soft'] if t.get('done') else self.p['blue'];cv.create_rectangle(x,y,x+col-6,y+h,fill=color,outline=self.p['line'],tags=tag);cv.create_text(x+5,y+4,text=t['title'][:max(4,int(col/7))],anchor='nw',fill=self.p['fg'],font=('Segoe UI',9,'bold'),tags=tag)
                if h>=34:cv.create_text(x+5,y+19,text=t['time']+' – '+self.clock(min(1439,b)),anchor='nw',fill=self.p['muted'],font=('Segoe UI',8),tags=tag)
                cv.tag_bind(tag,'<ButtonPress-1>',lambda ev,t=t:setattr(self,'drag',(t,ev.x,ev.y)));cv.tag_bind(tag,'<Double-Button-1>',lambda ev,t=t:(setattr(self,'drag',None),self.taskform(t)));cv.tag_bind(tag,'<Button-3>',lambda ev,t=t:self.taskform(t))
        cv.bind('<Configure>',draw);cv.bind('<ButtonRelease-1>',drop);cv.bind('<B1-Motion>',drag);cv.bind('<Button-1>',lambda e:None,add='+')
        for title,rows in [('TOP PRIORITIES',[t for t in tasks if t.get('date') in dates and t.get('priority')=='Top']),('TASKS',unscheduled+scheduled),('INBOX',inbox)]:
            c=self.card(right,title)
            if not rows:self.text(c,'Nothing here yet.')
            for t in rows:
                line=self.frame(c,c.cget('bg'));line.pack(fill='x',pady=3);self.button(line,'✓' if t.get('done') else '○',lambda t=t:self.toggle_task(t)).pack(side='left');b=self.label(line,t['title'],10,wraplength=155,justify='left',anchor='w',cursor='hand2');b.pack(side='left',fill='x',expand=True,padx=4);b.bind('<Button-1>',lambda e,t=t:self.taskform(t));self.button(line,'→',lambda t=t:self.select_for_schedule(t)).pack(side='right');
                if t.get('time'):self.label(c,t['time']+'  '+t.get('date',''),8,color=self.p['muted']).pack(anchor='w',padx=40)
            if title=='INBOX':self.button(c,'+ Capture',lambda:self.taskform({'date':''})).pack(anchor='w',pady=5)
        self.schedule_hint=self.label(left,'Select → beside a task to place it on the timeline.',9,color=self.p['muted']);self.schedule_hint.pack(anchor='w')
    def select_for_schedule(self,t):
        self.selected_task=t;self.schedule_hint.configure(text='Placing: '+t['title']+' — click a free time on the calendar.');self.calendar_canvas.configure(cursor='crosshair')
    def routines(self):
        r=self.daybar();self.button(r,'+ Routine',self.routineform,True).pack(side='right');rs=self.s.all('routine');g=self.gridcards(self.body,3)
        for i,x in enumerate(rs):
            f=self.frame(g);f.grid(row=i//3,column=i%3,sticky='nsew',padx=4);self.routinecard(f,x,self.day)
        if not rs:self.text(self.body,'Create morning, evening and weekly checklists.')
        start=self.day-dt.timedelta(days=self.day.weekday());days=[start+dt.timedelta(days=i) for i in range(7)];daily=[r for r in rs if r.get('frequency','Daily')=='Daily'];vals=[sum(len(self.s.log('routine',r['id'],iso(d),[])) for r in daily) for d in days];c=self.card(self.body,'HOW IT’S GOING · DAILY ROUTINE STEPS');g=self.gridcards(c);self.tile(g,0,'Best day',days[vals.index(max(vals))].strftime('%a') if any(vals) else '—',f'{max(vals)} steps');self.tile(g,1,'Completed',sum(vals),'steps this week');self.tile(g,2,'Daily routines',len(daily),'active');self.bars(c,vals,[d.strftime('%a') for d in days])
    def workouts(self):
        r=self.daybar();self.button(r,'+ Workout',self.workoutform,True).pack(side='right');start=self.day-dt.timedelta(days=self.day.weekday());days=[start+dt.timedelta(days=i) for i in range(7)];ws=[w for w in self.s.all('workout') if iso(start)<=w['date']<=iso(days[-1])];done=[w for w in ws if w['status']=='Done'];g=self.gridcards(self.body,7)
        for i,d in enumerate(days):
            f=self.frame(g,self.p['panel'],highlightthickness=1,highlightbackground=self.p['line']);f.grid(row=0,column=i,sticky='nsew',padx=2);self.label(f,d.strftime('%a %d'),10,True).pack(anchor='w',padx=7,pady=7)
            for w in [w for w in ws if w['date']==iso(d)]:
                self.button(f,'✓' if w['status']=='Done' else '○',lambda w=w:(self.s.put('workout',dict(w,status='Planned' if w['status']=='Done' else 'Done')),self.render())).pack(anchor='w',padx=5);b=self.label(f,w['title'],10,True,wraplength=95,justify='left',cursor='hand2');b.pack(anchor='w',padx=5);b.bind('<Button-1>',lambda e,w=w:self.workoutform(w));self.label(f,f'{w["minutes"]} min',9,color=self.p['muted']).pack(anchor='w',padx=5)
            self.button(f,'+ Add',lambda d=d:self.workoutform({'date':iso(d)})).pack(anchor='w',padx=5,pady=8)
        c=self.card(self.body,'HOW IT’S GOING');g=self.gridcards(c);mins=sum(w['minutes'] for w in done);self.tile(g,0,'Done',f'{len(done)}/{len(ws)}','sessions');self.tile(g,1,'Time moved',f'{mins//60}h {mins%60}m','completed');self.tile(g,2,'Active days',len({w['date'] for w in done}),'this week');self.bars(c,[sum(w['minutes'] for w in done if w['date']==iso(d)) for d in days],[d.strftime('%a') for d in days],'m')
        c=self.card(self.body,'YOUR WORKOUTS')
        for w in ws:
            self.label(c,w['title']+' · '+w['category'],11,True).pack(anchor='w');self.text(c,w.get('notes',''));r=self.frame(c,c.cget('bg'));r.pack(fill='x');self.actions(r,lambda w=w:self.workoutform(w),lambda w=w:self.delete(w['id']))
    def image_bytes(self):
        path=filedialog.askopenfilename(filetypes=[('Images','*.png *.gif *.jpg *.jpeg *.webp'),('All files','*.*')]);
        if not path:return None
        try:
            import base64
            if Path(path).stat().st_size>20*1024*1024:raise ValueError('Choose an image under 20 MB.')
            # Tk supports PNG/GIF directly. Pillow enables common photo formats and resizing.
            try:
                from PIL import Image
                import io
                with Image.open(path) as im:
                    im.thumbnail((900,600));buf=io.BytesIO();im.convert('RGB').save(buf,format='PNG');raw=buf.getvalue()
            except ImportError:
                if Path(path).suffix.lower() not in ('.png','.gif'):raise ValueError('Use PNG/GIF, or install Pillow for JPEG/WebP.')
                raw=Path(path).read_bytes();tk.PhotoImage(data=base64.b64encode(raw).decode())
            return base64.b64encode(raw).decode()
        except (OSError,ValueError,tk.TclError) as e:messagebox.showerror('Image not imported',str(e));return None
    def show_image(self,parent,data,width=260,height=130):
        if not data:return
        try:
            try:
                from PIL import Image,ImageTk
                import io,base64
                im=Image.open(io.BytesIO(base64.b64decode(data)));im.thumbnail((width,height));photo=ImageTk.PhotoImage(im)
            except ImportError:
                photo=tk.PhotoImage(data=data);factor=max(1,(photo.width()+width-1)//width,(photo.height()+height-1)//height);photo=photo.subsample(factor,factor)
            self.photos.append(photo);tk.Label(parent,image=photo,bg=parent.cget('bg'),bd=0).pack(anchor='w',pady=(0,8))
        except Exception:self.text(parent,'Image unavailable.')
    def goalcover(self,g):
        img=self.image_bytes()
        if img:self.s.put('goal',dict(g,cover=img));self.render()
    def goals(self):
        bar=self.frame(self.body);bar.pack(fill='x',pady=(0,10));self.button(bar,'+ Goal',self.goalform,True).pack(side='right');v=tk.StringVar(value=self.goal_filter);box=ttk.Combobox(bar,textvariable=v,values=['All areas']+AREAS,state='readonly',width=17);box.pack(side='left');box.bind('<<ComboboxSelected>>',lambda e:(setattr(self,'goal_filter',v.get()),self.render()));gs=[g for g in self.s.all('goal') if self.goal_filter=='All areas' or g.get('area')==self.goal_filter];grid=self.gridcards(self.body,2)
        for i,g in enumerate(gs):
            f=self.frame(grid);f.grid(row=i//2,column=i%2,sticky='nsew',padx=5);c=self.card(f);self.show_image(c,g.get('cover'));self.label(c,g.get('area','GOAL').upper(),9,True,color=self.p['muted']).pack(anchor='w');self.label(c,g['title'],17,True,wraplength=330,justify='left').pack(anchor='w',pady=5);value=self.goalvalue(g);self.label(c,f'{value:g} / {float(g["target"]):g} {g.get("unit","")}',23,True).pack(anchor='w');self.progress(c,value/g['target']);self.text(c,f'{value/g["target"]:.0%} complete'+(' · Due '+g['deadline'] if g.get('deadline') else ''))
            for t in [t for t in self.s.all('task') if t.get('goal')==g['id']]:
                r=self.frame(c,c.cget('bg'));r.pack(fill='x');self.button(r,'✓' if t.get('done') else '○',lambda t=t:self.toggle_task(t)).pack(side='left');b=self.label(r,t['title'],10,wraplength=200,cursor='hand2');b.pack(side='left');b.bind('<Button-1>',lambda e,t=t:self.taskform(t))
            r=self.frame(c,c.cget('bg'));r.pack(fill='x',pady=4);self.button(r,'+ Next step',lambda g=g:self.taskform({'goal':g['id'],'amount':1})).pack(side='left');self.button(r,'Cover',lambda g=g:self.goalcover(g)).pack(side='left',padx=3);self.actions(r,lambda g=g:self.goalform(g),lambda g=g:self.delete(g['id']))
        if not gs:self.text(self.body,'Create a goal to start planning your next steps.')
    def heatmap(self,c,start,n):
        hs=self.s.all('habit');choices=['All habits']+[h['title']+' · '+h['id'][:5] for h in hs];v=tk.StringVar(value=self.habit_filter if self.habit_filter in choices else choices[0]);box=ttk.Combobox(c,textvariable=v,values=choices,state='readonly',width=24);box.pack(anchor='e',pady=(0,6));box.bind('<<ComboboxSelected>>',lambda e:(setattr(self,'habit_filter',v.get()),self.render()));hs=[h for h in hs if v.get()=='All habits' or v.get().endswith(' · '+h['id'][:5])];logs={(i,p):val for i,p,val in self.s.logs('habit')};offset=start.weekday();cols=(n+offset+6)//7;cv=tk.Canvas(c,height=126,bg=c.cget('bg'),highlightthickness=0);cv.pack(fill='x');colors=['#E2E6E8','#C4D5E2','#99B6CC','#688FAE','#416681'];self.label(c,'',9,color=self.p['muted']).pack(anchor='w');hint=c.winfo_children()[-1]
        def draw(e=None):
            cv.delete('all');cell=min(16,max(8,(cv.winfo_width()-35)/cols));cv.configure(scrollregion=(0,0,35+cols*cell,126))
            for i in range(n):
                d=start+dt.timedelta(days=i);eligible=[h for h in hs if self.eligible(h,d) and d<=TODAY()];done=sum(float(logs.get((h['id'],iso(d)),0))>=float(h['target']) for h in eligible);x=30+((i+offset)//7)*cell;y=20+((i+offset)%7)*cell;tag=f'day{i}';cv.create_rectangle(x,y,x+cell-2,y+cell-2,fill=colors[int(4*done/len(eligible))] if eligible else self.p['line'],outline='',tags=tag);cv.tag_bind(tag,'<Enter>',lambda e,d=d,done=done,eligible=eligible:hint.configure(text=f'{d:%d %b %Y} · {done}/{len(eligible)} scheduled habits'));cv.tag_bind(tag,'<Button-1>',lambda e,d=d:(setattr(self,'day',d),self.nav('Habits') if self.page!='Habits' else self.render()));
                if i==0 or d.day==1:cv.create_text(x,9,text=d.strftime('%b'),anchor='w',font=('Segoe UI',8),fill=self.p['muted'])
        cv.bind('<Configure>',draw);sb=ttk.Scrollbar(c,orient='horizontal',command=cv.xview);sb.pack(fill='x');cv.configure(xscrollcommand=sb.set);hint.configure(text='Hover for details; click to open a date. Darker blue = greater completion.')
    def yearpage(self):
        super().yearpage();c=self.card(self.body,'VISION BOARD · '+str(self.year));self.text(c,'Keep visual reminders of what you want to create this year. Images are copied into your local database.')
        def add():
            img=self.image_bytes()
            if img:
                from tkinter import simpledialog
                title=simpledialog.askstring('Vision','Caption (optional):',parent=self.root)
                if title is not None:self.s.put('vision',{'title':title,'image':img,'year':self.year});self.render()
        self.button(c,'+ Add inspiration',add,True).pack(anchor='e');g=self.gridcards(c,3)
        for i,item in enumerate([v for v in self.s.all('vision') if v['year']==self.year]):
            f=self.frame(g,self.p['panel']);f.grid(row=i//3,column=i%3,sticky='nsew',padx=5,pady=5);self.show_image(f,item['image'],220,150);self.label(f,item['title'],11,True,wraplength=200).pack(anchor='w');self.button(f,'Remove',lambda item=item:self.delete(item['id'])).pack(anchor='w')
    def settings(self):
        super().settings();c=self.card(self.body,'Motion & shortcuts');v=tk.BooleanVar(value=self.s.setting('motion',True));tk.Checkbutton(c,text='Animate page transitions',variable=v,command=lambda:self.s.set('motion',v.get()),bg=c.cget('bg'),fg=self.p['fg'],selectcolor=self.p['panel'],activebackground=c.cget('bg'),activeforeground=self.p['fg']).pack(anchor='w');self.text(c,'Ctrl+K: quick capture · Ctrl+N: new task.');self.text(c,'LifeOS 2.0 · same local database as v1.')


AppV1 = App
App = DesktopV2

if __name__=='__main__':
    root=tk.Tk();App(root,Store(APPDIR/'lifeos.db'));root.mainloop()

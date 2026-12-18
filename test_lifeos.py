import datetime as dt, tempfile, unittest, tkinter as tk
from pathlib import Path
from lifeos import App, Store, TODAY, iso

class LifeOSTests(unittest.TestCase):
    def test_persistence_and_log_upserts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.db'; s=Store(path); h=s.put('habit',{'title':'Read','target':20,'frequency':'Daily','start':iso(TODAY())});s.setlog('habit',h,iso(TODAY()),5);s.setlog('habit',h,iso(TODAY()),20);s.set('dark',True);s.db.close();s=Store(path);self.assertEqual(s.log('habit',h,iso(TODAY())),20);self.assertEqual(len(s.logs('habit')),1);self.assertTrue(s.setting('dark',False));s.delete(h);self.assertEqual(s.logs('habit'),[]);s.db.close()
    def test_gui_and_goal_progress(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Store(Path(tmp)/'test.db');root=tk.Tk();app=App(root,s);d=iso(TODAY());g=s.put('goal',{'title':'Read 10 books','target':10,'base':2,'unit':'books','area':'Learning','deadline':''});t=s.put('task',{'title':'Read one book','goal':g,'amount':1,'done':False,'date':d,'time':'09:00','end':'10:00','priority':'Top'});h=s.put('habit',{'title':'Read','target':20,'unit':'pages','start':d,'frequency':'Daily'});s.setlog('habit',h,d,20);r=s.put('routine',{'title':'Morning','frequency':'Daily','steps':[{'id':'a','title':'Read'}]});s.setlog('routine',r,d,['a']);s.put('workout',{'title':'Strength','date':d,'minutes':45,'status':'Done','category':'Strength','notes':'Squats'});s.put('money',{'title':'Groceries','date':d,'amount':100,'type':'Expense','category':'Food'});s.put('note',{'title':'Test','tags':'test','content':'Hello'});s.put('collection:Projects',{'title':'Project','date':d,'status':'Planned','details':'Test'});goal=s.all('goal')[0];self.assertEqual(app.goalvalue(goal),2);app.toggle_task(s.all('task')[0]);self.assertEqual(app.goalvalue(goal),3);app.toggle_task(s.all('task')[0]);self.assertEqual(app.goalvalue(goal),2);self.assertEqual(app.streak(s.all('habit')[0],TODAY()),1);self.assertEqual(app.period(s.all('routine')[0],TODAY()+dt.timedelta(days=1)),iso(TODAY()+dt.timedelta(days=1)));self.assertEqual(s.log('routine',r,iso(TODAY()+dt.timedelta(days=1)),[]),[])
            for page in ['Home','Plan','Habits','Routines','Projects','Notes','Reset','Your Year','Goals','Bucket List','Workouts','Meals','Money','Library','Learning','Travel','Household','People','Challenges','Settings']:
                app.nav(page);root.update_idletasks();root.update()
            app.theme();app.nav('Home');root.update();app.close()
if __name__=='__main__':unittest.main()

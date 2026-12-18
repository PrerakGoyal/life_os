import datetime as dt
import tempfile, unittest, tkinter as tk, time
from pathlib import Path
from lifeos import App, Store, TODAY, iso

class VersionTwoTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'v1.db';self.s=Store(self.path)
        self.day=TODAY();self.tid=self.s.put('task',{'title':'Deep work','date':iso(self.day),'time':'09:00','end':'10:00','done':False,'priority':'Top','goal':'','amount':0});self.root=tk.Tk();self.app=App(self.root,self.s);self.root.update()
    def tearDown(self):
        self.app.close();self.tmp.cleanup()
    def test_move_preserves_duration_and_identity(self):
        a=self.app;t=self.s.all('task')[0];a.move_task(t,self.day+dt.timedelta(days=1),615);r=self.s.all('task')[0];self.assertEqual((r['id'],r['date'],r['time'],r['end']),(self.tid,iso(self.day+dt.timedelta(days=1)),'10:15','11:15'));self.assertEqual(len(self.s.all('task')),1)
    def test_timeline_and_transitions(self):
        a=self.app;old=a.shell;a.nav('Plan');self.root.update();self.assertIs(a.shell,old);self.assertTrue(a.calendar_canvas.find_withtag('task_'+self.tid));a.toggleweek();self.root.update();self.assertTrue(a.calendar_canvas.find_withtag('task_'+self.tid));a.nav('Routines');a.nav('Goals');a.nav('Workouts');a.nav('Your Year');self.root.update();self.assertIs(a.shell,old);self.assertEqual(a.last_page,'Your Year');self.assertEqual(len(self.s.all('task')),1)
    def test_schedule_inbox_with_canvas(self):
        a=self.app;tid=self.s.put('task',{'title':'Inbox item','date':'','time':'','end':'','done':False,'priority':'Normal','goal':'','amount':0});a.nav('Plan');self.root.update();a.select_for_schedule(next(t for t in self.s.all('task') if t['id']==tid));cv=a.calendar_canvas;cv.event_generate('<ButtonPress-1>',x=100,y=90);cv.event_generate('<ButtonRelease-1>',x=100,y=90);self.root.update();r=next(t for t in self.s.all('task') if t['id']==tid);self.assertEqual(r['date'],iso(self.day));self.assertTrue(r['time']);self.assertIsNone(a.selected_task)
    def test_actual_drag(self):
        a=self.app;a.nav('Plan');self.root.update();cv=a.calendar_canvas;box=cv.bbox('task_'+self.tid);x=box[0]+10;y=box[1]+8;cv.event_generate('<Motion>',x=x,y=y);cv.event_generate('<ButtonPress-1>',x=x,y=y);cv.event_generate('<B1-Motion>',x=x,y=y+43);cv.event_generate('<ButtonRelease-1>',x=x,y=y+43);self.root.update();r=self.s.all('task')[0];self.assertEqual(r['time'],'10:00')
    def test_vision_persistence(self):
        p=self.s.put('vision',{'title':'Test','year':self.day.year,'image':'example'});other=Store(self.path);self.assertEqual(other.all('vision')[0]['id'],p);other.db.close()

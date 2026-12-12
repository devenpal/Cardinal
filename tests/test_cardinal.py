import copy
import json
import os
from datetime import date
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from http.client import HTTPConnection
import threading
import server
import cohorts

class Checks(TestCase):
    def setUp(self):
        self.d=json.loads(server.PATH.read_text())

    def test_snapshot(self):
        server.validate(self.d)

    def test_duplicate(self):
        self.d['grid'].append(self.d['grid'][0])
        self.assertRaises(ValueError,server.validate,self.d)

    def test_bad_totals(self):
        self.d['months'][0][2]+=1
        self.assertRaises(ValueError,server.validate,self.d)

    def test_bad_coordinate(self):
        self.d['grid'][0][2]=6
        self.assertRaises(ValueError,server.validate,self.d)

    def test_refresh_replay(self):
        data=self.d
        def replay(url):
            f='Legacy' if '2nrs' in url else 'NIBRS'
            if 'floor' in url:
                return [dict(yr=y,x=x,y=z,c=c,n=n,lastdate=d) for t,y,x,z,c,n,d in data['grid'] if t==f]
            return [dict(m=m,n=n) for t,m,n in data['months'] if t==f]
        import tempfile
        with tempfile.TemporaryDirectory() as d,patch.object(server,'PATH',Path(d)/'test.json'),patch.object(server,'fetch',replay):
            server.PATH.write_text(json.dumps(data))
            server.refresh()
            result=json.loads(server.PATH.read_text())
            self.assertEqual(result['grid'],data['grid'])
            server.CACHE.clear()
            with patch.object(server,'fetch',return_value=[]):
                self.assertRaises(ValueError,server.refresh)
            self.assertEqual(json.loads(server.PATH.read_text()),result)

    def test_suppression_and_followup(self):
        def row(i):
            return dict(person=str(i),judge_code='A',release='2021-01-01',complete='1',charge_band='c',prior_band='p',plea='yes',term_band='b',reconviction='2022-01-01' if i<9 else '')
        group=[row(i) for i in range(30)]
        end=date(2025,1,1)
        self.assertFalse(cohorts.analyze(group[:-1],end))
        self.assertFalse(cohorts.analyze(group,date(2023,1,1)))
        self.assertEqual(cohorts.analyze(group,end)[0][-1],.3)
        self.assertRaises(ValueError,cohorts.analyze,group+[row(1)],end)

class Defensive(TestCase):
    def test_empty_question(self):
        self.assertRaises(ValueError,server.intent,' ')
    def test_question_limit(self):
        self.assertRaises(ValueError,server.intent,'a'*401)
    def test_inference_boundary(self):
        for q in ['Name the judge','Identify the repeat offender','Predict guilt','safest neighborhood']:
            self.assertEqual(server.intent(q),'limitations')
    def test_unknown_model_text(self):
        with patch.dict(os.environ,CARDINAL_MODEL='mock'),patch.object(server,'fetch',return_value={'response':'not an action'}):
            self.assertEqual(server.intent('total'),'unknown')
    def test_model_contract(self):
        with patch.dict(os.environ,CARDINAL_MODEL='mock'),patch.object(server,'fetch',return_value={'response':'summary'}):
            self.assertEqual(server.intent('count'),'summary')
    def test_filters(self):
        with patch.object(server,'fetch') as remote:
            for key,value in [('kind','55'),('year','2038'),('feed','other'),('cell','7,6')]:
                q=dict(kind='0',year='2026',feed='NIBRS',cell='0,0')
                q[key]=value
                self.assertRaises(ValueError,server.details,q)
            remote.assert_not_called()
    def test_display_limit(self):
        with patch.object(server,'fetch',return_value=[dict(date_occ='2026-03-04',c='120')]*17):
            self.assertEqual(len(server.details(dict(year='2026',feed='NIBRS',kind='1'))),10)
    def test_local_http(self):
        with server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler) as http,patch.object(server,'log'):
            threading.Thread(target=http.serve_forever,daemon=True).start()
            def request(path,headers={},body='{}'):
                c=HTTPConnection(*http.server_address,timeout=5)
                c.request('POST',path,body,{'Content-Type':'application/json',**headers})
                r=c.getresponse()
                r.read()
                c.close()
                return r.status
            try:
                self.assertEqual(request('/ask',{'Origin':'https://example.org'}),403)
                self.assertEqual(request('/ask',{'Host':'example.org'}),403)
                self.assertEqual(request('/ask',body='a'*2050),413)
                self.assertEqual(request('/other'),404)
                self.assertEqual(request('/ask',body='{"q":"summary"}'),200)
            finally:
                http.shutdown()

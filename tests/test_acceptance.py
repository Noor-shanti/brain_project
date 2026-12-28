"""Executable cases from tests-001.md. External/UI-only cases remain manual."""
import html
import os
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import db
from app import app


class AcceptanceCases(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'PAYMENT_TRACKER_DB': str(Path(self.tmp.name)/'test.db')})
        self.env.start()
        self.clock = patch('payment_logic.now', return_value=datetime(2027,1,5,12,tzinfo=timezone.utc))
        self.clock.start()
        self.client = TestClient(app)
        self.client.__enter__()
        self.fixture = dict(client='Ahmad', project='Website', phone='+970 599 123 456',
                            price='1000', amount='300', due_date='2027-01-05')
        self.client.post('/projects/new', data=self.fixture)

    def tearDown(self):
        self.client.__exit__(None,None,None)
        self.clock.stop()
        self.env.stop()
        self.tmp.cleanup()

    def rows(self, table):
        with db.connect() as conn:
            return [dict(row) for row in conn.execute('SELECT * FROM '+table+' ORDER BY id')]

    def set_clock(self, value):
        self.clock.stop()
        self.clock = patch('payment_logic.now', return_value=value)
        self.clock.start()

    def test_T01_multiple_payments(self):
        self.client.post('/projects/1/payments/new', data={'amount':'200','due_date':'2027-02-05'})
        rows=self.rows('payments')
        self.assertEqual([(p['project_id'],p['amount'],p['due_date']) for p in rows], [(1,300,'2027-01-05'),(1,200,'2027-02-05')])
        text=self.client.get('/').text
        for expected in ('Ahmad','Website','300','200','2027-01-05','2027-02-05','مستحقة اليوم','قيد الانتظار'):
            self.assertIn(expected,text)

    def test_T02_total_boundary(self):
        self.client.post('/projects/1/payments/new', data={'amount':'500','due_date':'2027-01-05'})
        response=self.client.post('/projects/1/payments/new', data={'amount':'201','due_date':'2027-01-05'})
        self.assertIn('مجموع الدفعات', response.text)
        self.assertEqual(len(self.rows('payments')),2)
        self.client.post('/projects/1/payments/new', data={'amount':'200','due_date':'2027-01-05'})
        self.assertEqual(sum(p['amount'] for p in self.rows('payments')),1000)

    def test_T03_price_below_total(self):
        self.client.post('/projects/1/payments/new',data={'amount':'500','due_date':'2027-01-05'})
        p=dict(client='Ahmad',project='Website',phone='+970599123456',price='799',confirmed='1')
        self.assertIn('مجموع الدفعات',self.client.post('/projects/1/edit',data=p).text)
        self.assertEqual(self.rows('projects')[0]['price'],1000)
        self.assertEqual(sum(p['amount'] for p in self.rows('payments')),800)

    def test_T05_unpaid_status(self):
        for due,label,suggest in [('2027-01-06','قيد الانتظار',False),('2027-01-05','مستحقة اليوم',True),('2027-01-04','متأخرة',True)]:
            with self.subTest(due=due):
                with db.connect() as conn: conn.execute('UPDATE payments SET due_date=? WHERE id=1',(due,))
                text=self.client.get('/').text
                self.assertIn(label,text)
                self.assertEqual('حان وقت متابعة هذه الدفعة' in text,suggest)

    def test_T06_wait_before_boundary(self):
        self.set_clock(datetime(2027,1,5,14,59,59,tzinfo=timezone.utc))
        with db.connect() as conn: conn.execute('UPDATE payments SET last_follow_up=? WHERE id=1',('2027-01-03T15:00:00+00:00',))
        response=self.client.post('/payments/1/follow-up')
        self.assertEqual(self.rows('payments')[0]['last_follow_up'],'2027-01-03T15:00:00+00:00')
        self.assertIn('تابعتِ هذه الدفعة مؤخرًا',response.text)
        self.assertIn('https://wa.me/',response.text)

    def test_T07_at_48_hours(self):
        self.set_clock(datetime(2027,1,5,15,0,0,tzinfo=timezone.utc))
        with db.connect() as conn: conn.execute('UPDATE payments SET last_follow_up=? WHERE id=1',('2027-01-03T15:00:00+00:00',))
        self.assertIn('حان وقت متابعة هذه الدفعة',self.client.get('/').text)
        self.client.post('/payments/1/follow-up')
        self.assertEqual(self.rows('payments')[0]['last_follow_up'],'2027-01-05T15:00:00+00:00')

    def test_T08_due_date_preserves_wait(self):
        with db.connect() as conn: conn.execute('UPDATE payments SET last_follow_up=? WHERE id=1',('2027-01-04T15:00:00+00:00',))
        self.client.post('/payments/1/edit',data={'amount':'300','due_date':'2027-01-06'})
        p=self.rows('payments')[0]
        self.assertEqual((p['due_date'],p['last_follow_up']),('2027-01-06','2027-01-04T15:00:00+00:00'))
        self.assertIn('تابعتِ هذه الدفعة مؤخرًا',self.client.get('/').text)

    def test_T09_create_paid_without_date(self):
        response=self.client.post('/projects/new',data={**self.fixture,'paid':'1','actual_date':''},follow_redirects=False)
        self.assertEqual(response.status_code,303)
        p=self.rows('payments')[1]
        self.assertEqual((p['paid'],p['actual_date']),(1,None))
        text=self.client.get('/').text
        self.assertIn('مدفوعة',text)
        self.assertNotIn('action="/payments/2/follow-up"',text)

    def test_T10_future_actual_date(self):
        self.client.post('/payments/1/paid',data={'actual_date':'2027-01-06'})
        self.assertEqual(self.rows('payments')[0]['paid'],0)

    def test_T12_confirm_undo(self):
        with db.connect() as conn:
            conn.execute('UPDATE payments SET paid=1,actual_date=?,last_follow_up=? WHERE id=1',('2027-01-04','2027-01-04T15:00:00+00:00'))
        self.client.post('/payments/1/undo',data={'confirmed':'1'})
        p=self.rows('payments')[0]
        self.assertEqual((p['paid'],p['actual_date'],p['last_follow_up']),(0,None,'2027-01-04T15:00:00+00:00'))
        self.assertIn('تابعتِ هذه الدفعة مؤخرًا',self.client.get('/').text)

    def test_T14_delete_only_selected_payment(self):
        self.client.post('/projects/1/payments/new',data={'amount':'200','due_date':'2027-02-05'})
        with db.connect() as conn: conn.execute('UPDATE payments SET last_follow_up=? WHERE id=1',('2027-01-04T15:00:00+00:00',))
        self.client.post('/payments/1/delete',data={'confirmed':'1'})
        rows=self.rows('payments')
        self.assertEqual(len(rows),1)
        self.assertEqual((rows[0]['id'],rows[0]['amount']),(2,200))

    def test_T18_paid_payment_locked(self):
        self.client.post('/payments/1/paid',data={})
        self.client.post('/payments/1/edit',data={'amount':'400','due_date':'2027-01-06','confirmed':'1'})
        p=self.rows('payments')[0]
        self.assertEqual((p['amount'],p['due_date'],p['paid']),(300,'2027-01-05',1))

    def test_T19_manual_split(self):
        with db.connect() as conn: conn.execute('UPDATE payments SET amount=500 WHERE id=1')
        self.client.post('/payments/1/edit',data={'amount':'300','due_date':'2027-01-05','confirmed':'1'})
        self.client.post('/payments/1/paid',data={})
        self.client.post('/projects/1/payments/new',data={'amount':'200','due_date':'2027-01-05'})
        rows=self.rows('payments')
        self.assertEqual([(p['amount'],p['paid'],p['due_date']) for p in rows],[(300,1,'2027-01-05'),(200,0,'2027-01-05')])

    def test_T20_invalid_names(self):
        for field,value in [('client','   '),('project','A'*101)]:
            with self.subTest(field=field):
                response=self.client.post('/projects/new',data={**self.fixture,field:value})
                self.assertIn('role="alert"',response.text)
                self.assertIn('value="'+value+'"',response.text)
                self.assertEqual(len(self.rows('projects')),1)

    def test_T21_invalid_amounts(self):
        for field in ('price','amount'):
            for value in ('0','-1','100.5','1000000000'):
                with self.subTest(field=field,value=value):
                    response=self.client.post('/projects/new',data={**self.fixture,field:value})
                    self.assertIn('role="alert"',response.text)
                    self.assertEqual(len(self.rows('projects')),1)

    def test_T22_maximum_amount(self):
        self.client.post('/projects/1/edit',data={'client':'Ahmad','project':'Website','phone':'+970599123456','price':'999999999','confirmed':'1'})
        self.assertEqual(self.rows('projects')[0]['price'],999999999)
        self.client.post('/projects/new',data={**self.fixture,'price':'999999999','amount':'999999999'})
        self.assertEqual((self.rows('projects')[1]['price'],self.rows('payments')[1]['amount']),(999999999,999999999))

    def test_T23_arabic_and_western_phone(self):
        for number in ('+970 599 123 456','+٩٧٠ ٥٩٩ ١٢٣ ٤٥٦'):
            self.client.post('/projects/1/edit',data={'client':'Ahmad','project':'Website','phone':number,'price':'1000'})
            self.assertIn('https://wa.me/970599123456?',html.unescape(self.client.get('/').text))

    def test_T24_invalid_numbers(self):
        for value in ('+97059x123456','0599123456','1234567','1234567890123456'):
            with self.subTest(value=value):
                response=self.client.post('/projects/new',data={**self.fixture,'phone':value})
                self.assertIn('role="alert"',response.text)
                self.assertEqual(len(self.rows('projects')),1)

    def test_T25_paid_followup(self):
        self.client.post('/payments/1/paid',data={})
        text=self.client.get('/').text
        self.assertNotIn('action="/payments/1/follow-up"',text)
        self.assertIn('https://wa.me/',text)

    def test_T26_restart_application_lifespan(self):
        self.client.post('/payments/1/follow-up')
        self.client.__exit__(None,None,None)
        self.client=TestClient(app)
        self.client.__enter__()
        self.assertEqual(self.rows('payments')[0]['last_follow_up'],'2027-01-05T12:00:00+00:00')
        text=self.client.get('/').text
        self.assertIn('Ahmad',text)
        self.assertIn('Website',text)
        self.assertIn('300',text)

    def test_T27_edit_client_and_number(self):
        self.client.post('/projects/1/edit',data={'client':'Lina','project':'Website','phone':'+970 599 654 321','price':'1000'})
        text=self.client.get('/').text
        self.assertIn('Lina',text)
        self.assertIn('https://wa.me/970599654321?',html.unescape(text))

    def test_T28_arabic_and_safe_text(self):
        self.client.post('/projects/1/edit',data={'client':'أحمد <b>Hi</b>','project':'الموقع','phone':'+970599123456','price':'1000'})
        text=self.client.get('/').text
        self.assertIn('dir="rtl"',text)
        self.assertIn('أحمد &lt;b&gt;Hi&lt;/b&gt;',text)
        self.assertIn('الموقع',text)

    def test_T29_invalid_dates(self):
        for field,value in [('due_date',''),('due_date','2027-02-30'),('actual_date','2027-02-30'),('actual_date','2027-01-06')]:
            data={**self.fixture,field:value}
            if field=='actual_date': data['paid']='1'
            with self.subTest(field=field,value=value):
                response=self.client.post('/projects/new',data=data)
                self.assertIn('role="alert"',response.text)
                self.assertIn('value="'+value+'"',response.text)
                self.assertEqual(len(self.rows('projects')),1)

    def test_T31_list_reopened(self):
        self.client.get('/')
        text=self.client.get('/').text
        for expected in ('Ahmad','Website','300','2027-01-05','مستحقة اليوم'):
            self.assertIn(expected,text)

    def test_T32_undo_after_wait(self):
        with db.connect() as conn:
            conn.execute('UPDATE payments SET paid=1,actual_date=NULL,last_follow_up=? WHERE id=1',('2027-01-02T15:00:00+00:00',))
        self.client.post('/payments/1/undo',data={'confirmed':'1'})
        p=self.rows('payments')[0]
        self.assertEqual((p['paid'],p['actual_date'],p['last_follow_up']),(0,None,'2027-01-02T15:00:00+00:00'))
        self.assertIn('حان وقت متابعة هذه الدفعة',self.client.get('/').text)

    def test_T33_project_accessible_after_last_payment_deleted(self):
        self.client.post('/payments/1/delete',data={'confirmed':'1'})
        self.assertEqual(self.rows('payments'),[])
        text=self.client.get('/').text
        self.assertIn('Website',text)
        self.assertIn('href="/projects/1/payments/new"',text)
        self.client.post('/projects/1/payments/new',data={'amount':'200','due_date':'2027-02-05'})
        self.assertEqual([(p['project_id'],p['amount']) for p in self.rows('payments')],[(1,200)])


if __name__=='__main__': unittest.main()

import html
import os
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from fastapi.testclient import TestClient

import db
import payment_logic
from app import app


class PaymentFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'PAYMENT_TRACKER_DB': str(Path(self.tmp.name) / 'test.db')})
        self.env.start()
        self.clock = patch('payment_logic.now', return_value=datetime(2027, 1, 5, 12, 0, tzinfo=timezone.utc))
        self.clock.start()
        self.client = TestClient(app)
        self.client.__enter__()
        self.data = {'client': 'Ahmad', 'project': 'Website', 'phone': '+970 599 123 456',
                     'price': '1000', 'amount': '300', 'due_date': '2027-01-05'}
        response = self.client.post('/projects/new', data=self.data, follow_redirects=False)
        self.assertEqual(response.status_code, 303)

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.clock.stop()
        self.env.stop()
        self.tmp.cleanup()

    def row(self, sql, params=()):
        with db.connect() as conn:
            row = conn.execute(sql, params).fetchone()
            return dict(row) if row else None

    def payment(self, pid=1):
        return self.row('SELECT * FROM payments WHERE id=?', (pid,))

    def test_create_and_persist_multiple_payments(self):
        self.client.post('/projects/1/payments/new', data={'amount': '200', 'due_date': '2027-02-05'})
        text = self.client.get('/').text
        self.assertIn('Ahmad', text)
        self.assertIn('Website', text)
        self.assertIn('2027-02-05', text)
        self.assertEqual(self.payment(2)['amount'], 200)
        with TestClient(app) as other:
            self.assertIn('Ahmad', other.get('/').text)

    def test_total_limits_on_add_and_project_edit(self):
        self.client.post('/projects/1/payments/new', data={'amount':'500', 'due_date':'2027-01-05'})
        fail = self.client.post('/projects/1/payments/new', data={'amount':'201','due_date':'2027-01-05'})
        self.assertIn('مجموع الدفعات', fail.text)
        self.assertEqual(self.client.post('/projects/1/payments/new', data={'amount':'200','due_date':'2027-01-05'}, follow_redirects=False).status_code, 303)
        bad = dict(client='Ahmad', project='Website', phone='+970599123456', price='799', confirmed='1')
        self.assertIn('مجموع الدفعات', self.client.post('/projects/1/edit', data=bad).text)
        self.assertEqual(self.row('SELECT price FROM projects WHERE id=1')['price'], 1000)

    def test_whatsapp_template_open_does_not_record(self):
        page = self.client.get('/').text
        match = re.search(r'href="(https://wa.me/[^"]+)"', page)
        self.assertIsNotNone(match)
        url = html.unescape(match.group(1))
        self.assertEqual(urlparse(url).path, '/970599123456')
        msg = parse_qs(urlparse(url).query)['text'][0]
        self.assertIn('مرحبًا Ahmad', msg)
        self.assertIn('300 شيكل', msg)
        self.assertIn('5/1/2027', msg)
        self.assertIn('🌷', msg)
        self.assertIsNone(self.payment()['last_follow_up'])

    def test_status_and_suggestion(self):
        self.assertEqual(payment_logic.status(self.payment()), 'due')
        self.assertIn('حان وقت متابعة', self.client.get('/').text)
        with db.connect() as conn:
            conn.execute('UPDATE payments SET due_date=? WHERE id=1', ('2027-01-06',))
        self.assertEqual(payment_logic.status(self.payment()), 'pending')
        with db.connect() as conn:
            conn.execute('UPDATE payments SET due_date=? WHERE id=1', ('2027-01-04',))
        self.assertEqual(payment_logic.status(self.payment()), 'overdue')

    def test_follow_up_boundary_and_due_date_change(self):
        with db.connect() as conn:
            conn.execute('UPDATE payments SET last_follow_up=? WHERE id=1', ('2027-01-03T12:00:01+00:00',))
        self.client.post('/payments/1/follow-up')
        self.assertEqual(self.payment()['last_follow_up'], '2027-01-03T12:00:01+00:00')
        self.assertIn('wa.me/', self.client.get('/').text)
        self.client.post('/payments/1/edit', data={'amount':'300','due_date':'2027-01-06'})
        self.assertEqual(self.payment()['last_follow_up'], '2027-01-03T12:00:01+00:00')
        with db.connect() as conn:
            conn.execute('UPDATE payments SET last_follow_up=? WHERE id=1', ('2027-01-03T12:00:00+00:00',))
        self.client.post('/payments/1/follow-up')
        self.assertEqual(self.payment()['last_follow_up'], '2027-01-05T12:00:00+00:00')

    def test_paid_blank_future_and_undo(self):
        self.client.post('/payments/1/paid', data={'actual_date':'2027-01-06'})
        self.assertEqual(self.payment()['paid'], 0)
        self.client.post('/payments/1/follow-up')
        self.client.post('/payments/1/paid', data={'actual_date':''})
        self.assertEqual(self.payment()['paid'], 1)
        self.assertIsNone(self.payment()['actual_date'])
        self.client.post('/payments/1/undo', data={})
        self.assertEqual(self.payment()['paid'], 1)
        self.client.post('/payments/1/undo', data={'confirmed':'1'})
        self.assertEqual(self.payment()['paid'], 0)
        self.assertEqual(self.payment()['last_follow_up'], '2027-01-05T12:00:00+00:00')
        self.assertIsNotNone(payment_logic.wait_until(self.payment()))

    def test_paid_actual_date_cleared_on_confirmed_undo(self):
        self.client.post('/payments/1/paid', data={'actual_date':'2027-01-04'})
        self.client.post('/payments/1/undo', data={'confirmed':'1'})
        self.assertIsNone(self.payment()['actual_date'])

    def test_deletion_and_paid_lock(self):
        self.client.post('/projects/1/payments/new', data={'amount':'200','due_date':'2027-02-05'})
        self.client.post('/payments/1/delete', data={})
        self.assertIsNotNone(self.payment())
        self.client.post('/payments/1/paid', data={})
        self.client.post('/payments/1/delete', data={'confirmed':'1'})
        self.assertIsNotNone(self.payment())
        self.client.post('/payments/1/edit', data={'amount':'400','due_date':'2027-01-06','confirmed':'1'})
        self.assertEqual(self.payment()['amount'], 300)
        self.client.post('/payments/1/undo', data={'confirmed':'1'})
        self.client.post('/payments/1/delete', data={'confirmed':'1'})
        self.assertIsNone(self.payment())
        self.assertIsNotNone(self.payment(2))

    def test_price_and_amount_changes_require_confirmation(self):
        p = dict(client='Ahmad', project='Website', phone='+970599123456', price='1200')
        self.client.post('/projects/1/edit', data=p)
        self.assertEqual(self.row('SELECT price FROM projects WHERE id=1')['price'], 1000)
        self.client.post('/projects/1/edit', data={**p, 'confirmed':'1'})
        self.assertEqual(self.row('SELECT price FROM projects WHERE id=1')['price'], 1200)
        self.client.post('/payments/1/edit', data={'amount':'400','due_date':'2027-01-05'})
        self.assertEqual(self.payment()['amount'], 300)
        self.client.post('/payments/1/edit', data={'amount':'400','due_date':'2027-01-05','confirmed':'1'})
        self.assertEqual(self.payment()['amount'], 400)

    def test_manual_split(self):
        with db.connect() as conn:
            conn.execute('UPDATE payments SET amount=500 WHERE id=1')
        self.client.post('/payments/1/edit', data={'amount':'300','due_date':'2027-01-05','confirmed':'1'})
        self.client.post('/payments/1/paid', data={})
        self.client.post('/projects/1/payments/new', data={'amount':'200','due_date':'2027-01-05'})
        self.assertEqual((self.payment()['amount'], self.payment()['paid']), (300,1))
        self.assertEqual((self.payment(2)['amount'], self.payment(2)['paid']), (200,0))

    def test_bad_names_amounts_and_phone(self):
        for field, value in [('client','   '), ('project','A'*101), ('amount','0'), ('amount','-1'),
                             ('amount','100.5'), ('amount','1000000000'), ('phone','+97059x123456'),
                             ('phone','0599123456'), ('phone','1234567'), ('phone','1234567890123456')]:
            with self.subTest(field=field, value=value):
                response = self.client.post('/projects/new', data={**self.data, field:value})
                self.assertEqual(response.status_code, 200)
                self.assertIn('role="alert"', response.text)
        self.assertEqual(payment_logic.phone('+٩٧٠ ٥٩٩ ١٢٣ ٤٥٦'), '970599123456')
        self.assertEqual(payment_logic.amount('999999999'), 999999999)

    def test_paid_disables_record_but_keeps_whatsapp(self):
        self.client.post('/payments/1/paid', data={})
        self.client.post('/payments/1/follow-up')
        self.assertIsNone(self.payment()['last_follow_up'])
        self.assertIn('wa.me/', self.client.get('/').text)

    def test_client_edit_updates_contact(self):
        self.client.post('/projects/1/edit', data=dict(client='Lina', project='Website', phone='+970599654321', price='1000'))
        page = self.client.get('/').text
        self.assertIn('Lina', page)
        self.assertIn('970599654321', page)

    def test_arabic_rtl_and_html_escaped(self):
        self.client.post('/projects/1/edit', data=dict(client='أحمد <b>Hi</b>', project='الموقع', phone='+970599123456', price='1000'))
        text = self.client.get('/').text
        self.assertIn('dir="rtl"', text)
        self.assertIn('أحمد &lt;b&gt;Hi&lt;/b&gt;', text)
        self.assertNotIn('أحمد <b>Hi</b>', text)

    def test_invalid_dates_retained(self):
        for field, value in [('due_date',''), ('due_date','2027-02-30'), ('actual_date','2027-02-30'), ('actual_date','2027-01-06')]:
            data = dict(self.data)
            data[field] = value
            if field == 'actual_date': data['paid'] = '1'
            with self.subTest(field=field,value=value):
                response = self.client.post('/projects/new', data=data)
                self.assertEqual(response.status_code, 200)
                self.assertIn('role="alert"', response.text)
                self.assertIn('value="' + value + '"', response.text)


if __name__ == '__main__':
    unittest.main()

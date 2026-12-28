"""Local FastAPI application for Spec 001."""
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import db
import payment_logic as logic

ROOT = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app):
    db.initialize()
    yield


app = FastAPI(lifespan=lifespan)
app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')
templates = Jinja2Templates(directory=ROOT / 'templates')


def page(request, template, **context):
    return templates.TemplateResponse(request=request, name=template, context=context)


def redirect(path='/', message=''):
    return RedirectResponse(path + ('?notice=' + quote(message) if message else ''), status_code=303)


def required(record):
    if record is None:
        raise HTTPException(status_code=404, detail='السجل غير موجود')
    return record


def project_input(data):
    return (logic.name(data.get('client', ''), 'العميل'),
            logic.name(data.get('project', ''), 'المشروع'),
            logic.phone(data.get('phone', '')), logic.amount(data.get('price', '')))


def payment_input(data, allow_paid=True):
    amount = logic.amount(data.get('amount', ''))
    due = logic.parse_date(data.get('due_date', ''))
    paid = int(allow_paid and data.get('paid') == '1')
    actual = logic.parse_date(data.get('actual_date', ''), actual=True, today=logic.now().date()) if paid else None
    return amount, due, paid, actual


def check_total(total, price):
    if total > price:
        raise ValueError('مجموع الدفعات لا يمكن أن يتجاوز سعر المشروع.')


@app.get('/', response_class=HTMLResponse)
def index(request: Request):
    db.initialize()
    with db.connect() as conn:
        rows = conn.execute('''SELECT payments.*, projects.client, projects.project, projects.phone, projects.price
                               FROM payments JOIN projects ON projects.id=payments.project_id
                               ORDER BY payments.due_date, payments.id DESC''').fetchall()
        projects_without_payments = conn.execute('''SELECT projects.* FROM projects
            WHERE NOT EXISTS (SELECT 1 FROM payments WHERE payments.project_id=projects.id)
            ORDER BY projects.id DESC''').fetchall()
    current = logic.now()
    cards = []
    for row in rows:
        p = dict(row)
        p['status'] = logic.status(p, current)
        p['wait'] = logic.wait_until(p, current)
        p['link'] = logic.whatsapp(p['phone'], p['client'], p['project'], p['amount'], p['due_date'])
        cards.append(p)
    return page(request, 'index.html', payments=cards, projects_without_payments=projects_without_payments,
                notice=request.query_params.get('notice', ''),
                attempted_payment=request.query_params.get('payment_id', ''),
                attempted_actual=request.query_params.get('actual_date', ''))


@app.get('/projects/new', response_class=HTMLResponse)
def new_project(request: Request):
    return page(request, 'project_form.html', values={}, error='', editing=False)


@app.post('/projects/new', response_class=HTMLResponse)
async def create_project(request: Request):
    data = dict(await request.form())
    try:
        client, project, phone, price = project_input(data)
        amount, due, paid, actual = payment_input(data)
        check_total(amount, price)
        with db.connect() as conn:
            cursor = conn.execute('INSERT INTO projects(client,project,phone,price) VALUES(?,?,?,?)',
                                  (client, project, phone, price))
            conn.execute('INSERT INTO payments(project_id,amount,due_date,paid,actual_date) VALUES(?,?,?,?,?)',
                         (cursor.lastrowid, amount, due, paid, actual))
        return redirect(message='تم حفظ المشروع والدفعة.')
    except ValueError as e:
        return page(request, 'project_form.html', values=data, error=str(e), editing=False)


@app.get('/projects/{project_id}/edit', response_class=HTMLResponse)
def edit_project(request: Request, project_id: int):
    with db.connect() as conn:
        project = dict(required(db.get_project(conn, project_id)))
    return page(request, 'project_form.html', values=project, error='', editing=True)


@app.post('/projects/{project_id}/edit', response_class=HTMLResponse)
async def update_project(request: Request, project_id: int):
    data = dict(await request.form())
    with db.connect() as conn:
        conn.execute('BEGIN IMMEDIATE')
        old = required(db.get_project(conn, project_id))
        try:
            client, project, phone, price = project_input(data)
            check_total(db.total(conn, project_id), price)
            if price != old['price'] and data.get('confirmed') != '1':
                raise ValueError('يرجى تأكيد تعديل سعر المشروع.')
            conn.execute('UPDATE projects SET client=?,project=?,phone=?,price=? WHERE id=?',
                         (client, project, phone, price, project_id))
            return redirect(message='تم تعديل المشروع.')
        except ValueError as e:
            data['id'] = project_id
            data['original_price'] = old['price']
            return page(request, 'project_form.html', values=data, error=str(e), editing=True)


@app.get('/projects/{project_id}/payments/new', response_class=HTMLResponse)
def new_payment(request: Request, project_id: int):
    with db.connect() as conn:
        project = dict(required(db.get_project(conn, project_id)))
    return page(request, 'payment_form.html', project=project, values={}, error='', editing=False)


@app.post('/projects/{project_id}/payments/new', response_class=HTMLResponse)
async def create_payment(request: Request, project_id: int):
    data = dict(await request.form())
    with db.connect() as conn:
        conn.execute('BEGIN IMMEDIATE')
        project = dict(required(db.get_project(conn, project_id)))
        try:
            amount, due, paid, actual = payment_input(data)
            check_total(db.total(conn, project_id) + amount, project['price'])
            conn.execute('INSERT INTO payments(project_id,amount,due_date,paid,actual_date) VALUES(?,?,?,?,?)',
                         (project_id, amount, due, paid, actual))
            return redirect(message='تمت إضافة الدفعة.')
        except ValueError as e:
            return page(request, 'payment_form.html', project=project, values=data, error=str(e), editing=False)


@app.get('/payments/{payment_id}/edit', response_class=HTMLResponse)
def edit_payment(request: Request, payment_id: int):
    with db.connect() as conn:
        payment = dict(required(db.get_payment(conn, payment_id)))
    if payment['paid']:
        return redirect(message='تراجعي عن تسجيل الدفع قبل تعديل الدفعة.')
    return page(request, 'payment_form.html', project=payment, values=payment, error='', editing=True)


@app.post('/payments/{payment_id}/edit', response_class=HTMLResponse)
async def update_payment(request: Request, payment_id: int):
    data = dict(await request.form())
    with db.connect() as conn:
        conn.execute('BEGIN IMMEDIATE')
        old = dict(required(db.get_payment(conn, payment_id)))
        if old['paid']:
            return redirect(message='تراجعي عن تسجيل الدفع قبل تعديل الدفعة.')
        try:
            amount, due, _, _ = payment_input(data, allow_paid=False)
            check_total(db.total(conn, old['project_id'], payment_id) + amount, old['price'])
            if amount != old['amount'] and data.get('confirmed') != '1':
                raise ValueError('يرجى تأكيد تعديل مبلغ الدفعة.')
            conn.execute('UPDATE payments SET amount=?,due_date=? WHERE id=?', (amount, due, payment_id))
            return redirect(message='تم تعديل الدفعة.')
        except ValueError as e:
            data.update(id=payment_id, original_amount=old['amount'])
            return page(request, 'payment_form.html', project=old, values=data, error=str(e), editing=True)


@app.post('/payments/{payment_id}/{action}')
async def payment_action(request: Request, payment_id: int, action: str):
    data = dict(await request.form())
    with db.connect() as conn:
        conn.execute('BEGIN IMMEDIATE')
        p = required(db.get_payment(conn, payment_id))
        try:
            if action == 'follow-up':
                if p['paid']:
                    raise ValueError('لا يمكن تسجيل متابعة لدفعة مدفوعة.')
                current = logic.now()
                if logic.wait_until(p, current):
                    raise ValueError('تابعتِ هذه الدفعة مؤخرًا. انتظري حتى ينتهي وقت المتابعة.')
                conn.execute('UPDATE payments SET last_follow_up=? WHERE id=?', (current.isoformat(), payment_id))
                message = 'تم تسجيل المتابعة.'
            elif action == 'paid':
                if p['paid']:
                    raise ValueError('الدفعة مسجلة مدفوعة بالفعل.')
                actual = logic.parse_date(data.get('actual_date', ''), actual=True, today=logic.now().date())
                conn.execute('UPDATE payments SET paid=1,actual_date=? WHERE id=?', (actual, payment_id))
                message = 'تم تسجيل الدفعة مدفوعة.'
            elif action == 'undo':
                if not p['paid'] or data.get('confirmed') != '1':
                    raise ValueError('يرجى تأكيد التراجع عن الدفع.')
                conn.execute('UPDATE payments SET paid=0,actual_date=NULL WHERE id=?', (payment_id,))
                message = 'تم التراجع عن تسجيل الدفع.'
            elif action == 'delete':
                if p['paid'] or data.get('confirmed') != '1':
                    raise ValueError('يمكن حذف دفعة غير مدفوعة بعد التأكيد فقط.')
                conn.execute('DELETE FROM payments WHERE id=?', (payment_id,))
                message = 'تم حذف الدفعة.'
            else:
                raise HTTPException(status_code=404, detail='الإجراء غير موجود')
            return redirect(message=message)
        except ValueError as e:
            if action == 'paid':
                return RedirectResponse('/?notice=' + quote(str(e)) + '&payment_id=' + str(payment_id)
                                        + '&actual_date=' + quote(data.get('actual_date', '')), status_code=303)
            return redirect(message=str(e))

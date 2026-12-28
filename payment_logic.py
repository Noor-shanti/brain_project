"""Payment Follow-up rules. All amounts are whole shekels."""
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote
import unicodedata


def amount(value):
    value = str(value).strip()
    try:
        digits = ''.join(str(unicodedata.decimal(c)) for c in value)
    except (TypeError, ValueError):
        raise ValueError('أدخلي مبلغًا صحيحًا من 1 إلى 999,999,999 شيكل، بدون كسور.')
    if not digits or len(digits) > 9 or not 1 <= int(digits) <= 999999999:
        raise ValueError('أدخلي مبلغًا صحيحًا من 1 إلى 999,999,999 شيكل، بدون كسور.')
    return int(digits)


def name(value, field):
    value = str(value).strip()
    if not 1 <= len(value) <= 100:
        raise ValueError(f'أدخلي اسم {field}، بحد أقصى 100 حرف.')
    return value


def phone(value):
    value = str(value).strip()
    if value.startswith('+'):
        value = value[1:]
    digits = []
    for c in value:
        if c in ' -':
            continue
        if c not in '0123456789٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹':
            raise ValueError('أدخلي رقم واتساب صحيحًا مع رمز الدولة.')
        try:
            digits.append(str(unicodedata.decimal(c)))
        except (TypeError, ValueError):
            raise ValueError('أدخلي رقم واتساب صحيحًا مع رمز الدولة.')
    number = ''.join(digits)
    if not 8 <= len(number) <= 15 or number.startswith('0'):
        raise ValueError('أدخلي رقم واتساب صحيحًا مع رمز الدولة.')
    return number


def parse_date(value, *, actual=False, today=None):
    if actual and not value:
        return None
    try:
        parsed = date.fromisoformat(str(value))
        if actual and parsed > (today or date.today()):
            raise ValueError
        return parsed.isoformat()
    except (TypeError, ValueError):
        raise ValueError('أدخلي تاريخ دفع صحيحًا لا يقع في المستقبل.' if actual else 'أدخلي موعد دفع صحيحًا.')


def now():
    return datetime.now().astimezone()


def status(payment, current=None):
    current = current or now()
    if payment['paid']:
        return 'paid'
    due = date.fromisoformat(payment['due_date'])
    return 'pending' if due > current.date() else 'due' if due == current.date() else 'overdue'


def wait_until(payment, current=None):
    if not payment['last_follow_up']:
        return None
    current = current or now()
    recorded = datetime.fromisoformat(payment['last_follow_up'])
    end = recorded.astimezone(timezone.utc) + timedelta(hours=48)
    return end.astimezone(current.tzinfo) if current.astimezone(timezone.utc) < end else None


def whatsapp(number, client, project, payment_amount, due_date):
    due = date.fromisoformat(due_date)
    formatted = f'{due.day}/{due.month}/{due.year}'
    message = (f'مرحبًا {client}، كيف حالك؟ بتمنى تكون بخير 🌷\n'
               f'حبيت أتواصل معك بخصوص دفعة مشروع {project} بقيمة {payment_amount} شيكل، '
               f'واللي كان موعدها المتفق عليه بتاريخ {formatted}.\n'
               'شكرًا لتعاونك، ويعطيك العافية.')
    return 'https://wa.me/' + phone(number) + '?text=' + quote(message, safe='')

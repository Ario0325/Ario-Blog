from django import template
import datetime

register = template.Library()

PERSIAN_MONTHS = {
    1: 'فروردین', 2: 'اردیبهشت', 3: 'خرداد',
    4: 'تیر', 5: 'مرداد', 6: 'شهریور',
    7: 'مهر', 8: 'آبان', 9: 'آذر',
    10: 'دی', 11: 'بهمن', 12: 'اسفند',
}

PERSIAN_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def to_persian_digits(text):
    return str(text).translate(PERSIAN_DIGITS)


@register.filter
def persian_date(value):
    if not value:
        return ''
    if isinstance(value, datetime.datetime):
        value = value.date()
    try:
        import jdatetime
        jalali = jdatetime.date.fromgregorian(date=value)
        return f'{to_persian_digits(jalali.day)} {PERSIAN_MONTHS[jalali.month]} {to_persian_digits(jalali.year)}'
    except ImportError:
        return value.strftime('%Y/%m/%d')


@register.filter
def persian_digits(value):
    return to_persian_digits(value)

from datetime import datetime, timedelta
import json
import os
import random
import string
import time
from pymongo import MongoClient
from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
import telebot

# توکن جدید ربات (امکان خواندن از متغیر محیطی BOT_TOKEN نیز فعال است)
TOKEN = (
    os.environ.get('BOT_TOKEN', '').strip()
    or '8873507987:AAFT-cJTruDiBb2WyIWweChPxj7QqTzoqPU'
)
ADMIN_ID = 6903327854
CARD_NUMBER = '5859831182682566'
CARD_HOLDER = 'میکاییل پناهی'
REFERRAL_PACK_COUNT = 50
REFERRAL_PACK_PRICE = 899000

# اتصال به MongoDB Atlas از طریق متغیر محیطی MONGODB_URI
MONGODB_URI = os.environ.get('MONGODB_URI', '').strip()
DB_NAME = os.environ.get('MONGODB_DB_NAME', 'mani_bot_db').strip() or 'mani_bot_db'
COLLECTION_NAME = 'bot_state'
DOC_ID = 'main_data'

bot = telebot.TeleBot(TOKEN, parse_mode='HTML')

DATA_FILE = 'users.json'
CHANNELS = ['@cod_manii_yt', '@TRUST1_MANI']

_mongo_client = None
_mongo_collection = None


def get_mongo_collection():
  global _mongo_client, _mongo_collection
  if _mongo_collection is not None:
    return _mongo_collection
  if not MONGODB_URI:
    raise RuntimeError('متغیر محیطی MONGODB_URI در تنظیمات هاست تنظیم نشده است.')
  _mongo_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=8000)
  db = _mongo_client[DB_NAME]
  _mongo_collection = db[COLLECTION_NAME]
  return _mongo_collection


# کدهای تخفیف پیش‌فرض (در دیتابیس هم ذخیره و مدیریت می‌شوند)
DEFAULT_DISCOUNT_CODES = {
    'MANI10': {
        'type': 'percent',
        'value': 10,
        'max_uses': 0,
        'used_count': 0,
        'expires_at': None,
        'active': True,
    },
    'GAMER50': {
        'type': 'fixed',
        'value': 50000,
        'max_uses': 0,
        'used_count': 0,
        'expires_at': None,
        'active': True,
    },
}

PLANS = {
    '5gb': {
        'id': '5gb',
        'button': '⚡ ۵ گیگ یک‌ماهه - ۳۸۹,۰۰۰ ت',
        'title': '۵ گیگ، یک‌ماهه',
        'volume_gb': 5.0,
        'days': 30,
        'price': 389000,
    },
    '10gb': {
        'id': '10gb',
        'button': '🔥 ۱۰ گیگ یک‌ماهه - ۵۹۸,۰۰۰ ت',
        'title': '۱۰ گیگ، یک‌ماهه',
        'volume_gb': 10.0,
        'days': 30,
        'price': 598000,
    },
    '20gb': {
        'id': '20gb',
        'button': '👑 ۲۰ گیگ یک‌ماهه - ۹۸۹,۰۰۰ ت',
        'title': '۲۰ گیگ، یک‌ماهه',
        'volume_gb': 20.0,
        'days': 30,
        'price': 989000,
    },
}

REFERRAL_ACCOUNTS = {
    '🎁 اکانت ۱۵ متیک رایگان🎁': {
        'required_invites': 30,
        'claimed_msg': 'این اکانت قبل شما به برنده اش تعلق گرفته❌️',
        'title': 'اکانت ۱۵ متیک رایگان',
    },
    '🎁 اکانت ۲۰ متیک پر کریت رایگان🎁': {
        'required_invites': 35,
        'claimed_msg': 'این اکانت قبل شما به برنده اش تعلق گرفته❗️',
        'title': 'اکانت ۲۰ متیک پر کریت رایگان',
    },
    '👑 اکانت ممندز ۴۰ متیک رایگان👑': {
        'required_invites': 40,
        'claimed_msg': 'این اکانت قبل شما به برنده اش تعلق گرفته❗️',
        'title': 'اکانت ممندز ۴۰ متیک رایگان',
    },
    '🎁 اکانت ۱۰ متیک پر کریت رایگان🎁': {
        'required_invites': 15,
        'claimed_msg': 'این اکانت قبل شما به برنده اش تعلق گرفته❗️',
        'title': 'اکانت ۱۰ متیک پر کریت رایگان',
    },
}

FREE_ACCOUNT_BUTTONS = [
    '⭐️خرید رفرال برای اکانت⭐️',
    '🔥کد اکانت رایگان🔥',
    '🎁 اکانت ۱۵ متیک رایگان🎁',
    '🎁 اکانت ۲۰ متیک پر کریت رایگان🎁',
    '👑 اکانت ممندز ۴۰ متیک رایگان👑',
    '🎁 اکانت ۱۰ متیک پر کریت رایگان🎁',
    '🎁 اکانت ۳ متیک رایگان🎁',
    '🎁 اکانت ۱۱ متیک رایگان🎁',
    '🎁پست تمپلار🎁',
    '🎁 اکانت ۳۰ فول رایگان🎁',
    '🎁 اکانت ارتری رایگان🎁',
    '🔥اکانت 10 فول رایگان🔥',
    '💥اکانت 20 فول رایگان💥',
    '🎁 اکانت روزانه 🎁',
    '🎁 40 فول رایگان',
    '💥جایزه ویژه💥',
    '🎁اکانت خام 117🎁',
    '🎁 اکانت KRM 🎁',
    '🎁پست اکانت krm حرفه ای🎁',
    '🎁پست اکانت m4🎁',
    '🎁 پست سایرن رایگان',
    '🎁 پست گوست متیک رایگان🎁',
    '🎁پست اکانت مهندسی🎁',
    '🎁پست اکانت kilo🎁',
    '🎁اکانت مهندسی خفن🎁',
    '🎁اکانت by خام🎁',
    '🎁 اکانت ۸۰ میلیونی رایگان🎁',
    '🎁 ردیم کد کالاف',
]

MAIN_MENU_BUTTONS = [
    '🎮 خرید سرویس گمینگ 🎮',
    '🔸️خرید اکانت شخصی🔸️',
    '🎁 اکانت‌های رایگان 🎁',
    '🌐 DNS اختصاصی رایگان',
    '📊 لینک دعوت (رفرال)',
    '📢 کانال تلگرام',
    '📸 پیج اینستاگرام',
    '🔄 بروزرسانی منو',
    '📊 اطلاعات و آمار ربات (ادمین)',
    '🛠️ مدیریت رفرال و حجم کاربران (ادمین)',
    '🎟 مدیریت کدهای تخفیف (ادمین)',
    '📢 ارسال پیام همگانی (ادمین)',
]

ALL_MENU_BUTTONS = MAIN_MENU_BUTTONS + FREE_ACCOUNT_BUTTONS + [
    '🔙 بازگشت به منوی اصلی'
]


def _normalize_data(raw):
  if not isinstance(raw, dict):
    raw = {}
  raw.pop('_id', None)
  if '_discount_codes' not in raw or not isinstance(
      raw['_discount_codes'], dict
  ):
    raw['_discount_codes'] = json.loads(json.dumps(DEFAULT_DISCOUNT_CODES))
  return raw


def load_data():
  col = get_mongo_collection()
  doc = col.find_one({'_id': DOC_ID})
  if doc and isinstance(doc.get('payload'), dict):
    return _normalize_data(doc['payload'])

  # مهاجرت یک‌باره از users.json محلی اگر وجود داشته باشد
  local_data = {}
  if os.path.exists(DATA_FILE):
    try:
      with open(DATA_FILE, 'r', encoding='utf-8') as f:
        loaded = json.load(f)
        if isinstance(loaded, dict):
          local_data = loaded
    except Exception:
      local_data = {}

  normalized = _normalize_data(local_data)
  save_data(normalized)
  return normalized


def save_data(data):
  normalized = _normalize_data(data)
  col = get_mongo_collection()
  col.update_one(
      {'_id': DOC_ID},
      {'$set': {'payload': normalized, 'updated_at': datetime.now().isoformat()}},
      upsert=True,
  )


def ensure_user_struct(data, user_id):
  if user_id not in data or not isinstance(data[user_id], dict):
    data[user_id] = {}
  u = data[user_id]
  u.setdefault('invites', 0)
  u.setdefault('waiting_for_code', False)
  u.setdefault('state', None)
  u.setdefault('draft_order', None)
  u.setdefault('pending_orders', {})
  u.setdefault('services', [])
  return u


def format_toman(amount: int) -> str:
  return f'{int(amount):,} تومان'


def format_rial(amount_toman: int) -> str:
  return f'{int(amount_toman) * 10:,} ریال'


def validate_discount_code(codes_dict: dict, code_str: str):
  code = code_str.strip().upper()
  rule = codes_dict.get(code)
  if not rule or not rule.get('active', True):
    return None, '❌ کد تخفیف نامعتبر یا غیرفعال است.'

  expires_at_str = rule.get('expires_at')
  if expires_at_str:
    try:
      exp_dt = datetime.fromisoformat(expires_at_str)
      if datetime.now() > exp_dt:
        return None, '⏳ مهلت استفاده از این کد تخفیف به پایان رسیده است.'
    except ValueError:
      pass

  max_uses = int(rule.get('max_uses', 0) or 0)
  used_count = int(rule.get('used_count', 0) or 0)
  if max_uses > 0 and used_count >= max_uses:
    return None, '🚫 ظرفیت استفاده از این کد تخفیف تکمیل شده است.'

  return code, None


def apply_discount(codes_dict: dict, price: int, code_str: str):
  code, err_msg = validate_discount_code(codes_dict, code_str)
  if err_msg:
    return None, 0, price, err_msg

  rule = codes_dict[code]
  if rule['type'] == 'percent':
    discount = int(round(price * int(rule['value']) / 100))
  else:
    discount = int(rule['value'])
  discount = min(discount, price)
  final_price = max(0, price - discount)
  return code, discount, final_price, None


def resolve_order(u: dict, order_id: str, user_id: str, user_obj):
  if order_id in u['pending_orders']:
    return u['pending_orders'][order_id]

  draft = u.get('draft_order')
  if isinstance(draft, dict) and draft.get('plan_key') in PLANS:
    plan_key = draft['plan_key']
    if not draft.get('order_id'):
      draft['order_id'] = order_id or f'ORD{user_id}{int(datetime.now().timestamp())}'
    draft.setdefault('order_type', 'gaming_service')
    draft.setdefault('user_id', user_id)
    draft.setdefault('username', getattr(user_obj, 'username', None) or 'ندارد')
    draft.setdefault('full_name', getattr(user_obj, 'full_name', None) or 'کاربر')
    draft.setdefault(
        'config_name', draft.get('config_name') or generate_random_config_name()
    )
    draft.setdefault('is_random_name', draft.get('is_random_name', True))
    draft.setdefault('discount_code', None)
    draft.setdefault('discount', 0)
    draft.setdefault('final_price', PLANS[plan_key]['price'])
    draft.setdefault('status', 'awaiting_payment')
    u['pending_orders'][draft['order_id']] = draft
    return draft

  if u['pending_orders']:
    last_key = list(u['pending_orders'].keys())[-1]
    return u['pending_orders'][last_key]

  fallback_id = order_id or f'ORD{user_id}{int(datetime.now().timestamp())}'
  fallback_order = {
      'order_id': fallback_id,
      'order_type': 'gaming_service',
      'user_id': user_id,
      'username': getattr(user_obj, 'username', None) or 'ندارد',
      'full_name': getattr(user_obj, 'full_name', None) or 'کاربر',
      'plan_key': '5gb',
      'config_name': generate_random_config_name(),
      'is_random_name': True,
      'discount_code': None,
      'discount': 0,
      'final_price': PLANS['5gb']['price'],
      'status': 'awaiting_payment',
  }
  u['draft_order'] = fallback_order
  u['pending_orders'][fallback_id] = fallback_order
  return fallback_order


def render_discount_codes_list(codes_dict: dict) -> str:
  if not codes_dict:
    return '🎟 <b>لیست کدهای تخفیف</b>\n\nهیچ کد تخفیفی ثبت نشده است.'

  now = datetime.now()
  lines = ['🎟 <b>لیست کدهای تخفیف</b>\n']
  for code, rule in codes_dict.items():
    dtype = rule.get('type')
    val = rule.get('value', 0)
    val_text = f'{val}%' if dtype == 'percent' else format_toman(val)

    max_uses = int(rule.get('max_uses', 0) or 0)
    used_count = int(rule.get('used_count', 0) or 0)
    uses_text = (
        f'{used_count}/{max_uses} بار'
        if max_uses > 0
        else f'{used_count} بار (نامحدود)'
    )

    exp_str = rule.get('expires_at')
    expired = False
    if exp_str:
      try:
        exp_dt = datetime.fromisoformat(exp_str)
        expired = now > exp_dt
        exp_text = exp_dt.strftime('%Y-%m-%d %H:%M')
      except ValueError:
        exp_text = 'نامشخص'
    else:
      exp_text = 'بدون انقضا'

    is_active = rule.get('active', True) and (not expired)
    status_badge = '🟢 فعال' if is_active else '🔴 غیرفعال/منقضی'

    lines.append(
        f'• <code>{code}</code> — <b>{val_text}</b> ({status_badge})\n'
        f'   📊 استفاده: {uses_text} | ⏳ انقضا: {exp_text}'
    )
  return '\n\n'.join(lines)


def generate_random_config_name():
  suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
  return f'awg_gaming_{suffix}'


def check_membership(user_id):
  for channel in CHANNELS:
    try:
      member = bot.get_chat_member(channel, user_id)
      if member.status not in ['member', 'administrator', 'creator']:
        return False
    except Exception:
      return False
  return True


def not_joined_markup():
  markup = InlineKeyboardMarkup()
  markup.add(
      InlineKeyboardButton(
          '📢 عضویت در کانال اول',
          url='https://t.me/cod_manii_yt?start=join',
      ),
      InlineKeyboardButton(
          '📢 عضویت در کانال دوم (اعتماد)',
          url='https://t.me/TRUST1_MANI?start=join',
      ),
  )
  markup.add(
      InlineKeyboardButton('🔄 بررسی عضویت', callback_data='check_join')
  )
  return markup


def main_menu(user_id):
  markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
  markup.add(
      KeyboardButton('🎮 خرید سرویس گمینگ 🎮'),
      KeyboardButton('🔸️خرید اکانت شخصی🔸️'),
  )
  markup.add(
      KeyboardButton('🎁 اکانت‌های رایگان 🎁'),
  )
  markup.add(
      KeyboardButton('🌐 DNS اختصاصی رایگان'),
      KeyboardButton('📊 لینک دعوت (رفرال)'),
  )
  markup.add(
      KeyboardButton('📢 کانال تلگرام'),
      KeyboardButton('📸 پیج اینستاگرام'),
  )
  markup.add(
      KeyboardButton('🔄 بروزرسانی منو'),
  )
  if user_id == ADMIN_ID:
    markup.add(
        KeyboardButton('📊 اطلاعات و آمار ربات (ادمین)'),
        KeyboardButton('🛠️ مدیریت رفرال و حجم کاربران (ادمین)'),
    )
    markup.add(
        KeyboardButton('🎟 مدیریت کدهای تخفیف (ادمین)'),
        KeyboardButton('📢 ارسال پیام همگانی (ادمین)'),
    )
  return markup


def free_accounts_menu():
  markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
  for i in range(0, len(FREE_ACCOUNT_BUTTONS), 2):
    chunk = FREE_ACCOUNT_BUTTONS[i : i + 2]
    markup.add(*[KeyboardButton(label) for label in chunk])
  markup.add(KeyboardButton('🔙 بازگشت به منوی اصلی'))
  return markup


def referral_buy_markup(order_id: str):
  markup = InlineKeyboardMarkup(row_width=2)
  markup.add(
      InlineKeyboardButton(
          '📋 کپی شماره کارت', callback_data=f'copy_card:{order_id}'
      ),
      InlineKeyboardButton(
          '💵 کپی مبلغ (تومان)', callback_data=f'copy_amount:{order_id}'
      ),
  )
  markup.add(
      InlineKeyboardButton(
          '📸 ارسال رسید پرداخت', callback_data=f'send_receipt:{order_id}'
      )
  )
  markup.add(
      InlineKeyboardButton('❌ انصراف و برگشت', callback_data='back_free_menu')
  )
  return markup


def admin_manage_markup():
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton(
          '👥 تغییر رفرال کاربر (+/-)', callback_data='adm_edit_ref'
      ),
      InlineKeyboardButton(
          '📦 تغییر حجم باقیمانده سرویس کاربر (+/- گیگ)',
          callback_data='adm_edit_vol',
      ),
      InlineKeyboardButton('🔙 بستن پنل مدیریت', callback_data='back_main'),
  )
  return markup


def admin_discounts_markup():
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton(
          '➕ ساخت / ویرایش کد تخفیف', callback_data='adm_disc_add'
      ),
      InlineKeyboardButton(
          '📋 مشاهده لیست کدهای تخفیف', callback_data='adm_disc_list'
      ),
      InlineKeyboardButton(
          '🗑 حذف کد تخفیف', callback_data='adm_disc_delete'
      ),
      InlineKeyboardButton('🔙 بستن پنل تخفیف', callback_data='back_main'),
  )
  return markup


def gaming_entry_markup():
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton(
          '⚡ آمنزیا وایرگارد | AmneziaWG', callback_data='awg_info'
      ),
      InlineKeyboardButton(
          '📦 سرویس‌های من (حجم و زمان باقیمانده)',
          callback_data='my_services',
      ),
      InlineKeyboardButton('🔙 بازگشت به منوی اصلی', callback_data='back_main'),
  )
  return markup


def awg_plans_markup():
  markup = InlineKeyboardMarkup(row_width=1)
  for plan_key in ['5gb', '10gb', '20gb']:
    markup.add(
        InlineKeyboardButton(
            PLANS[plan_key]['button'], callback_data=f'select_plan:{plan_key}'
        )
    )
  markup.add(
      InlineKeyboardButton('🔙 برگشت', callback_data='gaming_service_menu')
  )
  return markup


def config_name_choice_markup(plan_key: str):
  markup = InlineKeyboardMarkup(row_width=2)
  markup.add(
      InlineKeyboardButton(
          '🎲 نام پیش‌فرض (رندوم)', callback_data=f'cfg_default:{plan_key}'
      ),
      InlineKeyboardButton(
          '✏️ نام دلخواه', callback_data=f'cfg_custom:{plan_key}'
      ),
  )
  markup.add(InlineKeyboardButton('🔙 برگشت', callback_data='awg_info'))
  return markup


def checkout_markup(order_id: str, final_price: int):
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton(
          '🎟 کد تخفیف دارم', callback_data=f'discount_ask:{order_id}'
      ),
      InlineKeyboardButton(
          f'💳 پرداخت {format_toman(final_price)}',
          callback_data=f'pay_card:{order_id}',
      ),
      InlineKeyboardButton('❌ انصراف و برگشت', callback_data='awg_info'),
  )
  return markup


def card_payment_markup(order_id: str):
  markup = InlineKeyboardMarkup(row_width=2)
  markup.add(
      InlineKeyboardButton(
          '📋 کپی شماره کارت', callback_data=f'copy_card:{order_id}'
      ),
      InlineKeyboardButton(
          '💵 کپی مبلغ (تومان)', callback_data=f'copy_amount:{order_id}'
      ),
  )
  markup.add(
      InlineKeyboardButton(
          '📸 ارسال رسید پرداخت', callback_data=f'send_receipt:{order_id}'
      )
  )
  markup.add(
      InlineKeyboardButton('❌ انصراف و برگشت', callback_data='awg_info')
  )
  return markup


def render_referral_buy_text():
  return (
      '⭐️ <b>خرید رفرال برای اکانت</b> ⭐️\n\n'
      f'🎁 پکیج آماده: <b>{REFERRAL_PACK_COUNT} تا رفرال</b>\n'
      f'💰 مبلغ: <b>{format_toman(REFERRAL_PACK_PRICE)}</b>'
      f' ({format_rial(REFERRAL_PACK_PRICE)})\n'
      f'💳 شماره کارت:\n<code>{CARD_NUMBER}</code>\n'
      f'👤 به نام: <b>{CARD_HOLDER}</b>\n\n'
      '📌 برای هر تعداد کمتر از ۵۰ تا رفرال و بیشتر از ۵۰ تا رفرال،'
      ' می‌توانید به پشتیبانی پیام دهید و تهیه کنید:\n'
      '👉 @Ssmmssllpp\n\n'
      '۱. شماره کارت و مبلغ را با دکمه‌های زیر کپی کنید.\n'
      '۲. دقیقاً همین مبلغ را واریز کنید و روی «ارسال رسید پرداخت» بزنید.\n'
      '۳. پس از تایید مدیریت، بلافاصله ۵۰ رفرال به حساب شما اضافه می‌شود.'
  )


def render_gaming_intro_text():
  return (
      '🎮 <b>بخش خرید سرویس گمینگ</b>\n\n'
      '🚀 <b>آمنزیا وایرگارد | AmneziaWG</b>\n'
      '⬅️ جدیدترین پروتکل گیمینگ، غول گیمینگ جدید\n'
      '🛡️ پایداری ۱۰۰ درصد، کاهش پینگ و پکت‌لاست\n'
      '🎯 سبک‌ترین پروتکل، ریجستر خدااا، فول هدشات\n\n'
      '👇 برای مشاهده پلن‌ها یا بررسی سرویس‌های فعال خود، گزینه زیر را انتخاب'
      ' کنید:'
  )


def render_awg_plans_text():
  return (
      '🚀 <b>آمنزیا وایرگارد | AmneziaWG</b> 🆕\n'
      '📱 نرم‌افزار: <b>AmneziaWG</b>\n\n'
      '🌐 جدیدترین پروتکل گیمینگ دنیا برای اولین بار\n'
      '⚡ کاهش پینگ و جیتر، آنتی‌پکت‌لاست اختصاصی\n'
      '🌍 مولتی‌لوکیشن گیمینگ: ترکیه 🇹🇷 | آلمان 🇩🇪\n\n'
      '👇 پلن مورد نظر خود را انتخاب کنید:'
  )


def render_plan_config_text(plan: dict):
  return (
      '🏷 <b>نام کانفیگ</b>\n'
      f'🎁 پلن: <b>{plan["title"]}</b>\n'
      f'📦 حجم: <b>{plan["volume_gb"]:g} گیگ</b>\n'
      f'⏳ مدت اعتبار: <b>{plan["days"]} روز</b>\n'
      f'💰 مبلغ قابل پرداخت: <b>{format_toman(plan["price"])}</b>\n\n'
      '💡 می‌توانید نام کانفیگ را خودتان مشخص کنید یا اجازه بدهید ربات نام'
      ' رندوم بسازد.'
  )


def render_checkout_text(draft: dict):
  plan = PLANS[draft['plan_key']]
  base_price = plan['price']
  discount = draft.get('discount', 0)
  final_price = max(0, base_price - discount)
  cfg_display = (
      '🎲 رندوم' if draft.get('is_random_name', True) else draft['config_name']
  )

  discount_line = ''
  if discount > 0 and draft.get('discount_code'):
    discount_line = (
        f'🎟 کد تخفیف (<code>{draft["discount_code"]}</code>):'
        f' <b>-{format_toman(discount)}</b>\n'
    )

  return (
      '🧾 <b>تایید خرید</b>\n'
      f'📦 حجم: <b>{plan["volume_gb"]:g} گیگ</b>\n'
      f'⏳ مدت اعتبار: <b>{plan["days"]} روز</b>\n'
      f'🪪 نام کانفیگ: <b>{cfg_display}</b>\n'
      f'{discount_line}'
      f'💰 مبلغ قابل پرداخت: <b>{format_toman(final_price)}</b>\n'
      f'⚠️ کسری موجودی: <b>{format_toman(final_price)}</b>\n\n'
      '👇 با «پرداخت» همین کسری را کارت‌به‌کارت کنید؛ بعد از تایید رسید، با یک'
      ' دکمه خریدتان تمام می‌شود.\n\n'
      '✅ با تایید، سرویس فوری ساخته و تحویل داده می‌شود.'
  )


def render_card_payment_text(order: dict):
  plan = PLANS[order['plan_key']]
  final_price = order['final_price']
  return (
      '💳 <b>پرداخت کارت به کارت</b>\n\n'
      f'🛒 بابت: <b>{plan["title"]}</b>\n'
      f'🪪 نام کانفیگ: <code>{order["config_name"]}</code>\n'
      f'💰 مبلغ: <b>{format_toman(final_price)}</b>'
      f' ({format_rial(final_price)})\n'
      f'💳 شماره کارت:\n<code>{CARD_NUMBER}</code>\n'
      f'👤 به نام: <b>{CARD_HOLDER}</b>\n\n'
      '۱. شماره کارت و مبلغ را با دکمه‌های زیر کپی کنید.\n'
      '۲. دقیقاً همین مبلغ را واریز کنید.\n'
      '۳. دکمه‌ی «ارسال رسید پرداخت» را بزنید و عکس رسید را بفرستید؛ بعد از'
      ' تایید مدیریت، سرویس‌تان در همین ربات تحویل داده می‌شود.'
  )


def render_my_services_text(user_services: list):
  if not user_services:
    return (
        '📦 <b>سرویس‌های من</b>\n\n'
        '❌ شما در حال حاضر هیچ سرویس فعال یا ثبت‌شده‌ای ندارید.'
    )

  now = datetime.now()
  lines = ['📦 <b>سرویس‌های من</b>\n']
  for idx, srv in enumerate(user_services, start=1):
    total_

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

# خواندن توکن از متغیر محیطی BOT_TOKEN (بدون نوشتن توکن در کد)
TOKEN = os.environ.get('BOT_TOKEN', '').strip()
if not TOKEN:
  raise RuntimeError('متغیر محیطی BOT_TOKEN در تنظیمات هاست تنظیم نشده است.')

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

DEFAULT_GIVEAWAY_SETTINGS = {
    'enabled': False,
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
    '🎲 قرعه‌کشی',
    '🌐 DNS اختصاصی رایگان',
    '📊 لینک دعوت (رفرال)',
    '📢 کانال تلگرام',
    '📸 پیج اینستاگرام',
    '🔄 بروزرسانی منو',
    '📊 اطلاعات و آمار ربات (ادمین)',
    '🛠️ مدیریت رفرال و حجم کاربران (ادمین)',
    '🎟 مدیریت کدهای تخفیف (ادمین)',
    '🎲 مدیریت قرعه‌کشی (ادمین)',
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
  if '_giveaway_settings' not in raw or not isinstance(
      raw['_giveaway_settings'], dict
  ):
    raw['_giveaway_settings'] = json.loads(json.dumps(DEFAULT_GIVEAWAY_SETTINGS))
  raw['_giveaway_settings'].setdefault('enabled', False)
  return raw


def load_data():
  col = get_mongo_collection()
  doc = col.find_one({'_id': DOC_ID})
  if doc and isinstance(doc.get('payload'), dict):
    return _normalize_data(doc['payload'])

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


def ensure_user_struct(data, user_id, user_obj=None):
  if user_id not in data or not isinstance(data[user_id], dict):
    data[user_id] = {}
  u = data[user_id]
  u.setdefault('invites', 0)
  u.setdefault('giveaway_invites', 0)
  u.setdefault('giveaway_manual_bonus', 0)
  u.setdefault('giveaway_invited_by', None)
  u.setdefault('giveaway_counted', False)
  u.setdefault('waiting_for_code', False)
  u.setdefault('state', None)
  u.setdefault('draft_order', None)
  u.setdefault('pending_orders', {})
  u.setdefault('services', [])
  if user_obj is not None:
    u['full_name'] = getattr(user_obj, 'full_name', None) or u.get(
        'full_name', 'کاربر'
    )
    u['username'] = getattr(user_obj, 'username', None) or u.get(
        'username', ''
    )
  return u


def format_toman(amount: int) -> str:
  return f'{int(amount):,} تومان'


def format_rial(amount_toman: int) -> str:
  return f'{int(amount_toman) * 10:,} ریال'


def check_membership(user_id):
  for channel in CHANNELS:
    try:
      member = bot.get_chat_member(channel, user_id)
      if member.status not in ['member', 'administrator', 'creator']:
        return False
    except Exception:
      return False
  return True


def is_giveaway_enabled(data: dict) -> bool:
  return bool(data.get('_giveaway_settings', {}).get('enabled', False))


def _is_still_in_channels(uid_int: int) -> bool:
  return check_membership(uid_int)


def recalculate_and_get_valid_giveaway_count(data: dict, target_uid: str) -> int:
  """
    تعداد رفرال‌های معتبر قرعه‌کشی یک کاربر را محاسبه می‌کند.
    رفرال‌های معتبر کانال + تغییر دستی ادمین (giveaway_manual_bonus).
    """
  valid_count = 0
  for k, v in data.items():
    if str(k).startswith('_') or not isinstance(v, dict):
      continue
    if (
        v.get('giveaway_invited_by') == str(target_uid)
        and v.get('giveaway_counted') is True
    ):
      try:
        uid_num = int(k)
        if _is_still_in_channels(uid_num):
          valid_count += 1
        else:
          v['giveaway_counted'] = False
      except Exception:
        valid_count += 1

  user_rec = data.get(str(target_uid))
  manual_bonus = 0
  if isinstance(user_rec, dict):
    manual_bonus = int(user_rec.get('giveaway_manual_bonus', 0) or 0)

  final_count = max(0, valid_count + manual_bonus)
  if isinstance(user_rec, dict):
    user_rec['giveaway_invites'] = final_count
  return final_count


def get_giveaway_leaderboard(data: dict):
  """
    لیست رتبه‌بندی کاربران بر اساس رفرال معتبر قرعه‌کشی (نزولی).
    خروجی: لیست تاپل‌های (user_id, valid_count, full_name, username)
    """
  entries = []
  for k, v in data.items():
    if str(k).startswith('_') or not isinstance(v, dict):
      continue
    uid_str = str(k)
    cnt = recalculate_and_get_valid_giveaway_count(data, uid_str)
    full_name = v.get('full_name') or f'کاربر {uid_str}'
    username = v.get('username') or ''
    entries.append((uid_str, cnt, full_name, username))

  entries.sort(key=lambda item: (-item[1], item[0]))
  return entries


def get_user_giveaway_rank(data: dict, user_id: str):
  """
    رتبه کاربر (از ۱ به بالا) و تعداد رفرال معتبر او را برمی‌گرداند.
    """
  leaderboard = get_giveaway_leaderboard(data)
  user_cnt = recalculate_and_get_valid_giveaway_count(data, user_id)
  if user_cnt <= 0:
    return None, 0

  rank = 1
  for uid_str, cnt, _, _ in leaderboard:
    if uid_str == str(user_id):
      return rank, user_cnt
    if cnt > user_cnt:
      rank += 1
  return rank, user_cnt


def process_pending_giveaway_referral(data: dict, invited_user_id: str):
  """
    وقتی کاربر دعوت‌شده عضو کانال‌ها شد، رفرال را برای دعوت‌کننده ثبت می‌کند.
    """
  invited_u = ensure_user_struct(data, invited_user_id)
  inviter_id = invited_u.get('giveaway_invited_by')
  if not inviter_id or invited_u.get('giveaway_counted'):
    return False

  if str(inviter_id) == str(invited_user_id):
    invited_u['giveaway_invited_by'] = None
    return False

  if str(inviter_id) not in data or str(inviter_id).startswith('_'):
    invited_u['giveaway_invited_by'] = None
    return False

  try:
    if not _is_still_in_channels(int(invited_user_id)):
      return False
  except Exception:
    return False

  ensure_user_struct(data, str(inviter_id))
  invited_u['giveaway_counted'] = True
  new_total = recalculate_and_get_valid_giveaway_count(data, str(inviter_id))

  try:
    bot.send_message(
        int(inviter_id),
        '🎉 یک نفر با لینک قرعه‌کشی شما وارد شد و عضو کانال‌ها شد!\n\n'
        f'🏅 تعداد رفرال معتبر قرعه‌کشی شما: <b>{new_total} نفر</b>',
    )
  except Exception:
    pass
  return True


def render_giveaway_user_text(data: dict, user_id: str, bot_username: str):
  link = f'https://t.me/{bot_username}?start=gw_{user_id}'
  rank, cnt = get_user_giveaway_rank(data, user_id)
  rank_text = (
      f'<b>رتبه {rank}</b>' if rank is not None else '<b>بدون رتبه (۰ دعوت معتبر)</b>'
  )
  return (
      '🎲 <b>بخش قرعه‌کشی</b>\n\n'
      '✅ برای اینکه دعوت شما معتبر حساب شود، فرد دعوت‌شده باید در کانال‌های'
      ' ما عضو بماند و حساب تکراری/فیک نباشد.\n\n'
      f'🔗 لینک دعوت اختصاصی قرعه‌کشی شما:\n<code>{link}</code>\n\n'
      f'👥 تعداد دعوت‌های معتبر شما: <b>{cnt} نفر</b>\n'
      f'🏅 رتبه فعلی شما: {rank_text}'
  )


def render_giveaway_top10_text(data: dict):
  leaderboard = get_giveaway_leaderboard(data)
  top10 = [item for item in leaderboard if item[1] > 0][:10]
  if not top10:
    return '🏆 <b>۱۰ نفر برتر قرعه‌کشی</b>\n\nهنوز هیچ رفرال معتبری ثبت نشده است.'

  medals = ['🥇', '🥈', '🥉']
  lines = ['🏆 <b>۱۰ نفر برتر قرعه‌کشی (بیشترین عضو معتبر)</b>\n']
  for idx, (uid_str, cnt, full_name, username) in enumerate(top10, start=1):
    badge = medals[idx - 1] if idx <= 3 else f'<b>{idx}.</b>'
    uname_part = f' (@{username})' if username else ''
    lines.append(
        f'{badge} <b>{full_name}</b>{uname_part} | <code>{uid_str}</code> —'
        f' <b>{cnt} عضو</b>'
    )
  return '\n'.join(lines)


def giveaway_user_markup():
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton('🏅 رتبه من', callback_data='gw_my_rank'),
      InlineKeyboardButton('🔙 بازگشت به منوی اصلی', callback_data='back_main'),
  )
  return markup


def admin_giveaway_markup(data: dict):
  enabled = is_giveaway_enabled(data)
  status_btn_text = (
      '🔴 خاموش کردن قرعه‌کشی' if enabled else '🟢 روشن کردن قرعه‌کشی'
  )
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton(status_btn_text, callback_data='adm_gw_toggle'),
      InlineKeyboardButton(
          '🏆 ۱۰ نفر برتر قرعه‌کشی', callback_data='adm_gw_top10'
      ),
      InlineKeyboardButton(
          '✏️ ویرایش رفرال قرعه‌کشی کاربر (+/-)',
          callback_data='adm_gw_edit_count',
      ),
      InlineKeyboardButton('🔙 بستن پنل قرعه‌کشی', callback_data='back_main'),
  )
  return markup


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
      KeyboardButton('🎲 قرعه‌کشی'),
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
        KeyboardButton('🎲 مدیریت قرعه‌کشی (ادمین)'),
    )
    markup.add(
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
    total_gb = float(srv.get('total_gb', 0))
    used_gb = float(srv.get('used_gb', 0))
    remaining_gb = max(0.0, total_gb - used_gb)

    expires_at = datetime.fromisoformat(srv['expires_at'])
    rem_delta = expires_at - now
    rem_days = max(0, rem_delta.days)
    rem_hours = max(0, int(rem_delta.total_seconds() // 3600) % 24)

    status = (
        '🟢 فعال'
        if (expires_at > now and remaining_gb > 0)
        else '🔴 منقضی/تمام‌شده'
    )
    lines.append(
        f'{idx}️⃣ <b>{srv.get("plan_title", "سرویس گمینگ")}</b> ({status})\n'
        f'   🪪 نام کانفیگ: <code>{srv.get("config_name", "-")}</code>\n'
        f'   📊 حجم باقیمانده: <b>{remaining_gb:.2f} گیگ</b> از {total_gb:g}'
        ' گیگ\n'
        f'   ⏳ زمان باقیمانده: <b>{rem_days} روز و {rem_hours} ساعت</b>\n'
        f'   📅 انقضا: <code>{expires_at.strftime("%Y-%m-%d %H:%M")}</code>\n'
    )
  return '\n'.join(lines)


def handle_referral_account_check(chat_id, user_id, current_invites, label):
  info = REFERRAL_ACCOUNTS[label]
  req = info['required_invites']
  if current_invites >= req:
    bot.send_message(chat_id, info['claimed_msg'])
  else:
    remaining = req - current_invites
    ref_link = f'https://t.me/{(bot.get_me()).username}?start={user_id}'
    bot.send_message(
        chat_id,
        f'🎁 <b>{info["title"]}</b>\n\n'
        f'⚠️ برای دریافت این اکانت باید <b>{req} نفر</b> را دعوت کنید!\n\n'
        f'👥 تعداد دعوت‌های فعلی شما: <b>{current_invites} نفر</b>\n'
        f'❌ تعداد باقی‌مانده: <b>{remaining} نفر</b>\n\n'
        f'🔗 لینک دعوت اختصاصی شما:\n{ref_link}',
    )


def _is_forwarded_message(message) -> bool:
  return bool(
      getattr(message, 'forward_origin', None) is not None
      or getattr(message, 'forward_from', None) is not None
      or getattr(message, 'forward_from_chat', None) is not None
      or getattr(message, 'forward_sender_name', None) is not None
  )


def run_broadcast(admin_chat_id: int, message, data: dict):
  user_ids = [
      k
      for k, v in data.items()
      if not str(k).startswith('_') and isinstance(v, dict)
  ]
  sent_count = 0
  failed_count = 0
  is_forwarded = _is_forwarded_message(message)

  status_msg = bot.send_message(
      admin_chat_id,
      f'⏳ در حال ارسال همگانی به <b>{len(user_ids)}</b> کاربر...',
  )

  for uid in user_ids:
    target_chat_id = int(uid)
    try:
      if is_forwarded:
        bot.forward_message(
            chat_id=target_chat_id,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
        )
      else:
        bot.copy_message(
            chat_id=target_chat_id,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
        )
      sent_count += 1
    except Exception:
      failed_count += 1
    time.sleep(0.05)

  try:
    bot.edit_message_text(
        f'✅ ارسال پیام همگانی تمام شد!\n\n'
        f'📤 موفق: <b>{sent_count}</b> نفر\n'
        f'⚠️ ناموفق/بلاک: <b>{failed_count}</b> نفر',
        admin_chat_id,
        status_msg.message_id,
    )
  except Exception:
    bot.send_message(
        admin_chat_id,
        f'✅ ارسال پیام همگانی تمام شد!\n\n'
        f'📤 موفق: <b>{sent_count}</b> نفر\n'
        f'⚠️ ناموفق/بلاک: <b>{failed_count}</b> نفر',
    )


@bot.message_handler(commands=['start'])
def start(message):
  user_id = str(message.from_user.id)
  numeric_user_id = message.from_user.id
  args = message.text.split()

  data = load_data()
  is_new = user_id not in data
  u = ensure_user_struct(data, user_id, message.from_user)

  if len(args) > 1:
    payload = args[1].strip()
    if payload.startswith('gw_'):
      gw_inviter_id = payload[3:].strip()
      if (
          gw_inviter_id
          and gw_inviter_id != user_id
          and not gw_inviter_id.startswith('_')
          and gw_inviter_id in data
          and not u.get('giveaway_counted')
          and not u.get('giveaway_invited_by')
      ):
        u['giveaway_invited_by'] = gw_inviter_id
    elif is_new:
      inviter_id = payload
      if (
          inviter_id != user_id
          and inviter_id in data
          and not inviter_id.startswith('_')
      ):
        inviter_u = ensure_user_struct(data, inviter_id)
        inviter_u['invites'] += 1
        current_invites_inviter = inviter_u['invites']
        try:
          bot.send_message(
              inviter_id,
              '🎉 یک نفر با لینک دعوت شما وارد ربات شد!\n\n'
              f'👥 تعداد کل دعوت‌های شما: {current_invites_inviter} نفر',
          )
        except Exception:
          pass

  if not check_membership(numeric_user_id):
    save_data(data)
    bot.send_message(
        message.chat.id,
        '⚠️ برای استفاده از ربات، ابتدا باید در کانال‌های ما عضو شوید!\n\n'
        'پس از عضویت در تمام کانال‌ها، روی دکمه‌ی «بررسی عضویت» بزنید:',
        reply_markup=not_joined_markup(),
    )
    return

  process_pending_giveaway_referral(data, user_id)
  save_data(data)

  bot.send_message(
      message.chat.id,
      'سلام! منوی ربات بروز شد:',
      reply_markup=main_menu(numeric_user_id),
  )


@bot.callback_query_handler(func=lambda call: call.data == 'check_join')
def callback_check_join(call):
  user_id = call.from_user.id
  user_id_str = str(user_id)
  if check_membership(user_id):
    data = load_data()
    ensure_user_struct(data, user_id_str, call.from_user)
    process_pending_giveaway_referral(data, user_id_str)
    save_data(data)

    bot.answer_callback_query(
        call.id, '✅ تایید شد! حالا می‌تونید از ربات استفاده کنید.'
    )
    try:
      bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
      pass
    bot.send_message(
        call.message.chat.id,
        'سلام! به ربات خوش آمدید:',
        reply_markup=main_menu(user_id),
    )
  else:
    bot.answer_callback_query(
        call.id, '❌ شما هنوز در تمام کانال‌ها عضو نشده‌اید!', show_alert=True
    )


@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
  user_id = str(call.from_user.id)
  numeric_user_id = call.from_user.id
  chat_id = call.message.chat.id
  cb_data = call.data

  data = load_data()
  u = ensure_user_struct(data, user_id, call.from_user)
  codes_dict = data['_discount_codes']

  if cb_data == 'gw_my_rank':
    if not is_giveaway_enabled(data):
      save_data(data)
      bot.answer_callback_query(
          call.id, 'فعلا قرعه کشی نداریم', show_alert=True
      )
      return
    rank, cnt = get_user_giveaway_rank(data, user_id)
    save_data(data)
    if rank is not None:
      bot.answer_callback_query(
          call.id,
          f'🏅 رتبه شما: {rank} | تعداد دعوت معتبر: {cnt} نفر',
          show_alert=True,
      )
      bot.send_message(
          chat_id,
          f'🏅 <b>وضعیت شما در قرعه‌کشی</b>\n\n'
          f'• رتبه فعلی شما: <b>نفر {rank}</b>\n'
          f'• تعداد رفرال معتبر شما: <b>{cnt} نفر</b>',
      )
    else:
      bot.answer_callback_query(
          call.id,
          'هنوز رفرال معتبری در قرعه‌کشی ثبت نکرده‌اید.',
          show_alert=True,
      )
      bot.send_message(
          chat_id,
          '🏅 <b>وضعیت شما در قرعه‌کشی</b>\n\n'
          'شما هنوز هیچ رفرال معتبری ثبت نکرده‌اید و در جدول رتبه قرار'
          ' نگرفته‌اید.',
      )
    return

  if cb_data == 'adm_gw_toggle':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    current_state = is_giveaway_enabled(data)
    data['_giveaway_settings']['enabled'] = not current_state
    save_data(data)
    new_state = is_giveaway_enabled(data)
    state_label = '🟢 روشن' if new_state else '🔴 خاموش'
    try:
      bot.edit_message_text(
          f'🎲 <b>پنل مدیریت قرعه‌کشی</b>\n\nوضعیت فعلی: <b>{state_label}</b>',
          chat_id,
          call.message.message_id,
          reply_markup=admin_giveaway_markup(data),
      )
    except Exception:
      bot.send_message(
          chat_id,
          f'🎲 <b>پنل مدیریت قرعه‌کشی</b>\n\nوضعیت فعلی: <b>{state_label}</b>',
          reply_markup=admin_giveaway_markup(data),
      )
    bot.answer_callback_query(
        call.id,
        '🟢 قرعه‌کشی روشن شد.' if new_state else '🔴 قرعه‌کشی خاموش شد.',
    )
    return

  if cb_data == 'adm_gw_top10':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    text_top10 = render_giveaway_top10_text(data)
    save_data(data)
    bot.send_message(chat_id, text_top10)
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'adm_gw_edit_count':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    u['state'] = 'admin_awaiting_gw_bonus'
    save_data(data)
    bot.send_message(
        chat_id,
        '✏️ <b>ویرایش دستی تعداد رفرال قرعه‌کشی کاربر</b>\n\n'
        'آیدی عددی کاربر و مقدار تغییر را با فاصله بفرستید:\n'
        '• برای اضافه کردن: <code>123456789 +15</code> یا <code>123456789 15</code>\n'
        '• برای کم کردن: <code>123456789 -5</code>\n\n'
        'این تغییر بلافاصله در رتبه کاربر و لیست ۱۰ نفر برتر اعمال می‌شود.',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'back_main':
    u['state'] = None
    save_data(data)
    try:
      bot.delete_message(chat_id, call.message.message_id)
    except Exception:
      pass
    bot.send_message(
        chat_id, '🏠 منوی اصلی:', reply_markup=main_menu(numeric_user_id)
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'back_free_menu':
    u['state'] = None
    save_data(data)
    try:
      bot.delete_message(chat_id, call.message.message_id)
    except Exception:
      pass
    bot.send_message(
        chat_id,
        '🎁 <b>بخش اکانت‌های رایگان</b>\n\n'
        '👇 گزینه مورد نظر خود را از منوی زیر انتخاب کنید:',
        reply_markup=free_accounts_menu(),
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'adm_disc_add':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    u['state'] = 'admin_awaiting_disc_create'
    save_data(data)
    bot.send_message(
        chat_id,
        '➕ <b>ساخت یا ویرایش کد تخفیف</b>\n\n'
        'اطلاعات کد را با فاصله به این صورت بفرستید:\n'
        '<code>کد نوع مقدار حداکثر_استفاده روز_انقضا</code>\n\n'
        '• <b>نوع:</b> <code>percent</code> (درصدی) یا <code>fixed</code>'
        ' (مبلغ ثابت به تومان)\n'
        '• <b>حداکثر_استفاده:</b> عدد صحیح (مثلاً <code>20</code>؛'
        ' <code>0</code> = نامحدود)\n'
        '• <b>روز_انقضا:</b> تعداد روز اعتبار از الان (مثلاً'
        ' <code>2</code> برای ۴۸ ساعت؛ <code>0</code> = بدون انقضا)\n\n'
        'مثال‌ها:\n'
        '• <code>Amnezia39 percent 39 0 2</code>\n'
        '• <code>SOLO50 fixed 50000 0 7</code>',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'adm_disc_list':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    bot.send_message(chat_id, render_discount_codes_list(codes_dict))
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'adm_disc_delete':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    u['state'] = 'admin_awaiting_disc_delete'
    save_data(data)
    bot.send_message(
        chat_id,
        '🗑 <b>حذف کد تخفیف</b>\n\n'
        'نام کد تخفیفی که می‌خواهید حذف شود را بفرستید:\n'
        'مثال: <code>Amnezia39</code>',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'adm_edit_ref':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    u['state'] = 'admin_awaiting_ref_change'
    save_data(data)
    bot.send_message(
        chat_id,
        '👥 <b>تغییر دستی تعداد رفرال کاربر</b>\n\n'
        'آیدی عددی کاربر و مقدار تغییر را با فاصله بفرستید:\n'
        '• برای اضافه کردن: <code>123456789 +50</code> یا <code>123456789 50</code>\n'
        '• برای کم کردن: <code>123456789 -10</code>',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'adm_edit_vol':
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return
    u['state'] = 'admin_awaiting_vol_change'
    save_data(data)
    bot.send_message(
        chat_id,
        '📦 <b>تغییر دستی حجم باقیمانده سرویس کاربر</b>\n\n'
        'آیدی عددی کاربر و مقدار تغییر حجم (به گیگ) را با فاصله بفرستید:\n'
        '• برای افزایش باقیمانده: <code>123456789 +5</code>\n'
        '• برای کم کردن از حجم باقیمانده: <code>123456789 -2.5</code>',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'gaming_service_menu':
    u['state'] = None
    save_data(data)
    try:
      bot.edit_message_text(
          render_gaming_intro_text(),
          chat_id,
          call.message.message_id,
          reply_markup=gaming_entry_markup(),
      )
    except Exception:
      bot.send_message(
          chat_id,
          render_gaming_intro_text(),
          reply_markup=gaming_entry_markup(),
      )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'my_services':
    save_data(data)
    bot.send_message(
        chat_id,
        render_my_services_text(u['services']),
        reply_markup=gaming_entry_markup(),
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data == 'awg_info':
    u['state'] = None
    save_data(data)
    try:
      bot.edit_message_text(
          render_awg_plans_text(),
          chat_id,
          call.message.message_id,
          reply_markup=awg_plans_markup(),
      )
    except Exception:
      bot.send_message(
          chat_id, render_awg_plans_text(), reply_markup=awg_plans_markup()
      )
    bot.answer_callback_query(call.id)
    return

  if cb_data.startswith('select_plan:'):
    plan_key = cb_data.split(':', 1)[1]
    if plan_key not in PLANS:
      bot.answer_callback_query(call.id, '❌ پلن نامعتبر است.', show_alert=True)
      return
    plan = PLANS[plan_key]
    u['draft_order'] = {
        'order_type': 'gaming_service',
        'plan_key': plan_key,
        'config_name': None,
        'is_random_name': True,
        'discount_code': None,
        'discount': 0,
        'final_price': plan['price'],
    }
    u['state'] = None
    save_data(data)
    try:
      bot.edit_message_text(
          render_plan_config_text(plan),
          chat_id,
          call.message.message_id,
          reply_markup=config_name_choice_markup(plan_key),
      )
    except Exception:
      bot.send_message(
          chat_id,
          render_plan_config_text(plan),
          reply_markup=config_name_choice_markup(plan_key),
      )
    bot.answer_callback_query(call.id)
    return

  if cb_data.startswith('cfg_default:'):
    plan_key = cb_data.split(':', 1)[1]
    if plan_key not in PLANS:
      bot.answer_callback_query(call.id, '❌ پلن نامعتبر است.', show_alert=True)
      return
    plan = PLANS[plan_key]
    random_cfg = generate_random_config_name()
    order_id = f'ORD{numeric_user_id}{int(datetime.now().timestamp())}'

    order_obj = {
        'order_id': order_id,
        'order_type': 'gaming_service',
        'user_id': user_id,
        'username': call.from_user.username or 'ندارد',
        'full_name': call.from_user.full_name or 'کاربر',
        'plan_key': plan_key,
        'config_name': random_cfg,
        'is_random_name': True,
        'discount_code': None,
        'discount': 0,
        'final_price': plan['price'],
        'status': 'awaiting_payment',
    }
    u['draft_order'] = order_obj
    u['pending_orders'][order_id] = order_obj
    u['state'] = None
    save_data(data)

    try:
      bot.edit_message_text(
          render_checkout_text(order_obj),
          chat_id,
          call.message.message_id,
          reply_markup=checkout_markup(order_id, order_obj['final_price']),
      )
    except Exception:
      bot.send_message(
          chat_id,
          render_checkout_text(order_obj),
          reply_markup=checkout_markup(order_id, order_obj['final_price']),
      )
    bot.answer_callback_query(call.id, '🎲 نام رندوم انتخاب شد.')
    return

  if cb_data.startswith('cfg_custom:'):
    plan_key = cb_data.split(':', 1)[1]
    if plan_key not in PLANS:
      bot.answer_callback_query(call.id, '❌ پلن نامعتبر است.', show_alert=True)
      return
    u['draft_order'] = {
        'order_type': 'gaming_service',
        'plan_key': plan_key,
        'config_name': None,
        'is_random_name': False,
        'discount_code': None,
        'discount': 0,
        'final_price': PLANS[plan_key]['price'],
    }
    u['state'] = f'awaiting_custom_name:{plan_key}'
    save_data(data)

    bot.send_message(
        chat_id,
        '✏️ لطفاً <b>نام دلخواه کانفیگ</b> را بفرستید (فقط حروف انگلیسی،'
        ' اعداد و `_` یا `-`، بین ۳ تا ۲۰ کاراکتر):\n'
        'مثال: <code>mani_codm_1</code>',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data.startswith('discount_ask:'):
    order_id = cb_data.split(':', 1)[1]
    order = resolve_order(u, order_id, user_id, call.from_user)
    resolved_id = order['order_id']
    u['state'] = f'awaiting_discount:{resolved_id}'
    save_data(data)
    bot.send_message(
        chat_id,
        '🎟 لطفاً <b>کد تخفیف</b> خود را ارسال کنید:',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data.startswith('pay_card:'):
    order_id = cb_data.split(':', 1)[1]
    order = resolve_order(u, order_id, user_id, call.from_user)
    resolved_id = order['order_id']
    u['state'] = None
    save_data(data)

    try:
      bot.edit_message_text(
          render_card_payment_text(order),
          chat_id,
          call.message.message_id,
          reply_markup=card_payment_markup(resolved_id),
      )
    except Exception:
      bot.send_message(
          chat_id,
          render_card_payment_text(order),
          reply_markup=card_payment_markup(resolved_id),
      )
    bot.answer_callback_query(call.id)
    return

  if cb_data.startswith('copy_card:'):
    bot.answer_callback_query(
        call.id,
        f'💳 شماره کارت: {CARD_NUMBER}\n(برای کپی سریع روی عدد زیر بزنید)',
        show_alert=True,
    )
    bot.send_message(chat_id, f'💳 شماره کارت:\n<code>{CARD_NUMBER}</code>')
    return

  if cb_data.startswith('copy_amount:'):
    order_id = cb_data.split(':', 1)[1]
    order = resolve_order(u, order_id, user_id, call.from_user)
    amount = order['final_price']
    save_data(data)
    bot.answer_callback_query(
        call.id,
        f'💵 مبلغ قابل پرداخت: {amount:,} تومان',
        show_alert=True,
    )
    bot.send_message(chat_id, f'💵 مبلغ (تومان):\n<code>{amount}</code>')
    return

  if cb_data.startswith('send_receipt:'):
    order_id = cb_data.split(':', 1)[1]
    order = resolve_order(u, order_id, user_id, call.from_user)
    resolved_id = order['order_id']
    u['state'] = f'awaiting_receipt_photo:{resolved_id}'
    save_data(data)
    bot.send_message(
        chat_id,
        '📸 لطفاً <b>عکس رسید پرداخت</b> را همین‌جا ارسال کنید تا برای بررسی'
        ' مدیریت ثبت شود:',
    )
    bot.answer_callback_query(call.id)
    return

  if cb_data.startswith('admin_approve:') or cb_data.startswith('admin_reject:'):
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(
          call.id, '❌ فقط ادمین اجازه این کار را دارد.', show_alert=True
      )
      return

    action, target_uid, order_id = cb_data.split(':', 2)
    target_u = ensure_user_struct(data, target_uid)
    order = target_u['pending_orders'].get(order_id)

    if not order:
      bot.answer_callback_query(
          call.id, '⚠️ این سفارش قبلاً پردازش شده است.', show_alert=True
      )
      return

    if action == 'admin_reject':
      order['status'] = 'rejected'
      save_data(data)
      try:
        bot.edit_message_caption(
            chat_id,
            call.message.message_id,
            caption=(call.message.caption or '')
            + '\n\n❌ <b>رد شد توسط ادمین</b>',
        )
      except Exception:
        pass
      try:
        bot.send_message(
            int(target_uid),
            f'❌ رسید سفارش <code>{order_id}</code> تایید نشد. در صورت نیاز'
            ' با پشتیبانی @Ssmmssllpp در ارتباط باشید.',
        )
      except Exception:
        pass
      bot.answer_callback_query(call.id, '❌ سفارش رد شد.')
      return

    used_code = order.get('discount_code')
    if (
        used_code
        and used_code in codes_dict
        and not order.get('discount_counted')
    ):
      codes_dict[used_code]['used_count'] = (
          int(codes_dict[used_code].get('used_count', 0)) + 1
      )
      order['discount_counted'] = True

    if order.get('order_type') == 'referral_pack':
      ref_added = int(order.get('referral_count', REFERRAL_PACK_COUNT))
      target_u['invites'] = int(target_u.get('invites', 0)) + ref_added
      order['status'] = 'completed'
      save_data(data)

      try:
        bot.edit_message_caption(
            chat_id,
            call.message.message_id,
            caption=(call.message.caption or '')
            + f'\n\n✅ <b>تایید شد! {ref_added} رفرال به کاربر اضافه شد.</b>',
        )
      except Exception:
        pass

      try:
        bot.send_message(
            int(target_uid),
            f'✅ <b>پرداخت شما تایید شد!</b>\n\n'
            f'⭐️ تعداد <b>{ref_added} رفرال</b> به حساب شما اضافه شد.\n'
            f'👥 مجموع رفرال‌های فعلی شما: <b>{target_u["invites"]} نفر</b>\n'
            '🎁 اکنون می‌توانید در بخش اکانت‌های رایگان، اکانت خود را ثبت'
            ' کنید.',
        )
      except Exception:
        pass

      bot.send_message(
          chat_id,
          f'✅ {ref_added} رفرال با موفقیت به کاربر <code>{target_uid}</code>'
          f' اضافه شد (مجموع فعلی: {target_u["invites"]}).',
      )
      bot.answer_callback_query(call.id, '✅ رفرال‌ها اضافه شدند.')
      return

    plan = PLANS[order['plan_key']]
    order['status'] = 'approved_awaiting_file'
    u['state'] = f'admin_sending_file:{target_uid}:{order_id}'
    save_data(data)

    try:
      bot.edit_message_caption(
          chat_id,
          call.message.message_id,
          caption=(call.message.caption or '')
          + '\n\n✅ <b>تایید شد! در انتظار ارسال فایل کانفیگ توسط ادمین...</b>',
      )
    except Exception:
      pass

    try:
      bot.send_message(
          int(target_uid),
          '✅ <b>رسید پرداخت شما تایید شد!</b>\n\n'
          f'📦 پلن: <b>{plan["title"]}</b>\n'
          f'🪪 نام کانفیگ: <code>{order["config_name"]}</code>\n'
          '⏳ فایل اختصاصی AmneziaWG شما در حال آماده‌سازی و ارسال است...',
      )
    except Exception:
      pass

    bot.send_message(
        chat_id,
        '📎 <b>تایید شد!</b> اکنون فایل کانفیگ AmneziaWG (مثلاً'
        f' <code>{order["config_name"]}.conf</code> یا <code>.vpn</code>) را'
        f' برای کاربر <code>{target_uid}</code> ارسال کنید تا بلافاصله برای'
        ' او فرستاده شود:',
    )
    bot.answer_callback_query(call.id, '✅ تایید شد. فایل را بفرستید.')
    return


@bot.message_handler(
    content_types=[
        'photo',
        'video',
        'document',
        'audio',
        'voice',
        'video_note',
        'animation',
        'sticker',
    ]
)
def handle_media(message):
  numeric_user_id = message.from_user.id
  user_id = str(numeric_user_id)
  data = load_data()
  u = ensure_user_struct(data, user_id, message.from_user)

  state = u.get('state') or ''

  # ارسال همگانی مدیا یا پیام فورواردشده توسط ادمین
  if numeric_user_id == ADMIN_ID and state == 'admin_awaiting_broadcast':
    u['state'] = None
    save_data(data)
    run_broadcast(message.chat.id, message, data)
    return

  # ارسال رسید پرداخت توسط کاربر (فقط عکس)
  if message.content_type == 'photo' and state.startswith(
      'awaiting_receipt_photo:'
  ):
    order_id = state.split(':', 1)[1]
    order = resolve_order(u, order_id, user_id, message.from_user)

    order['status'] = 'pending_admin_review'
    u['state'] = None
    save_data(data)

    photo_id = message.photo[-1].file_id

    bot.send_message(
        message.chat.id,
        '⏳ <b>رسید شما دریافت شد و در حال بررسی است.</b>\n'
        'لطفاً منتظر تایید مدیریت بمانید؛ پس از تایید، نتیجه و سرویس/رفرال'
        ' برای شما ارسال می‌شود.',
        reply_markup=main_menu(numeric_user_id),
    )

    admin_markup = InlineKeyboardMarkup(row_width=2)
    admin_markup.add(
        InlineKeyboardButton(
            '✅ تایید رسید',
            callback_data=f'admin_approve:{user_id}:{order["order_id"]}',
        ),
        InlineKeyboardButton(
            '❌ رد رسید',
            callback_data=f'admin_reject:{user_id}:{order["order_id"]}',
        ),
    )

    if order.get('order_type') == 'referral_pack':
      caption = (
          '🧾 <b>رسید جدید خرید رفرال (۵۰ رفرال)</b>\n\n'
          f'🆔 کد سفارش: <code>{order["order_id"]}</code>\n'
          f'👤 کاربر: <b>{order["full_name"]}</b> (@{order["username"]}) |'
          f' <code>{user_id}</code>\n'
          f'⭐️ تعداد رفرال: <b>{order["referral_count"]} رفرال</b>\n'
          f'💰 مبلغ پرداختی: <b>{format_toman(order["final_price"])}</b>'
      )
    else:
      plan = PLANS[order['plan_key']]
      disc_info = ''
      if order.get('discount_code'):
        disc_info = (
            f'\n🎟 کد تخفیف: <code>{order["discount_code"]}</code>'
            f' (-{format_toman(order.get("discount", 0))})'
        )
      caption = (
          '🧾 <b>رسید جدید خرید سرویس گمینگ (AmneziaWG)</b>\n\n'
          f'🆔 کد سفارش: <code>{order["order_id"]}</code>\n'
          f'👤 کاربر: <b>{order["full_name"]}</b> (@{order["username"]}) |'
          f' <code>{user_id}</code>\n'
          f'📦 پلن: <b>{plan["title"]}</b> ({plan["volume_gb"]:g} گیگ /'
          f' {plan["days"]} روز)\n'
          f'🪪 نام کانفیگ: <code>{order["config_name"]}</code>{disc_info}\n'
          f'💰 مبلغ پرداختی: <b>{format_toman(order["final_price"])}</b>'
      )

    bot.send_photo(
        ADMIN_ID, photo_id, caption=caption, reply_markup=admin_markup
    )
    return

  # ارسال فایل کانفیگ توسط ادمین برای سفارش تاییدشده
  if (
      message.content_type == 'document'
      and numeric_user_id == ADMIN_ID
      and state.startswith('admin_sending_file:')
  ):
    _, target_uid, order_id = state.split(':', 2)
    target_u = ensure_user_struct(data, target_uid)
    order = target_u['pending_orders'].get(order_id)

    if not order:
      u['state'] = None
      save_data(data)
      bot.send_message(message.chat.id, '❌ سفارش مورد نظر یافت نشد.')
      return

    plan = PLANS[order['plan_key']]
    doc = message.document
    now = datetime.now()
    expires_at = now + timedelta(days=plan['days'])

    service_record = {
        'order_id': order_id,
        'plan_key': order['plan_key'],
        'plan_title': plan['title'],
        'config_name': order['config_name'],
        'total_gb': float(plan['volume_gb']),
        'used_gb': 0.0,
        'created_at': now.isoformat(),
        'expires_at': expires_at.isoformat(),
        'file_id': doc.file_id,
    }
    target_u['services'].append(service_record)
    order['status'] = 'completed'
    u['state'] = None
    save_data(data)

    try:
      bot.send_document(
          int(target_uid),
          doc.file_id,
          caption=(
              '🎉 <b>سرویس گمینگ AmneziaWG شما فعال و تحویل داده شد!</b>\n\n'
              f'📦 پلن: <b>{plan["title"]}</b>\n'
              f'📊 حجم کل: <b>{plan["volume_gb"]:g} گیگ</b>\n'
              f'⏳ مدت اعتبار: <b>{plan["days"]} روز</b>\n'
              f'🪪 نام کانفیگ: <code>{order["config_name"]}</code>\n\n'
              '💡 برای مشاهده حجم و زمان باقیمانده، وارد بخش'
              ' «🎮 خرید سرویس گمینگ 🎮» و سپس «📦 سرویس‌های من» شوید.'
          ),
      )
      bot.send_message(
          message.chat.id,
          f'✅ فایل کانفیگ با موفقیت برای کاربر <code>{target_uid}</code>'
          ' ارسال شد و سرویس در بخش «سرویس‌های من» او ثبت گردید.',
      )
    except Exception as e:
      bot.send_message(
          message.chat.id, f'⚠️ خطا در ارسال فایل به کاربر: <code>{e}</code>'
      )


@bot.message_handler(func=lambda message: True)
def handle(message):
  user_id = str(message.from_user.id)
  numeric_user_id = message.from_user.id
  text = message.text or ''

  data = load_data()
  u = ensure_user_struct(data, user_id, message.from_user)
  codes_dict = data['_discount_codes']

  if not check_membership(numeric_user_id):
    save_data(data)
    bot.send_message(
        message.chat.id,
        '⚠️ برای استفاده از ربات، ابتدا باید در کانال‌های ما عضو شوید!',
        reply_markup=not_joined_markup(),
    )
    return

  process_pending_giveaway_referral(data, user_id)
  current_invites = u.get('invites', 0)

  state = u.get('state') or ''

  # ارسال پیام همگانی متنی / لینک‌دار / فورواردشده توسط ادمین
  if numeric_user_id == ADMIN_ID and state == 'admin_awaiting_broadcast':
    if text not in ALL_MENU_BUTTONS:
      u['state'] = None
      save_data(data)
      run_broadcast(message.chat.id, message, data)
      return

  if text in ALL_MENU_BUTTONS:
    u['state'] = None
    save_data(data)

  state = u.get('state') or ''

  if numeric_user_id == ADMIN_ID and state == 'admin_awaiting_gw_bonus':
    parts = text.strip().split()
    if len(parts) != 2:
      bot.send_message(
          message.chat.id,
          '❌ فرمت اشتباه است. مثال: <code>123456789 +15</code> یا'
          ' <code>123456789 -5</code>',
      )
      return
    target_uid, delta_str = parts[0], parts[1]
    try:
      delta_val = int(delta_str)
    except ValueError:
      bot.send_message(message.chat.id, '❌ مقدار تغییر باید عدد صحیح باشد.')
      return

    target_u = ensure_user_struct(data, target_uid)
    old_total = recalculate_and_get_valid_giveaway_count(data, target_uid)
    old_bonus = int(target_u.get('giveaway_manual_bonus', 0) or 0)
    new_bonus = old_bonus + delta_val
    target_u['giveaway_manual_bonus'] = new_bonus
    new_total = recalculate_and_get_valid_giveaway_count(data, target_uid)
    u['state'] = None
    save_data(data)

    bot.send_message(
        message.chat.id,
        f'✅ تعداد رفرال قرعه‌کشی کاربر <code>{target_uid}</code> از'
        f' <b>{old_total}</b> به <b>{new_total}</b> تغییر یافت.',
    )
    return

  if numeric_user_id == ADMIN_ID and state == 'admin_awaiting_disc_create':
    parts = text.strip().split()
    if len(parts) != 5:
      bot.send_message(
          message.chat.id,
          '❌ فرمت اشتباه است. دقیقاً ۵ مقدار با فاصله بفرستید:\n'
          '<code>کد نوع مقدار حداکثر_استفاده روز_انقضا</code>\n'
          'مثال: <code>Amnezia39 percent 39 0 2</code>',
      )
      return

    code_name = parts[0].strip().upper()
    dtype = parts[1].strip().lower()
    if dtype not in ('percent', 'fixed'):
      bot.send_message(
          message.chat.id,
          '❌ نوع تخفیف باید <code>percent</code> یا <code>fixed</code> باشد.',
      )
      return

    try:
      val = int(parts[2])
      max_uses = int(parts[3])
      exp_days = int(parts[4])
    except ValueError:
      bot.send_message(
          message.chat.id,
          '❌ مقدار، حداکثر استفاده و روز انقضا باید عدد صحیح باشند.',
      )
      return

    if val <= 0 or (dtype == 'percent' and val > 100):
      bot.send_message(
          message.chat.id,
          '❌ مقدار تخفیف نامعتبر است (درصد باید بین ۱ تا ۱۰۰ و مبلغ ثابت'
          ' بزرگ‌تر از صفر باشد).',
      )
      return

    if max_uses < 0 or exp_days < 0:
      bot.send_message(
          message.chat.id,
          '❌ حداکثر استفاده و روز انقضا نمی‌توانند منفی باشند.',
      )
      return

    expires_at_iso = (
        (datetime.now() + timedelta(days=exp_days)).isoformat()
        if exp_days > 0
        else None
    )
    prev_used = int(codes_dict.get(code_name, {}).get('used_count', 0))

    codes_dict[code_name] = {
        'type': dtype,
        'value': val,
        'max_uses': max_uses,
        'used_count': prev_used,
        'expires_at': expires_at_iso,
        'active': True,
    }
    u['state'] = None
    save_data(data)

    exp_label = (
        datetime.fromisoformat(expires_at_iso).strftime('%Y-%m-%d %H:%M')
        if expires_at_iso
        else 'بدون انقضا'
    )
    uses_label = f'{max_uses} بار' if max_uses > 0 else 'نامحدود'
    val_label = f'{val}%' if dtype == 'percent' else format_toman(val)

    bot.send_message(
        message.chat.id,
        f'✅ کد تخفیف <code>{code_name}</code> ذخیره شد!\n\n'
        f'• میزان تخفیف: <b>{val_label}</b>\n'
        f'• سقف استفاده: <b>{uses_label}</b>\n'
        f'• تاریخ انقضا: <b>{exp_label}</b>',
    )
    return

  if numeric_user_id == ADMIN_ID and state == 'admin_awaiting_disc_delete':
    code_name = text.strip().upper()
    if code_name not in codes_dict:
      bot.send_message(
          message.chat.id, f'❌ کد تخفیف <code>{code_name}</code> پیدا نشد.'
      )
      return
    del codes_dict[code_name]
    u['state'] = None
    save_data(data)
    bot.send_message(
        message.chat.id, f'🗑 کد تخفیف <code>{code_name}</code> حذف شد.'
    )
    return

  if numeric_user_id == ADMIN_ID and state == 'admin_awaiting_ref_change':
    parts = text.strip().split()
    if len(parts) != 2:
      bot.send_message(
          message.chat.id,
          '❌ فرمت اشتباه است. مثال: <code>123456789 +50</code> یا'
          ' <code>123456789 -10</code>',
      )
      return
    target_uid, delta_str = parts[0], parts[1]
    try:
      delta_val = int(delta_str)
    except ValueError:
      bot.send_message(message.chat.id, '❌ مقدار رفرال باید عدد صحیح باشد.')
      return

    target_u = ensure_user_struct(data, target_uid)
    old_val = int(target_u.get('invites', 0))
    new_val = max(0, old_val + delta_val)
    target_u['invites'] = new_val
    u['state'] = None
    save_data(data)

    bot.send_message(
        message.chat.id,
        f'✅ رفرال کاربر <code>{target_uid}</code> از <b>{old_val}</b> به'
        f' <b>{new_val}</b> تغییر یافت.',
    )
    return

  if numeric_user_id == ADMIN_ID and state == 'admin_awaiting_vol_change':
    parts = text.strip().split()
    if len(parts) != 2:
      bot.send_message(
          message.chat.id,
          '❌ فرمت اشتباه است. مثال: <code>123456789 +5</code> یا'
          ' <code>123456789 -2.5</code>',
      )
      return
    target_uid, delta_str = parts[0], parts[1]
    try:
      delta_gb = float(delta_str)
    except ValueError:
      bot.send_message(message.chat.id, '❌ مقدار حجم باید عدد باشد.')
      return

    target_u = ensure_user_struct(data, target_uid)
    if not target_u.get('services'):
      bot.send_message(
          message.chat.id,
          f'❌ کاربر <code>{target_uid}</code> هیچ سرویس ثبت‌شده‌ای ندارد.',
      )
      return

    srv = target_u['services'][-1]
    total_gb = float(srv.get('total_gb', 0))
    used_gb = float(srv.get('used_gb', 0))
    current_rem = max(0.0, total_gb - used_gb)
    new_rem = max(0.0, current_rem + delta_gb)
    srv['used_gb'] = max(0.0, round(total_gb - new_rem, 4))
    u['state'] = None
    save_data(data)

    bot.send_message(
        message.chat.id,
        f'✅ حجم باقیمانده آخرین سرویس کاربر <code>{target_uid}</code>'
        f' (<code>{srv.get("config_name", "-")}</code>) از'
        f' <b>{current_rem:.2f} گیگ</b> به <b>{new_rem:.2f} گیگ</b> تغییر یافت.',
    )
    return

  if state.startswith('awaiting_custom_name:'):
    plan_key = state.split(':', 1)[1]
    clean_name = text.strip()
    valid_chars = set(string.ascii_letters + string.digits + '_-')
    if not (3 <= len(clean_name) <= 20) or not set(clean_name).issubset(
        valid_chars
    ):
      bot.send_message(
          message.chat.id,
          '❌ نام کانفیگ باید بین ۳ تا ۲۰ کاراکتر و فقط شامل حروف انگلیسی،'
          ' اعداد، `_` یا `-` باشد. لطفاً دوباره بفرستید:',
      )
      return

    plan = PLANS[plan_key]
    order_id = f'ORD{numeric_user_id}{int(datetime.now().timestamp())}'
    order_obj = {
        'order_id': order_id,
        'order_type': 'gaming_service',
        'user_id': user_id,
        'username': message.from_user.username or 'ندارد',
        'full_name': message.from_user.full_name or 'کاربر',
        'plan_key': plan_key,
        'config_name': clean_name,
        'is_random_name': False,
        'discount_code': None,
        'discount': 0,
        'final_price': plan['price'],
        'status': 'awaiting_payment',
    }
    u['draft_order'] = order_obj
    u['pending_orders'][order_id] = order_obj
    u['state'] = None
    save_data(data)

    bot.send_message(
        message.chat.id,
        render_checkout_text(order_obj),
        reply_markup=checkout_markup(order_id, order_obj['final_price']),
    )
    return

  if state.startswith('awaiting_discount:'):
    order_id = state.split(':', 1)[1]
    order = resolve_order(u, order_id, user_id, message.from_user)

    plan = PLANS[order['plan_key']]
    applied_code, discount_amt, final_amt, err_msg = apply_discount(
        codes_dict, plan['price'], text
    )
    if applied_code is None:
      bot.send_message(
          message.chat.id,
          f'{err_msg}\nکد صحیح را بفرستید یا روی «پرداخت» بزنید:',
      )
      return

    order['discount_code'] = applied_code
    order['discount'] = discount_amt
    order['final_price'] = final_amt
    u['state'] = None
    save_data(data)

    bot.send_message(
        message.chat.id,
        f'✅ کد تخفیف <code>{applied_code}</code> اعمال شد!\n\n'
        + render_checkout_text(order),
        reply_markup=checkout_markup(order['order_id'], order['final_price']),
    )
    return

  if u.get('waiting_for_code', False):
    if text not in ALL_MENU_BUTTONS:
      u['waiting_for_code'] = False
      save_data(data)

      if text.strip() == 'manifree46':
        bot.send_message(
            message.chat.id,
            '🎁 اطلاعات اکانت رایگان شما:\n\nnaruto-@gmail.com\ntauro2130',
            reply_markup=free_accounts_menu(),
        )
      else:
        bot.send_message(
            message.chat.id,
            '❌ کد وارد شده نامعتبر یا اشتباه است!',
            reply_markup=free_accounts_menu(),
        )
      return

  if text == '🎲 قرعه‌کشی':
    if not is_giveaway_enabled(data):
      save_data(data)
      bot.send_message(
          message.chat.id,
          'فعلا قرعه کشی نداریم برای اطلاعات بیشتر داخل کانال عضو شین'
          ' @cod_manii_yt',
      )
      return
    bot_username = bot.get_me().username
    txt = render_giveaway_user_text(data, user_id, bot_username)
    save_data(data)
    bot.send_message(
        message.chat.id,
        txt,
        reply_markup=giveaway_user_markup(),
    )

  elif text == '🎲 مدیریت قرعه‌کشی (ادمین)':
    if numeric_user_id == ADMIN_ID:
      state_label = '🟢 روشن' if is_giveaway_enabled(data) else '🔴 خاموش'
      save_data(data)
      bot.send_message(
          message.chat.id,
          f'🎲 <b>پنل مدیریت قرعه‌کشی</b>\n\nوضعیت فعلی: <b>{state_label}</b>',
          reply_markup=admin_giveaway_markup(data),
      )
    else:
      bot.send_message(message.chat.id, '❌ شما به این بخش دسترسی ندارید.')

  elif text == '🎮 خرید سرویس گمینگ 🎮':
    bot.send_message(
        message.chat.id,
        render_gaming_intro_text(),
        reply_markup=gaming_entry_markup(),
    )

  elif text == '🔸️خرید اکانت شخصی🔸️':
    bot.send_message(
        message.chat.id,
        'اگر اکانت شخصی میخوایید فقط خودتون روش پلی بدین با هزینه مناسب فقط'
        ' کافیه تو پی وی بگین تو چه رنج قیمتی اکانت میخوایید.\n@Ssmmssllpp\n\nلطفا'
        ' قبل هرچیزی قوانین قبل خرید رو با حوصله چک مرور چک کنین📛👇\n'
        'https://t.me/TRUST1_MANI/31',
    )

  elif text == '🎁 اکانت‌های رایگان 🎁':
    u['waiting_for_code'] = False
    save_data(data)
    bot.send_message(
        message.chat.id,
        '🎁 <b>بخش اکانت‌های رایگان</b>\n\n'
        '👇 گزینه مورد نظر خود را از منوی زیر انتخاب کنید:',
        reply_markup=free_accounts_menu(),
    )

  elif text == '🔙 بازگشت به منوی اصلی':
    u['waiting_for_code'] = False
    save_data(data)
    bot.send_message(
        message.chat.id,
        '🏠 به منوی اصلی بازگشتید:',
        reply_markup=main_menu(numeric_user_id),
    )

  elif text == '⭐️خرید رفرال برای اکانت⭐️':
    order_id = f'REF{numeric_user_id}{int(datetime.now().timestamp())}'
    order_obj = {
        'order_id': order_id,
        'order_type': 'referral_pack',
        'user_id': user_id,
        'username': message.from_user.username or 'ندارد',
        'full_name': message.from_user.full_name or 'کاربر',
        'referral_count': REFERRAL_PACK_COUNT,
        'final_price': REFERRAL_PACK_PRICE,
        'status': 'awaiting_payment',
    }
    u['pending_orders'][order_id] = order_obj
    u['state'] = None
    save_data(data)

    bot.send_message(
        message.chat.id,
        render_referral_buy_text(),
        reply_markup=referral_buy_markup(order_id),
    )

  elif text in REFERRAL_ACCOUNTS:
    handle_referral_account_check(
        message.chat.id, user_id, current_invites, text
    )

  elif text == '🔥کد اکانت رایگان🔥':
    u['waiting_for_code'] = True
    save_data(data)
    bot.send_message(
        message.chat.id,
        'شما میتوانید کدها را از استوری اینستاگرام و انجام وظایف تحویل بگیرید و'
        ' اکانت رایگان دریافت کنید. شرایطش هم این است که هر روز استوری‌ها را چک'
        ' کنید؛ داخل استوری یا دایرکت برایتان کد ارسال می‌شود و با استفاده از'
        ' این کد می‌توانید از ربات اکانت رایگان تحویل بگیرید. ❗️\n\nلطفاً کد دریافتی'
        ' خود را ارسال کنید:',
    )

  elif text == '🎁پست تمپلار🎁':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت پست تمپلار شما:\n\ncarlos11cod@hotmail.com\ncarlos11cod',
    )

  elif text == '🎁 اکانت ۱۱ متیک رایگان🎁':
    bot.send_message(
        message.chat.id,
        '❌ این اکانت به برنده اش تعلق گرفته برای دیدن تحویل اکانت هم این لینک'
        ' رو چک کنین رضایت تحویل 👇\nhttps://t.me/TRUST1_MANI/50\n\nاگر میخوای'
        ' برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۳ متیک رایگان🎁',
    )

  elif text == '🎁 اکانت ۳ متیک رایگان🎁':
    bot.send_message(
        message.chat.id,
        '❌ این اکانت به برنده اش تعلق گرفته برای دیدن تحویل اکانت هم این لینک'
        ' رو چک کنین رضایت تحویل 👇\nhttps://t.me/TRUST1_MANI/51\n\nاگر میخوای'
        ' برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۱۵ متیک رایگان🎁',
    )

  elif text == '🎁 اکانت ۳۰ فول رایگان🎁':
    bot.send_message(
        message.chat.id,
        '❌ این اکانت به برنده اش تعلق گرفته برای دیدن تحویل اکانت هم این لینک'
        ' رو چک کنین رضایت تحویل 👇\nhttps://t.me/TRUST1_MANI/33\n\nاگر میخوای'
        ' برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۳ متیک رایگان🎁',
    )

  elif text == '🎁 اکانت ارتری رایگان🎁':
    bot.send_message(
        message.chat.id,
        '❌ این اکانت به برنده اش تعلق گرفته برای دیدن تحویل اکانت هم این لینک'
        ' رو چک کنین رضایت تحویل 👇\nhttps://t.me/TRUST1_MANI/36\n\nاگر میخوای'
        ' برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۳ متیک رایگان🎁',
    )

  elif text == '🔥اکانت 10 فول رایگان🔥':
    bot.send_message(
        message.chat.id,
        '❌ این اکانت به برنده اش تعلق گرفته برای دیدن تحویل اکانت هم این لینک'
        ' رو چک کنین رضایت تحویل 👇\nhttps://t.me/TRUST1_MANI/30\n\nاگر میخوای'
        ' برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۳ متیک رایگان🎁',
    )

  elif text == '🎁 اکانت روزانه 🎁':
    bot.send_message(message.chat.id, '❌ این گزینه فعلا خاموش شده است.')

  elif text == '🎁 40 فول رایگان':
    bot.send_message(
        message.chat.id,
        '❌ این اکانت به برنده اش تعلق گرفته برای دیدن تحویل اکانت هم این لینک'
        ' رو چک کنن چک رضایت تحویل رو چک کنن:\nhttps://t.me/TRUST1_MANI/28\n\nاگر'
        ' میخوای برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۳ متیک رایگان🎁',
    )

  elif text == '💥اکانت 20 فول رایگان💥':
    bot.send_message(
        message.chat.id,
        '❌ این اکانت به برنده اش تعلق گرفته برای دیدن تحویل اکانت هم این لینک'
        ' رو چک کنین رضایت تحویل 👇\nhttps://t.me/TRUST1_MANI/29\n\nاگر میخوای'
        ' برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۳ متیک رایگان🎁',
    )

  elif text == '💥جایزه ویژه💥':
    bot.send_message(
        message.chat.id,
        'برای شرکت در جایزه ویژه لطفا ۳ پست اخر اینستاگرام لایک سیو شیر کنین به'
        ' 10 نفر هم ارسال کنین اسکرین شات شو به این ایدی زیر ارسال کنین و جایزه'
        ' تون تحویل بگیرین❤️\n\n🆔 @Ssmmssllpp',
    )

  elif text == '🎁اکانت خام 117🎁':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت خام 117 شما:\n\nparsa.parsa.92@gmail.com\nparsacallaf92',
    )

  elif text == '🎁 اکانت KRM 🎁':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت KRM شما:\n\narashmehrabi138712@gmail.com\nmahdiznj1386\n\n⚠️'
        ' لطفاً پس از ورود اطلاعات را تغییر دهید.',
    )

  elif text == '🎁پست اکانت krm حرفه ای🎁':
    bot.send_message(
        message.chat.id,
        'elizeu.lucs0@gmail.com\nDureza@1998',
    )

  elif text == '🎁پست اکانت m4🎁':
    bot.send_message(
        message.chat.id,
        'prshanrad5@gmail.com\n(D.H.1.AHX)',
    )

  elif text == '🎁 پست سایرن رایگان':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت پست سایرن رایگان شما:\n\n📧 ایمیل:'
        ' Giselhrndz@gmail.com\n🔑 پسورد: Liam180420\n\n⚠️ لطفاً پس از ورود'
        ' اطلاعات را تغییر دهید.',
    )

  elif text == '🎁 پست گوست متیک رایگان🎁':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت پست گوست متیک رایگان شما:\n\n📧 ایمیل:'
        ' keyvan.hozouri@yahoo.com\n🔑 پسورد: Kh112288\n\n⚠️ لطفاً پس از ورود'
        ' اطلاعات را تغییر دهید.',
    )

  elif text == '🎁پست اکانت مهندسی🎁':
    bot.send_message(
        message.chat.id, 'teavatai@gmail.com\nArnoldrmtr01'
    )

  elif text == '🎁پست اکانت kilo🎁':
    bot.send_message(
        message.chat.id, 'wendycastaneda@gmail.com\nwendy1921'
    )

  elif text == '🎁اکانت مهندسی خفن🎁':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت مهندسی خفن شما:\n\ncatarinaloboo2@gmail.com\n253418873',
    )

  elif text == '🎁اکانت by خام🎁':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت by خام شما:\n\nfallahail240@gmail.com\n29121356',
    )

  elif text == '🎁 اکانت ۸۰ میلیونی رایگان🎁':
    bot.send_message(
        message.chat.id,
        '🎁 اطلاعات اکانت ۸۰ میلیونی رایگان شما:\n\n📧 ایمیل:'
        ' imamirnazari@gmail.com\n🔑 پسورد: meysam2020\n\n⚠️ لطفاً پس از ورود'
        ' اطلاعات را تغییر دهید.',
    )

  elif text == '🎁 ردیم کد کالاف':
    if current_invites >= 1:
      bot.send_message(
          message.chat.id,
          'DCEPZBZKFD\nDCCKZBZNB5\nDCCJZBZN4J\nDCCHZBZR3K\nDCCGZBZNCX\nDBGOZBZD8M\n'
          'DAVAZBZ9EP\nDAVCZBZA9M\nDAVBZBZX5A\nDBDKZBZQUU\nDBDJZBZAJU\nDAVGZBZRN6\n'
          'DBVPZBZNDX\nDBVHZBZUF3\nDBVNZBZBQW\nWELOVEMOM\nDCUPZBZ84M\nCTULZBZBXP\n'
          'CTJQZBZAFS\nCTJNZBZKJ8\nCUAMZBZFCF\n\n⚠️ نکته: اگر موقع زدن بعضی از'
          ' این کدها ارور داد، یعنی ظرفیت آن کد پر شده یا منقضی شده است؛ چون'
          ' کدهای اینستاگرام و بازی‌ها ظرفیت محدودی دارند. اول کدهای بالای لیست را'
          ' تست کنید.',
      )
    else:
      ref_link = f'https://t.me/{(bot.get_me()).username}?start={user_id}'
      bot.send_message(
          message.chat.id,
          f'⚠️ برای دریافت ردیم کدهای کالاف، باید حداقل ۱ نفر را دعوت کرده'
          f' باشید!\n\n👥 تعداد دعوت‌های فعلی شما: {current_invites} نفر\n❌'
          f' تعداد باقی‌مانده: ۱ نفر\n\n🔗 لینک دعوت اختصاصی شما:\n{ref_link}',
      )

  elif text == '📊 لینک دعوت (رفرال)':
    ref_link = f'https://t.me/{(bot.get_me()).username}?start={user_id}'
    bot.send_message(
        message.chat.id,
        f'📊 وضعیت دعوت‌های شما: {current_invites} نفر\n\n🔗 لینک اختصاصی'
        f' شما:\n{ref_link}',
    )

  elif text == '🌐 DNS اختصاصی رایگان':
    bot.send_message(
        message.chat.id,
        '✔️‌Android(🇩🇪👑)\n\n1.1.1.1🟢🟢\n'
        '                 \n178.20.92.200🟢🟢\n \n2001:6f18:c3a9::ab30❤️🇩🇪'
        '\n♾\n2001:f083:6d2a::d92f❤️🇩🇪\n\n👑کانال مارو به دوستان خود معرفی'
        ' کنید',
    )

  elif text == '📢 کانال تلگرام':
    bot.send_message(
        message.chat.id,
        '📢 کانال‌های ما:\n1️⃣ https://t.me/cod_manii_yt\n2️⃣'
        ' https://t.me/TRUST1_MANI',
    )

  elif text == '📸 پیج اینستاگرام':
    bot.send_message(
        message.chat.id,
        '📸 پیج اینستاگرام'
        ' ما:\nhttps://www.instagram.com/maniiii.yt?igsh=ZWp6ZHdhMjloY2Jh',
    )

  elif text == '🔄 بروزرسانی منو':
    u['waiting_for_code'] = False
    save_data(data)
    bot.send_message(
        message.chat.id,
        '✅ منوی شما با موفقیت بروزرسانی شد و آخرین تغییرات اعمال گردید:',
        reply_markup=main_menu(numeric_user_id),
    )

  elif text == '📊 اطلاعات و آمار ربات (ادمین)':
    if numeric_user_id == ADMIN_ID:
      total_users = len([k for k in data.keys() if not str(k).startswith('_')])
      bot.send_message(
          message.chat.id,
          f'📊 آمار ربات:\n\n👥 کل کاربرانی که ربات را استارت کرده‌اند:'
          f' {total_users} نفر',
      )
    else:
      bot.send_message(message.chat.id, '❌ شما به این بخش دسترسی ندارید.')

  elif text == '🛠️ مدیریت رفرال و حجم کاربران (ادمین)':
    if numeric_user_id == ADMIN_ID:
      bot.send_message(
          message.chat.id,
          '🛠️ <b>پنل مدیریت رفرال و حجم سرویس کاربران</b>\n\n'
          '👇 بخش مورد نظر را انتخاب کنید:',
          reply_markup=admin_manage_markup(),
      )
    else:
      bot.send_message(message.chat.id, '❌ شما به این بخش دسترسی ندارید.')

  elif text == '🎟 مدیریت کدهای تخفیف (ادمین)':
    if numeric_user_id == ADMIN_ID:
      bot.send_message(
          message.chat.id,
          '🎟 <b>پنل مدیریت کدهای تخفیف</b>\n\n'
          '👇 گزینه مورد نظر را انتخاب کنید:',
          reply_markup=admin_discounts_markup(),
      )
    else:
      bot.send_message(message.chat.id, '❌ شما به این بخش دسترسی ندارید.')

  elif text == '📢 ارسال پیام همگانی (ادمین)':
    if numeric_user_id == ADMIN_ID:
      u['state'] = 'admin_awaiting_broadcast'
      save_data(data)
      bot.send_message(
          message.chat.id,
          '📢 <b>ارسال پیام همگانی</b>\n\n'
          'پیام خود را بفرستید یا <b>فوروارد</b> کنید (متن لینک‌دار، عکس،'
          ' فیلم، فایل، ویس یا هر پیام فورواردی دقیقاً به همان شکل برای همه'
          ' کاربران ارسال می‌شود):',
      )
    else:
      bot.send_message(message.chat.id, '❌ شما به این بخش دسترسی ندارید.')


print('Bot is running perfectly...')
bot.remove_webhook()
bot.infinity_polling()

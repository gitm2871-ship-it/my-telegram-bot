from datetime import datetime, timedelta
import json
import os
import random
import string
import telebot
from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

# توکن جدید و امن ربات
TOKEN = '8873507987:AAETldxefKPzr9nwcaHolVAyZ2dcxvO8hbI'
ADMIN_ID = 6903327854
bot = telebot.TeleBot(TOKEN)

DATA_FILE = 'users.json'
CARD_NUMBER = '5859831182682566'
CARD_HOLDER = 'میکاییل پناهی'
CHANNELS = ['@cod_manii_yt', '@TRUST1_MANI']

# تعریف دقیق پلن‌های آمنزیا وایرگارد
PLANS = {
    '5g': {
        'label': '5 گیگ یکماهه - 389,000 ت',
        'plan_title': '5 گیگ, یکماهه',
        'gb': 5,
        'days': 30,
        'price': 389000,
    },
    '10g': {
        'label': '10 گیگ یکماهه - 598,000 ت',
        'plan_title': '10 گیگ, یکماهه',
        'gb': 10,
        'days': 30,
        'price': 598000,
    },
    '20g': {
        'label': '20 گیگ یکماهه - 989,000 ت',
        'plan_title': '20 گیگ, یکماهه',
        'gb': 20,
        'days': 30,
        'price': 989000,
    },
}

# کدهای تخفیف نمونه (type: "percent" یا "amount")
DISCOUNT_CODES = {
    'MANI10': {'type': 'percent', 'value': 10},
    'OFF50': {'type': 'amount', 'value': 50000},
}

# وضعیت موقت ادمین برای ارسال فایل پس از تایید رسید
# ساختار: {str(admin_id): {"target_user_id": "...", "order_id": "...", "draft": ...}}
admin_pending_delivery = {}

# وضعیت موقت ادمین برای آپدیت حجم مصرف‌شده یک سرویس خاص
# ساختار: {str(admin_id): {"target_user_id": "...", "order_id": "..."}}
admin_pending_usage = {}

# وضعیت موقت ادمین برای افزودن حجم یا تمدید روز یک سرویس خاص
# ساختار: {str(admin_id): {"target_user_id": "...", "order_id": "...", "action": "add_gb" | "extend_days"}}
admin_pending_modify = {}


def load_data():
  if os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
      return json.load(f)
  return {}


def save_data(data):
  with open(DATA_FILE, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


def ensure_user_schema(data, user_id):
  if user_id not in data or not isinstance(data[user_id], dict):
    data[user_id] = {}
  u = data[user_id]
  u.setdefault('invites', 0)
  u.setdefault('waiting_for_code', False)
  u.setdefault('state', None)  # waiting_custom_name | waiting_discount | waiting_receipt | admin_waiting_lookup_uid
  u.setdefault('draft_order', None)
  u.setdefault('services', [])
  return u


def generate_random_config_name():
  suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
  return f'amz_{suffix}'


def format_toman(amount):
  return f'{int(amount):,} تومان'


def format_rial(amount):
  return f'{int(amount) * 10:,} ریال'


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
          '📢 عضويت در کانال اول',
          url='https://t.me/cod_manii_yt?start=join',
      ),
      InlineKeyboardButton(
          '📢 عضويت در کانال دوم (اعتماد)',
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
      KeyboardButton('🔸️خرید اکانت شخصی🔸️'),
      KeyboardButton('🔥کد اکانت رایگان🔥'),
  )
  markup.add(
      KeyboardButton('🎮 خرید سرویس گیمینگ'),
      KeyboardButton('🎁 اکانت ۸ فول رایگان🎁'),
      KeyboardButton('🎁 اکانت ۳ متیک رایگان🎁'),
      KeyboardButton('🎁 اکانت ۱۱ متیک رایگان🎁'),
      KeyboardButton('🎁پست تمپلار🎁'),
      KeyboardButton('🎁 اکانت ۳۰ فول رایگان🎁'),
      KeyboardButton('🎁 اکانت ارتری رایگان🎁'),
      KeyboardButton('🔥اکانت 10 فول رایگان🔥'),
      KeyboardButton('💥اکانت 20 فول رایگان💥'),
      KeyboardButton('🎁 اکانت روزانه 🎁'),
      KeyboardButton('🎁 40 فول رایگان'),
      KeyboardButton('💥جایزه ویژه💥'),
      KeyboardButton('🎁اکانت خام 117🎁'),
      KeyboardButton('🎁 اکانت KRM 🎁'),
      KeyboardButton('🎁پست اکانت krm حرفه ای🎁'),
      KeyboardButton('🎁پست اکانت m4🎁'),
      KeyboardButton('🎁 پست سایرن رایگان'),
      KeyboardButton('🎁 پست گوست متیک رایگان🎁'),
      KeyboardButton('🎁پست اکانت مهندسی🎁'),
      KeyboardButton('🎁پست اکانت kilo🎁'),
      KeyboardButton('🎁اکانت مهندسی خفن🎁'),
      KeyboardButton('🎁اکانت by خام🎁'),
      KeyboardButton('🎁 اکانت ۸۰ میلیونی رایگان🎁'),
      KeyboardButton('🎁 ردیم کد کالاف'),
      KeyboardButton('📊 لینک دعوت (رفرال)'),
      KeyboardButton('🌐 DNS اختصاصی رایگان'),
      KeyboardButton('📢 کانال تلگرام'),
      KeyboardButton('📸 پیج اینستاگرام'),
      KeyboardButton('🔄 بروزرسانی منو'),
  )
  if user_id == ADMIN_ID:
    markup.add(
        KeyboardButton('🛠️ مدیریت سرویس‌های کاربران (ادمین)'),
        KeyboardButton('📊 اطلاعات و آمار ربات (ادمین)'),
    )
  return markup


def gaming_service_entry_markup():
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton(
          'آمنزیا وایرگارد | amneziawg',
          callback_data='amz_intro',
      ),
      InlineKeyboardButton(
          '📦 سرویس‌های من',
          callback_data='my_services',
      ),
  )
  return markup


def amnezia_plans_markup():
  markup = InlineKeyboardMarkup(row_width=1)
  for key, plan in PLANS.items():
    markup.add(
        InlineKeyboardButton(
            plan['label'],
            callback_data=f'select_plan:{key}',
        )
    )
  markup.add(
      InlineKeyboardButton('🔙 برگشت', callback_data='back_to_gaming_entry')
  )
  return markup


def config_name_choice_markup(plan_key):
  markup = InlineKeyboardMarkup(row_width=2)
  markup.add(
      InlineKeyboardButton(
          '🎲 اسم پیشفرض',
          callback_data=f'cfg_default:{plan_key}',
      ),
      InlineKeyboardButton(
          '✏️ اسم دلخواه',
          callback_data=f'cfg_custom:{plan_key}',
      ),
  )
  markup.add(InlineKeyboardButton('🔙 برگشت', callback_data='amz_intro'))
  return markup


def confirm_purchase_markup(final_price):
  markup = InlineKeyboardMarkup(row_width=1)
  markup.add(
      InlineKeyboardButton(
          '🏷️ کد تخفیف دارم',
          callback_data='apply_discount',
      ),
      InlineKeyboardButton(
          f'💳 پرداخت {int(final_price):,} تومان',
          callback_data='pay_card',
      ),
      InlineKeyboardButton(
          '🔙 برگشت',
          callback_data='back_to_plans',
      ),
  )
  return markup


def card_payment_markup():
  markup = InlineKeyboardMarkup(row_width=2)
  markup.add(
      InlineKeyboardButton('📋 کپی شماره کارت', callback_data='copy_card'),
      InlineKeyboardButton('📋 کپی مبلغ', callback_data='copy_amount'),
  )
  markup.add(InlineKeyboardButton('📤 ارسال رسید', callback_data='send_receipt'))
  markup.add(
      InlineKeyboardButton('❌ انصراف', callback_data='cancel_order'),
      InlineKeyboardButton('🔙 برگشت', callback_data='back_to_confirm'),
  )
  return markup


def send_confirm_screen(chat_id, user_data, message_id=None, edit=False):
  draft = user_data.get('draft_order')
  if not draft or draft['plan_key'] not in PLANS:
    return
  plan = PLANS[draft['plan_key']]
  final_price = draft['final_price']
  cfg_display = (
      '🎲 رندوم'
      if draft.get('is_random')
      else draft.get('config_name', '🎲 رندوم')
  )
  discount_line = ''
  if draft.get('discount_code'):
    discount_line = f"\n🏷️ کد تخفیف اعمال شده: {draft['discount_code']}"

  text = (
      '🧾 تایید خرید\n'
      f"📦 حجم: {plan['gb']} گیگ\n"
      f"⏳ مدت اعتبار: {plan['days']} روز\n"
      f'🪪 نام کانفیگ: {cfg_display}{discount_line}\n'
      f'💰 مبلغ قابل پرداخت: {format_toman(final_price)}\n'
      f'⚠️ کسری موجودی: {format_toman(final_price)}\n'
      '👇 با «پرداخت» همین کسری را کارت به کارت کنید؛ بعد از تایید رسید، با یک'
      ' دکمه خریدتان تمام می‌شود.\n\n'
      '✅ با تایید، سرویس فوری ساخته و تحویل داده می‌شود.'
  )
  markup = confirm_purchase_markup(final_price)
  if edit and message_id:
    try:
      bot.edit_message_text(
          text, chat_id=chat_id, message_id=message_id, reply_markup=markup
      )
      return
    except Exception:
      pass
  bot.send_message(chat_id, text, reply_markup=markup)


def send_card_payment_screen(chat_id, user_data, message_id=None, edit=False):
  draft = user_data.get('draft_order')
  if not draft or draft['plan_key'] not in PLANS:
    return
  plan = PLANS[draft['plan_key']]
  final_price = draft['final_price']

  text = (
      '💳 پرداخت کارت به کارت\n\n'
      f"🛒 بابت: {plan['plan_title']}\n"
      f'💰 مبلغ: {format_toman(final_price)} ({format_rial(final_price)})\n'
      '💳 شماره کارت:\n'
      f'{CARD_NUMBER}\n'
      f'👤 به نام: {CARD_HOLDER}\n\n'
      '۱. شماره کارت و مبلغ را با دکمه‌های زیر کپی کنید.\n'
      '۲. دقیقاً همین مبلغ را واریز کنید.\n'
      '۳. دکمه‌ی ارسال رسید را بزنید و عکس رسید را بفرستید؛ بعد از تایید'
      ' مدیریت، از شما می‌پرسیم خرید نهایی شود و با یک دکمه سرویس‌تان تحویل'
      ' داده می‌شود.'
  )
  markup = card_payment_markup()
  if edit and message_id:
    try:
      bot.edit_message_text(
          text, chat_id=chat_id, message_id=message_id, reply_markup=markup
      )
      return
    except Exception:
      pass
  bot.send_message(chat_id, text, reply_markup=markup)


def render_my_services_text(user_data):
  services = user_data.get('services', [])
  if not services:
    return '📭 شما در حال حاضر هیچ سرویس فعالی ندارید.'

  now = datetime.now()
  lines = ['📦 سرویس‌های من:\n']
  for idx, srv in enumerate(services, start=1):
    try:
      exp_dt = datetime.fromisoformat(srv['expires_at'])
      rem_days = max(0, (exp_dt - now).days)
      status = '🟢 فعال' if now < exp_dt else '🔴 منقضی شده'
    except Exception:
      rem_days = srv.get('days', 30)
      status = '🟢 فعال'

    total_gb = float(srv.get('total_gb', 0))
    used_gb = float(srv.get('used_gb', 0))
    rem_gb = max(0.0, round(total_gb - used_gb, 2))

    lines.append(
        f"{idx}. {srv.get('plan_title', 'سرویس گیمینگ')} | {status}\n"
        f"   🪪 نام کانفیگ: {srv.get('config_name', '-')}\n"
        f'   📊 حجم مصرف‌شده: {used_gb} گیگ\n'
        f'   📦 حجم باقیمانده: {rem_gb} از {total_gb} گیگ\n'
        f'   ⏳ زمان باقیمانده: {rem_days} روز'
    )
  return '\n\n'.join(lines)


def send_admin_user_services(chat_id, data, target_uid, message_id=None, edit=False):
  target_u = ensure_user_schema(data, str(target_uid))
  services = target_u.get('services', [])
  now = datetime.now()

  if not services:
    text = f'📭 کاربر `{target_uid}` هیچ سرویس ثبت‌شده‌ای ندارد.'
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(
            '🔍 جستجوی کاربر دیگر', callback_data='adm_srv_search'
        )
    )
  else:
    lines = [f'🛠️ مدیریت سرویس‌های کاربر `{target_uid}`:\n']
    markup = InlineKeyboardMarkup(row_width=2)
    for idx, srv in enumerate(services, start=1):
      oid = srv.get('order_id', f'idx_{idx-1}')
      try:
        exp_dt = datetime.fromisoformat(srv['expires_at'])
        rem_days = max(0, (exp_dt - now).days)
        status = '🟢 فعال' if now < exp_dt else '🔴 منقضی'
      except Exception:
        rem_days = srv.get('days', 30)
        status = '🟢 فعال'

      total_gb = float(srv.get('total_gb', 0))
      used_gb = float(srv.get('used_gb', 0))
      rem_gb = max(0.0, round(total_gb - used_gb, 2))

      lines.append(
          f"{idx}) {srv.get('plan_title', 'سرویس')} | {status}\n"
          f"   🆔 کد: `{oid}` | 🪪 نام: `{srv.get('config_name', '-')}`\n"
          f'   📊 مصرف‌شده: {used_gb} گیگ | 📦 باقیمانده: {rem_gb}/{total_gb} گیگ | ⏳ {rem_days} روز'
      )
      markup.add(
          InlineKeyboardButton(
              f'📊 آپدیت مصرف #{idx}',
              callback_data=f'adm_set_used:{target_uid}:{oid}',
          ),
          InlineKeyboardButton(
              f'➕ افزایش حجم #{idx}',
              callback_data=f'adm_add_gb:{target_uid}:{oid}',
          ),
      )
      markup.add(
          InlineKeyboardButton(
              f'⏳ تمدید روز #{idx}',
              callback_data=f'adm_ext_days:{target_uid}:{oid}',
          ),
          InlineKeyboardButton(
              f'🗑️ حذف #{idx}',
              callback_data=f'adm_del_srv:{target_uid}:{oid}',
          ),
      )
    markup.add(
        InlineKeyboardButton(
            '🔄 بروزرسانی لیست', callback_data=f'adm_refresh_srv:{target_uid}'
        ),
        InlineKeyboardButton(
            '🔍 کاربر دیگر', callback_data='adm_srv_search'
        ),
    )
    text = '\n\n'.join(lines)

  if edit and message_id:
    try:
      bot.edit_message_text(
          text,
          chat_id=chat_id,
          message_id=message_id,
          parse_mode='Markdown',
          reply_markup=markup,
      )
      return
    except Exception:
      pass
  bot.send_message(chat_id, text, parse_mode='Markdown', reply_markup=markup)


@bot.message_handler(commands=['start'])
def start(message):
  user_id = str(message.from_user.id)
  numeric_user_id = message.from_user.id

  args = message.text.split()
  data = load_data()
  is_new = user_id not in data
  u = ensure_user_schema(data, user_id)

  if is_new and len(args) > 1:
    inviter_id = args[1]
    if inviter_id != user_id and inviter_id in data:
      inviter_u = ensure_user_schema(data, inviter_id)
      inviter_u['invites'] += 1
      current_invites_inviter = inviter_u['invites']
      try:
        bot.send_message(
            inviter_id,
            f'🎉 یک نفر با لینک دعوت شما وارد ربات شد!\n\n👥 تعداد کل دعوت‌های'
            f' شما: {current_invites_inviter} نفر',
        )
      except Exception:
        pass

  u['state'] = None
  u['waiting_for_code'] = False
  save_data(data)

  if not check_membership(numeric_user_id):
    bot.send_message(
        message.chat.id,
        '⚠️ برای استفاده از ربات، ابتدا باید در کانال‌های ما عضو شوید!\n\nپس از'
        ' عضویت در تمام کانال‌ها، روی دکمه‌ی «بررسی عضویت» بزنید:',
        reply_markup=not_joined_markup(),
    )
    return

  bot.send_message(
      message.chat.id,
      'سلام! منوی ربات بروز شد:',
      reply_markup=main_menu(numeric_user_id),
  )


@bot.callback_query_handler(func=lambda call: call.data == 'check_join')
def callback_check_join(call):
  user_id = call.from_user.id
  if check_membership(user_id):
    bot.answer_callback_query(
        call.id, '✅ تایید شد! حالا می‌‌تونید از ربات استفاده کنید.'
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


@bot.callback_query_handler(
    func=lambda call: call.data.startswith((
        'amz_',
        'select_plan:',
        'cfg_',
        'apply_discount',
        'pay_card',
        'copy_',
        'send_receipt',
        'cancel_order',
        'back_to_',
        'my_services',
        'admin_approve:',
        'admin_reject:',
        'adm_set_used:',
        'adm_add_gb:',
        'adm_ext_days:',
        'adm_del_srv:',
        'adm_refresh_srv:',
        'adm_srv_search',
    ))
)
def handle_gaming_callbacks(call):
  numeric_user_id = call.from_user.id
  user_id = str(numeric_user_id)
  chat_id = call.message.chat.id
  msg_id = call.message.message_id

  if not check_membership(numeric_user_id):
    bot.answer_callback_query(
        call.id, '⚠️ ابتدا در کانال‌ها عضو شوید.', show_alert=True
    )
    return

  data = load_data()
  u = ensure_user_schema(data, user_id)
  cb = call.data

  # مدیریت سرویس‌های کاربران توسط ادمین
  if cb.startswith((
      'adm_set_used:',
      'adm_add_gb:',
      'adm_ext_days:',
      'adm_del_srv:',
      'adm_refresh_srv:',
      'adm_srv_search',
  )):
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return

    if cb == 'adm_srv_search':
      u['state'] = 'admin_waiting_lookup_uid'
      save_data(data)
      bot.answer_callback_query(call.id)
      bot.send_message(
          chat_id,
          '🔍 شناسه عددی (User ID) کاربر مورد نظر را ارسال کنید:',
      )
      return

    if cb.startswith('adm_refresh_srv:'):
      target_uid = cb.split(':', 1)[1]
      bot.answer_callback_query(call.id, '🔄 بروزرسانی شد.')
      send_admin_user_services(
          chat_id, data, target_uid, message_id=msg_id, edit=True
      )
      return

    if cb.startswith('adm_set_used:'):
      _, target_uid, oid = cb.split(':', 2)
      admin_pending_usage[str(ADMIN_ID)] = {
          'target_user_id': target_uid,
          'order_id': oid,
      }
      bot.answer_callback_query(call.id)
      bot.send_message(
          chat_id,
          f'📊 مقدار حجم مصرف‌شده جدید (به گیگابایت، مثلاً `2.5`) را برای سرویس'
          f' `{oid}` کاربر `{target_uid}` وارد کنید:',
          parse_mode='Markdown',
      )
      return

    if cb.startswith('adm_add_gb:'):
      _, target_uid, oid = cb.split(':', 2)
      admin_pending_modify[str(ADMIN_ID)] = {
          'target_user_id': target_uid,
          'order_id': oid,
          'action': 'add_gb',
      }
      bot.answer_callback_query(call.id)
      bot.send_message(
          chat_id,
          f'➕ چه مقدار حجم (به گیگابایت، مثلاً `5` یا `2.5`) به سرویس `{oid}`'
          f' کاربر `{target_uid}` اضافه شود؟',
          parse_mode='Markdown',
      )
      return

    if cb.startswith('adm_ext_days:'):
      _, target_uid, oid = cb.split(':', 2)
      admin_pending_modify[str(ADMIN_ID)] = {
          'target_user_id': target_uid,
          'order_id': oid,
          'action': 'extend_days',
      }
      bot.answer_callback_query(call.id)
      bot.send_message(
          chat_id,
          f'⏳ چند روز اعتبار به سرویس `{oid}` کاربر `{target_uid}` اضافه شود'
          ' (مثلاً `30`)؟',
          parse_mode='Markdown',
      )
      return

    if cb.startswith('adm_del_srv:'):
      _, target_uid, oid = cb.split(':', 2)
      target_u = ensure_user_schema(data, target_uid)
      before_len = len(target_u.get('services', []))
      target_u['services'] = [
          s for s in target_u.get('services', []) if s.get('order_id') != oid
      ]
      save_data(data)
      if len(target_u['services']) < before_len:
        bot.answer_callback_query(call.id, '🗑️ سرویس حذف شد.')
      else:
        bot.answer_callback_query(
            call.id, '⚠️ سرویس یافت نشد.', show_alert=True
        )
      send_admin_user_services(
          chat_id, data, target_uid, message_id=msg_id, edit=True
      )
      return

  # تایید یا رد رسید توسط ادمین
  if cb.startswith('admin_approve:') or cb.startswith('admin_reject:'):
    if numeric_user_id != ADMIN_ID:
      bot.answer_callback_query(call.id, '❌ دسترسی ندارید.', show_alert=True)
      return

    action, target_uid, order_id = cb.split(':', 2)
    target_u = ensure_user_schema(data, target_uid)
    draft = target_u.get('draft_order')

    if action == 'admin_approve':
      admin_pending_delivery[str(ADMIN_ID)] = {
          'target_user_id': target_uid,
          'order_id': order_id,
          'draft': draft,
      }
      save_data(data)
      bot.answer_callback_query(call.id, '✅ رسید تایید شد!')
      try:
        bot.edit_message_reply_markup(
            chat_id=chat_id, message_id=msg_id, reply_markup=None
        )
      except Exception:
        pass
      bot.send_message(
          chat_id,
          f'✅ رسید کاربر `{target_uid}` (سفارش `{order_id}`) تایید شد.\n'
          '📎 اکنون فایل کانفیگ آمنزیا گیمینگ (یا پیام کانفیگ) را ارسال کنید تا'
          ' مستقیم برای کاربر فرستاده شود:',
      )
      bot.send_message(
          int(target_uid),
          '✅ رسید پرداخت شما تایید شد! در حال آماده‌سازی و ارسال فایل کانفیگ'
          ' شما هستیم...',
      )
    else:
      target_u['state'] = None
      target_u['draft_order'] = None
      save_data(data)
      bot.answer_callback_query(call.id, '❌ رسید رد شد.')
      try:
        bot.edit_message_reply_markup(
            chat_id=chat_id, message_id=msg_id, reply_markup=None
        )
      except Exception:
        pass
      bot.send_message(
          int(target_uid),
          '❌ رسید ارسالی شما توسط مدیریت تایید نشد. در صورت نیاز مجدداً از'
          ' بخش خرید سرویس گیمینگ اقدام کنید.',
      )
    return

  if cb == 'amz_intro':
    u['state'] = None
    save_data(data)
    text = (
        'آمنزیا وایرگارد | amneziawg 🆕 \n'
        'نرم افزار amneziawg\n\n'
        'جدیدترین پروتکل گیمینگ دنیا برای اولین بار \n'
        'کاهش پینگ و جیتر, آنتی پکت لاست اختصاصی \n'
        'مولتی لوکیشن گیمینگ ترکیه 🇹🇷 آلمان 🇩🇪 '
    )
    bot.answer_callback_query(call.id)
    try:
      bot.edit_message_text(
          text,
          chat_id=chat_id,
          message_id=msg_id,
          reply_markup=amnezia_plans_markup(),
      )
    except Exception:
      bot.send_message(chat_id, text, reply_markup=amnezia_plans_markup())
    return

  if cb == 'back_to_gaming_entry':
    u['state'] = None
    save_data(data)
    text = (
        'آمنزیا وایرگارد | amneziawg  \n'
        '⬅جدیدترین پروتکل گیمینگ , غول گیمینگ جدید\n'
        'پایداری 100 درصد , کاهش پینگ و پکت لاست\n'
        'سبک ترین پروتکل , ریجستر خدااا , فول هدشات'
    )
    bot.answer_callback_query(call.id)
    try:
      bot.edit_message_text(
          text,
          chat_id=chat_id,
          message_id=msg_id,
          reply_markup=gaming_service_entry_markup(),
      )
    except Exception:
      bot.send_message(
          chat_id, text, reply_markup=gaming_service_entry_markup()
      )
    return

  if cb == 'back_to_plans':
    u['state'] = None
    save_data(data)
    text = (
        'آمنزیا وایرگارد | amneziawg 🆕 \n'
        'نرم افزار amneziawg\n\n'
        'جدیدترین پروتکل گیمینگ دنیا برای اولین بار \n'
        'کاهش پینگ و جیتر, آنتی پکت لاست اختصاصی \n'
        'مولتی لوکیشن گیمینگ ترکیه 🇹🇷 آلمان 🇩🇪 '
    )
    bot.answer_callback_query(call.id)
    try:
      bot.edit_message_text(
          text,
          chat_id=chat_id,
          message_id=msg_id,
          reply_markup=amnezia_plans_markup(),
      )
    except Exception:
      bot.send_message(chat_id, text, reply_markup=amnezia_plans_markup())
    return

  if cb == 'my_services':
    bot.answer_callback_query(call.id)
    bot.send_message(chat_id, render_my_services_text(u))
    return

  if cb.startswith('select_plan:'):
    plan_key = cb.split(':', 1)[1]
    if plan_key not in PLANS:
      bot.answer_callback_query(call.id, 'پلن نامعتبر است.', show_alert=True)
      return
    plan = PLANS[plan_key]
    u['draft_order'] = {
        'plan_key': plan_key,
        'config_name': generate_random_config_name(),
        'is_random': True,
        'discount_code': None,
        'final_price': plan['price'],
    }
    u['state'] = None
    save_data(data)

    text = (
        'نام کانفیگ\n'
        f"🎁 پلن: {plan['plan_title']}\n"
        f"📦 حجم: {plan['gb']} گیگ\n"
        f"⏳ مدت اعتبار: {plan['days']} روز\n"
        f"💰 مبلغ قابل پرداخت: {format_toman(plan['price'])}\n\n"
        'می‌توانید نام کانفیگ را خودتان مشخص کنید یا اجازه بدهید ربات نام'
        ' رندوم بسازد.'
    )
    bot.answer_callback_query(call.id)
    try:
      bot.edit_message_text(
          text,
          chat_id=chat_id,
          message_id=msg_id,
          reply_markup=config_name_choice_markup(plan_key),
      )
    except Exception:
      bot.send_message(
          chat_id, text, reply_markup=config_name_choice_markup(plan_key)
      )
    return

  if cb.startswith('cfg_default:'):
    plan_key = cb.split(':', 1)[1]
    if plan_key not in PLANS:
      bot.answer_callback_query(call.id, 'پلن نامعتبر است.', show_alert=True)
      return
    plan = PLANS[plan_key]
    u['draft_order'] = {
        'plan_key': plan_key,
        'config_name': generate_random_config_name(),
        'is_random': True,
        'discount_code': None,
        'final_price': plan['price'],
    }
    u['state'] = None
    save_data(data)
    bot.answer_callback_query(call.id, '🎲 نام پیش‌فرض انتخاب شد.')
    send_confirm_screen(chat_id, u, message_id=msg_id, edit=True)
    return

  if cb.startswith('cfg_custom:'):
    plan_key = cb.split(':', 1)[1]
    if plan_key not in PLANS:
      bot.answer_callback_query(call.id, 'پلن نامعتبر است.', show_alert=True)
      return
    plan = PLANS[plan_key]
    u['draft_order'] = {
        'plan_key': plan_key,
        'config_name': None,
        'is_random': False,
        'discount_code': None,
        'final_price': plan['price'],
    }
    u['state'] = 'waiting_custom_name'
    save_data(data)
    bot.answer_callback_query(call.id)
    bot.send_message(
        chat_id,
        '✏️ لطفاً نام دلخواه خود را برای کانفیگ (بدون فاصله یا کاراکتر خاص،'
        ' مثلاً `mani_cod`) ارسال کنید:',
    )
    return

  if cb == 'apply_discount':
    if not u.get('draft_order'):
      bot.answer_callback_query(
          call.id, 'ابتدا یک پلن انتخاب کنید.', show_alert=True
      )
      return
    u['state'] = 'waiting_discount'
    save_data(data)
    bot.answer_callback_query(call.id)
    bot.send_message(chat_id, '🏷️ لطفاً کد تخفیف خود را وارد کنید:')
    return

  if cb == 'pay_card':
    if not u.get('draft_order'):
      bot.answer_callback_query(
          call.id, 'ابتدا یک پلن انتخاب کنید.', show_alert=True
      )
      return
    u['state'] = None
    save_data(data)
    bot.answer_callback_query(call.id)
    send_card_payment_screen(chat_id, u, message_id=msg_id, edit=True)
    return

  if cb == 'copy_card':
    bot.answer_callback_query(
        call.id, f'شماره کارت: {CARD_NUMBER}', show_alert=True
    )
    bot.send_message(chat_id, f'`{CARD_NUMBER}`', parse_mode='Markdown')
    return

  if cb == 'copy_amount':
    draft = u.get('draft_order')
    amount = draft['final_price'] if draft else 0
    bot.answer_callback_query(
        call.id, f'مبلغ: {int(amount):,} تومان', show_alert=True
    )
    bot.send_message(chat_id, f'`{int(amount)}`', parse_mode='Markdown')
    return

  if cb == 'send_receipt':
    if not u.get('draft_order'):
      bot.answer_callback_query(
          call.id, 'سفارش فعالی یافت نشد.', show_alert=True
      )
      return
    u['state'] = 'waiting_receipt'
    save_data(data)
    bot.answer_callback_query(call.id)
    bot.send_message(
        chat_id,
        '📸 لطفاً عکس رسید کارت‌به‌کارت را همین‌جا ارسال کنید تا توسط مدیریت'
        ' بررسی شود:',
    )
    return

  if cb == 'back_to_confirm':
    if not u.get('draft_order'):
      bot.answer_callback_query(call.id)
      return
    u['state'] = None
    save_data(data)
    bot.answer_callback_query(call.id)
    send_confirm_screen(chat_id, u, message_id=msg_id, edit=True)
    return

  if cb == 'cancel_order':
    u['state'] = None
    u['draft_order'] = None
    save_data(data)
    bot.answer_callback_query(call.id, '❌ سفارش لغو شد.')

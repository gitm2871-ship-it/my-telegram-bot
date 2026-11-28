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
# ساختار: {str(admin_id): {"target_user_id": "...", "order_id": "..."}}
admin_pending_delivery = {}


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
  u.setdefault('state', None)  # waiting_custom_name | waiting_discount | waiting_receipt
  u.setdefault('draft_order', None)  # {"plan_key": ..., "config_name": ..., "discount_code": ..., "final_price": ...}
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
    markup.add(KeyboardButton('📊 اطلاعات و آمار ربات (ادمین)'))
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
  markup.add(InlineKeyboardButton('🔙 برگشت', callback_data='back_to_gaming_entry'))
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
      '🎲 رندوم' if draft.get('is_random') else draft.get('config_name', '🎲 رندوم')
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
      '👇 با «پرداخت» همین کسری را کارت به کارت کنید؛ بعد از تایید رسید، با یک دکمه خریدتان تمام می‌شود.\n\n'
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
      '۳. دکمه‌ی ارسال رسید را بزنید و عکس رسید را بفرستید؛ بعد از تایید مدیریت، از شما می‌پرسیم خرید نهایی شود و با یک دکمه سرویس‌تان تحویل داده می‌شود.'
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

    total_gb = srv.get('total_gb', 0)
    used_gb = srv.get('used_gb', 0)
    rem_gb = max(0.0, round(total_gb - used_gb, 2))

    lines.append(
        f"{idx}. {srv.get('plan_title', 'سرویس گیمینگ')} | {status}\n"
        f"   🪪 نام کانفیگ: {srv.get('config_name', '-')}\n"
        f'   📦 حجم باقیمانده: {rem_gb} از {total_gb} گیگ\n'
        f'   ⏳ زمان باقیمانده: {rem_days} روز'
    )
  return '\n\n'.join(lines)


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
    func=lambda call: call.data.startswith(('amz_', 'select_plan:', 'cfg_', 'apply_discount', 'pay_card', 'copy_', 'send_receipt', 'cancel_order', 'back_to_', 'my_services', 'admin_approve:', 'admin_reject:'))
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
        bot.edit_message_reply_markup(chat_id=chat_id, message_id=msg_id, reply_markup=None)
      except Exception:
        pass
      bot.send_message(
          chat_id,
          f'✅ رسید کاربر `{target_uid}` (سفارش `{order_id}`) تایید شد.\n'
          '📎 اکنون فایل کانفیگ آمنزیا گیمینگ (یا پیام کانفیگ) را ارسال کنید تا مستقیم برای کاربر فرستاده شود:',
      )
      bot.send_message(
          int(target_uid),
          '✅ رسید پرداخت شما تایید شد! در حال آماده‌سازی و ارسال فایل کانفیگ شما هستیم...',
      )
    else:
      target_u['state'] = None
      target_u['draft_order'] = None
      save_data(data)
      bot.answer_callback_query(call.id, '❌ رسید رد شد.')
      try:
        bot.edit_message_reply_markup(chat_id=chat_id, message_id=msg_id, reply_markup=None)
      except Exception:
        pass
      bot.send_message(
          int(target_uid),
          '❌ رسید ارسالی شما توسط مدیریت تایید نشد. در صورت نیاز مجدداً از بخش خرید سرویس گیمینگ اقدام کنید.',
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
          text, chat_id=chat_id, message_id=msg_id, reply_markup=amnezia_plans_markup()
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
          text, chat_id=chat_id, message_id=msg_id, reply_markup=amnezia_plans_markup()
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
        'می‌توانید نام کانفیگ را خودتان مشخص کنید یا اجازه بدهید ربات نام رندوم بسازد.'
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
        '✏️ لطفاً نام دلخواه خود را برای کانفیگ (بدون فاصله یا کاراکتر خاص، مثلاً `mani_cod`) ارسال کنید:',
    )
    return

  if cb == 'apply_discount':
    if not u.get('draft_order'):
      bot.answer_callback_query(call.id, 'ابتدا یک پلن انتخاب کنید.', show_alert=True)
      return
    u['state'] = 'waiting_discount'
    save_data(data)
    bot.answer_callback_query(call.id)
    bot.send_message(chat_id, '🏷️ لطفاً کد تخفیف خود را وارد کنید:')
    return

  if cb == 'pay_card':
    if not u.get('draft_order'):
      bot.answer_callback_query(call.id, 'ابتدا یک پلن انتخاب کنید.', show_alert=True)
      return
    u['state'] = None
    save_data(data)
    bot.answer_callback_query(call.id)
    send_card_payment_screen(chat_id, u, message_id=msg_id, edit=True)
    return

  if cb == 'copy_card':
    bot.answer_callback_query(call.id, f'شماره کارت: {CARD_NUMBER}', show_alert=True)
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
      bot.answer_callback_query(call.id, 'سفارش فعالی یافت نشد.', show_alert=True)
      return
    u['state'] = 'waiting_receipt'
    save_data(data)
    bot.answer_callback_query(call.id)
    bot.send_message(
        chat_id,
        '📸 لطفاً عکس رسید کارت‌به‌کارت را همین‌جا ارسال کنید تا توسط مدیریت بررسی شود:',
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
    try:
      bot.edit_message_text(
          '❌ خرید سرویس لغو شد. در صورت نیاز دوباره از منو اقدام کنید.',
          chat_id=chat_id,
          message_id=msg_id,
      )
    except Exception:
      bot.send_message(chat_id, '❌ خرید سرویس لغو شد.')
    return


# دریافت رسید (عکس یا سند) زمانی که کاربر در وضعیت waiting_receipt است
@bot.message_handler(
    content_types=['photo', 'document'],
    func=lambda m: True,
)
def handle_receipt_media(message):
  numeric_user_id = message.from_user.id
  user_id = str(numeric_user_id)
  data = load_data()
  u = ensure_user_schema(data, user_id)

  if u.get('state') != 'waiting_receipt' or not u.get('draft_order'):
    return

  draft = u['draft_order']
  plan = PLANS.get(draft['plan_key'])
  if not plan:
    return

  order_id = f'ORD{int(datetime.now().timestamp())}{random.randint(10, 99)}'
  u['state'] = None
  save_data(data)

  bot.send_message(
      message.chat.id,
      '⏳ رسید شما ثبت شد و در حال بررسی توسط مدیریت است. لطفاً منتظر تایید بمانید.',
      reply_markup=main_menu(numeric_user_id),
  )

  username_str = (
      f'@{message.from_user.username}'
      if message.from_user.username
      else 'ندارد'
  )
  caption = (
      '🧾 رسید جدید خرید سرویس گیمینگ\n'
      f'🆔 کد سفارش: `{order_id}`\n'
      f'👤 کاربر: `{user_id}` ({username_str})\n'
      f"📦 پلن: {plan['plan_title']}\n"
      f"🪪 نام کانفیگ: {draft.get('config_name', '🎲 رندوم')}\n"
      f"💰 مبلغ: {format_toman(draft.get('final_price', plan['price']))}"
  )

  admin_markup = InlineKeyboardMarkup(row_width=2)
  admin_markup.add(
      InlineKeyboardButton(
          '✅ تایید و ارسال فایل',
          callback_data=f'admin_approve:{user_id}:{order_id}',
      ),
      InlineKeyboardButton(
          '❌ رد رسید',
          callback_data=f'admin_reject:{user_id}:{order_id}',
      ),
  )

  try:
    if message.content_type == 'photo':
      file_id = message.photo[-1].file_id
      bot.send_photo(
          ADMIN_ID,
          file_id,
          caption=caption,
          parse_mode='Markdown',
          reply_markup=admin_markup,
      )
    elif message.content_type == 'document':
      file_id = message.document.file_id
      bot.send_document(
          ADMIN_ID,
          file_id,
          caption=caption,
          parse_mode='Markdown',
          reply_markup=admin_markup,
      )
  except Exception:
    pass


# دریافت فایل یا متن کانفیگ از ادمین پس از تایید رسید
@bot.message_handler(
    content_types=['document', 'photo', 'text'],
    func=lambda m: str(m.from_user.id) == str(ADMIN_ID)
    and str(m.from_user.id) in admin_pending_delivery,
)
def handle_admin_deliver_config(message):
  admin_key = str(ADMIN_ID)
  pending = admin_pending_delivery.pop(admin_key, None)
  if not pending:
    return

  target_uid = pending['target_user_id']
  order_id = pending['order_id']
  draft = pending.get('draft') or {}
  plan = PLANS.get(draft.get('plan_key', '5g'), PLANS['5g'])

  data = load_data()
  target_u = ensure_user_schema(data, target_uid)

  now = datetime.now()
  expires_at = (now + timedelta(days=plan['days'])).isoformat()
  cfg_name = draft.get('config_name') or generate_random_config_name()

  target_u['services'].append({
      'order_id': order_id,
      'plan_key': draft.get('plan_key', '5g'),
      'plan_title': plan['plan_title'],
      'config_name': cfg_name,
      'total_gb': plan['gb'],
      'used_gb': 0.0,
      'days': plan['days'],
      'created_at': now.isoformat(),
      'expires_at': expires_at,
  })
  target_u['draft_order'] = None
  save_data(data)

  try:
    bot.send_message(
        int(target_uid),
        '✅ خرید شما تایید شد! سرویس آمنزیا وایرگارد شما فعال گردید و فایل کانفیگ در ادامه ارسال می‌شود:\n'
        f'🪪 نام کانفیگ: `{cfg_name}`\n'
        f"📦 حجم: {plan['gb']} گیگ\n"
        f"⏳ مدت اعتبار: {plan['days']} روز",
        parse_mode='Markdown',
    )
    if message.content_type == 'document':
      bot.send_document(
          int(target_uid),
          message.document.file_id,
          caption=f'🎁 فایل کانفیگ AmneziaWG ({cfg_name})',
      )
    elif message.content_type == 'photo':
      bot.send_photo(
          int(target_uid),
          message.photo[-1].file_id,
          caption=f'🎁 کانفیگ AmneziaWG ({cfg_name})',
      )
    else:
      bot.send_message(
          int(target_uid),
          f'🎁 کانفیگ AmneziaWG ({cfg_name}):\n\n`{message.text}`',
          parse_mode='Markdown',
      )
    bot.send_message(
        ADMIN_ID,
        f'✅ فایل/کانفیگ با موفقیت برای کاربر `{target_uid}` ارسال و سرویس در «سرویس‌های من» ثبت شد.',
        parse_mode='Markdown',
    )
  except Exception as e:
    bot.send_message(ADMIN_ID, f'⚠️ خطا در ارسال فایل به کاربر: {e}')


@bot.message_handler(func=lambda message: True)
def handle(message):
  user_id = str(message.from_user.id)
  numeric_user_id = message.from_user.id
  text = message.text or ''

  data = load_data()
  u = ensure_user_schema(data, user_id)
  save_data(data)

  if not check_membership(numeric_user_id):
    bot.send_message(
        message.chat.id,
        '⚠️ برای استفاده از ربات، ابتدا باید در کانال‌های ما عضو شوید!',
        reply_markup=not_joined_markup(),
    )
    return

  current_invites = u.get('invites', 0)

  menu_buttons = [
      '🔄 بروزرسانی منو',
      '🔸️خرید اکانت شخصی🔸️',
      '🔥کد اکانت رایگان🔥',
      '🎮 خرید سرویس گیمینگ',
      '🎁 اکانت ۸ فول رایگان🎁',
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
      '📊 لینک دعوت (رفرال)',
      '🌐 DNS اختصاصی رایگان',
      '📢 کانال تلگرام',
      '📸 پیج اینستاگرام',
      '📊 اطلاعات و آمار ربات (ادمین)',
  ]

  # اگر کاربر در حال وارد کردن نام دلخواه کانفیگ است
  if u.get('state') == 'waiting_custom_name' and text not in menu_buttons:
    clean_name = text.strip()
    if len(clean_name) < 2 or len(clean_name) > 32:
      bot.send_message(
          message.chat.id,
          '⚠️ نام کانفیگ باید بین ۲ تا ۳۲ کاراکتر باشد. لطفاً دوباره ارسال کنید:',
      )
      return
    if u.get('draft_order'):
      u['draft_order']['config_name'] = clean_name
      u['draft_order']['is_random'] = False
    u['state'] = None
    save_data(data)
    send_confirm_screen(message.chat.id, u)
    return

  # اگر کاربر در حال وارد کردن کد تخفیف است
  if u.get('state') == 'waiting_discount' and text not in menu_buttons:
    code = text.strip().upper()
    draft = u.get('draft_order')
    if draft and draft['plan_key'] in PLANS:
      base_price = PLANS[draft['plan_key']]['price']
      if code in DISCOUNT_CODES:
        disc = DISCOUNT_CODES[code]
        if disc['type'] == 'percent':
          final_price = max(
              0, int(base_price * (100 - disc['value']) / 100)
          )
        else:
          final_price = max(0, int(base_price - disc['value']))
        draft['discount_code'] = code
        draft['final_price'] = final_price
        u['state'] = None
        save_data(data)
        bot.send_message(
            message.chat.id,
            f'✅ کد تخفیف `{code}` اعمال شد!',
            parse_mode='Markdown',
        )
        send_confirm_screen(message.chat.id, u)
      else:
        bot.send_message(
            message.chat.id,
            '❌ کد تخفیف وارد شده معتبر نیست. یک کد صحیح بفرستید یا از دکمه‌های زیر استفاده کنید:',
            reply_markup=confirm_purchase_markup(draft['final_price']),
        )
    return

  # اگر کاربر منتظر ارسال عکس رسید است ولی متن فرستاده
  if u.get('state') == 'waiting_receipt' and text not in menu_buttons:
    bot.send_message(
        message.chat.id,
        '⚠️ لطفاً عکس رسید پرداخت را ارسال کنید (نه متن).',
    )
    return

  if u.get('waiting_for_code', False):
    if text not in menu_buttons:
      u['waiting_for_code'] = False
      save_data(data)

      if text.strip() == 'manifree46':
        bot.send_message(
            message.chat.id,
            '🎁 اطلاعات اکانت رایگان شما:\n\nnaruto-@gmail.com\ntauro2130',
            reply_markup=main_menu(numeric_user_id),
        )
      else:
        bot.send_message(
            message.chat.id,
            '❌ کد وارد شده نامعتبر یا اشتباه است!',
            reply_markup=main_menu(numeric_user_id),
        )
      return

  if text == '🎮 خرید سرویس گیمینگ':
    u['state'] = None
    save_data(data)
    bot.send_message(
        message.chat.id,
        'آمنزیا وایرگارد | amneziawg  \n'
        '⬅جدیدترین پروتکل گیمینگ , غول گیمینگ جدید\n'
        'پایداری 100 درصد , کاهش پینگ و پکت لاست\n'
        'سبک ترین پروتکل , ریجستر خدااا , فول هدشات',
        reply_markup=gaming_service_entry_markup(),
    )

  elif text == '🔄 بروزرسانی منو':
    u['waiting_for_code'] = False
    u['state'] = None
    save_data(data)
    bot.send_message(
        message.chat.id,
        '✅ منوی شما با موفقیت بروزرسانی شد و آخرین تغییرات اعمال گردید:',
        reply_markup=main_menu(numeric_user_id),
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

  elif text == '🔸️خرید اکانت شخصی🔸️':
    bot.send_message(
        message.chat.id,
        'اگر اکانت شخصی میخوایید فقط خودتون روش پلی بدین با هزینه مناسب فقط'
        ' کافیه تو پی وی بگین تو چه رنج قیمتی اکانت میخوایید.\n@Ssmmssllpp\n\nلطفا'
        ' قبل هرچیزی قوانین قبل خرید رو با حوصله چک مرور چک کنین📛👇\n'
        'https://t.me/TRUST1_MANI/31',
    )

  elif text == '🎁 اکانت ۸ فول رایگان🎁':
    if current_invites >= 10:
      bot.send_message(
          message.chat.id, 'این اکانت قبل شما به برنده اش تعلق گرفته❌️'
      )
    else:
      remaining = 10 - current_invites
      ref_link = f'https://t.me/{(bot.get_me()).username}?start={user_id}'
      bot.send_message(
          message.chat.id,
          'عشقا این اکانت فقط به یک نفر تعلق میگیره و میتونین با رفرال‌گیری'
          ' برنده بشین.\n\n⚠️ برای دریافت اکانت ۸ فول رایگان باید ۱۰ نفر را دعوت'
          f' کنید!\n\n👥 تعداد دعوت‌های فعلی شما: {current_invites}'
          f' نفر\n❌ تعداد باقی‌مانده: {remaining} نفر\n\n🔗 برای دریافت اکانت،'
          f' لینک زیر را برای دوستان خود بفرستید:\n{ref_link}',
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
        ' برنده بعدی تو باشی بزن رو گزینه 🎁 اکانت ۸ فول رایگان🎁',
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

  elif text == '📊 اطلاعات و آمار ربات (ادمین)':
    if numeric_user_id == ADMIN_ID:
      total_users = len(data)
      bot.send_message(
          message.chat.id,
          f'📊 آمار ربات:\n\n👥 کل کاربرانی که ربات را استارت کرده‌اند:'
          f' {total_users} نفر',
      )
    else:
      bot.send_message(message.chat.id, '❌ شما به این بخش دسترسی ندارید.')


print('Bot is running perfectly...')
bot.remove_webhook()
bot.infinity_polling()

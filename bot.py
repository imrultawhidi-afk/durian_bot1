import asyncio
import json
import os
import re
import aiohttp
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, BufferedInputFile

# ==================================================
# CONFIG - EDIT ONLY THIS PART
# ==================================================

BOT_TOKEN = "8719193694:AAGHW0oSctUpmk2nILHMAqzfuXjfigpeaeY"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_SAVE_FILE = os.path.join(BASE_DIR, "user_data.json")
COUNTRIES_SAVE_FILE = os.path.join(BASE_DIR, "countries.json")
ADMIN_USER_ID = 7258756383

BASE_URL = "https://api.durianrcs.com/out/ext_api"
GET_USER_INFO_URL = f"{BASE_URL}/getUserInfo"
GET_NUMBER_URL = f"{BASE_URL}/getMobile"
STATUS_URL = f"{BASE_URL}/getStatus"
GET_MSG_URL = f"{BASE_URL}/getMsg"
RELEASE_URL = f"{BASE_URL}/passMobile"
BLACKLIST_URL = f"{BASE_URL}/addBlack"

# Checker API
# Same format as checker_api_sample.py
CHECKER_API_URL = "http://ag-checker-api.site:8080/check/"

# Add unlimited users here.
# Telegram user ID must be integer, not string.
#
# You only need to edit:
# - Telegram user ID
# - username
# - api_key
# - telegram_pid
# - whatsapp_pid
# - checker_enabled
# - checker_auth
# - checker_api_key
# - checker_credit
# - checker_valid_until
# - powered_by if needed

USER_CONFIGS = {
    7258756383: {
        "welcome_name": "Durian",
        "powered_by": "IshaN",
        "username": "ishan994",
        "api_key": "WHZnMW0vc25rWnMwaS9LRVNiTSs3UT09",
        "telegram_pid": "0257",
        "whatsapp_pid": "0528",
        "checker_enabled": True,
        "checker_auth": "user6452",
        "checker_api_key": "Bjy2jHKJcl4rAoy0",
        "checker_credit": 10000,
        "checker_valid_until": "2026-06-14",
    },
    1738710854: {
        "welcome_name": "Durian",
        "powered_by": "IshaN",
        "username": "minhaj465",
        "api_key": "UGNJWTYxWEhaWk96c1FvK1hYMW1ydz09",
        "telegram_pid": "0257",
        "whatsapp_pid": "0528",
        "checker_enabled": True,
        "checker_auth": "user6452",
        "checker_api_key": "Bjy2jHKJcl4rAoy0",
        "checker_credit": 9800,
        "checker_valid_until": "2026-06-16",
    },
    7757409692: {
        "welcome_name": "Durian",
        "powered_by": "IshaN",
        "username": "ishan99",
        "api_key": "Y25iaXpURHBRUjgxYnZwREowcG0vZz09",
        "telegram_pid": "0257",
        "whatsapp_pid": "0528",
        "checker_enabled": True,
        "checker_auth": "user6452",
        "checker_api_key": "Bjy2jHKJcl4rAoy0",
        "checker_credit": 10000,
        "checker_valid_until": "2026-06-16",
    },
    6356373600: {
        "welcome_name": "Durian",
        "powered_by": "IshaN",
        "username": "mehedi07",
        "api_key": "Wjh4UnRORlp6RjRrQkl5UklaRVE5UT09",
        "telegram_pid": "0257",
        "whatsapp_pid": "0528",
        "checker_enabled": True,
        "checker_auth": "user6452",
        "checker_api_key": "Bjy2jHKJcl4rAoy0",
        "checker_credit": 10000,
        "checker_valid_until": "2026-06-18",
    },
}


# ==================================================
# PERSISTENT USER DATA SAVE / LOAD
# ==================================================

def load_saved_user_data():
    """
    Loads checker_credit, checker_valid_until and checker_enabled from user_data.json.
    This prevents credit reset after CMD/PC restart.
    """
    global USER_CONFIGS

    if not os.path.exists(CONFIG_SAVE_FILE):
        print("USER DATA FILE NOT FOUND, USING DEFAULT CONFIG")
        return

    try:
        with open(CONFIG_SAVE_FILE, "r", encoding="utf-8") as f:
            saved_data = json.load(f)

        for user_id, saved_config in saved_data.items():
            user_id_int = int(user_id)

            if user_id_int in USER_CONFIGS:
                USER_CONFIGS[user_id_int].update(saved_config)

        print("USER DATA LOADED FROM", CONFIG_SAVE_FILE)

    except Exception as e:
        print("LOAD USER DATA ERROR:", repr(e))


def save_user_data():
    """
    Saves checker_credit, checker_valid_until and checker_enabled to user_data.json.
    """
    try:
        data = {}

        for user_id, config in USER_CONFIGS.items():
            data[str(user_id)] = {
                "checker_enabled": config.get("checker_enabled", True),
                "checker_credit": config.get("checker_credit", 0),
                "checker_valid_until": config.get("checker_valid_until", ""),
            }

        with open(CONFIG_SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        print("USER DATA SAVED TO", CONFIG_SAVE_FILE)

    except Exception as e:
        print("SAVE USER DATA ERROR:", repr(e))


# Create user_data.json immediately if it does not exist yet.
# This also proves the save system is working after bot starts.
def ensure_user_data_file():
    if not os.path.exists(CONFIG_SAVE_FILE):
        save_user_data()


# ==================================================
# PERSISTENT COUNTRIES SAVE / LOAD
# ==================================================

def load_saved_countries():
    """
    Load admin-added countries from countries.json.
    Does not delete default countries from code.
    """
    global COUNTRIES

    if not os.path.exists(COUNTRIES_SAVE_FILE):
        print("COUNTRIES FILE NOT FOUND, USING DEFAULT COUNTRIES")
        return

    try:
        with open(COUNTRIES_SAVE_FILE, "r", encoding="utf-8") as f:
            saved_countries = json.load(f)

        if isinstance(saved_countries, dict) and saved_countries:
            for code, name in saved_countries.items():
                COUNTRIES[str(code)] = str(name)

        print("COUNTRIES LOADED FROM", COUNTRIES_SAVE_FILE)

    except Exception as e:
        print("LOAD COUNTRIES ERROR:", repr(e))


def save_countries():
    """
    Save current countries to countries.json.
    """
    try:
        with open(COUNTRIES_SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(COUNTRIES, f, indent=4, ensure_ascii=False)

        print("COUNTRIES SAVED TO", COUNTRIES_SAVE_FILE)

    except Exception as e:
        print("SAVE COUNTRIES ERROR:", repr(e))


def ensure_countries_file():
    """
    Create countries.json only if missing.
    Never overwrite existing countries.json on bot start.
    """
    if not os.path.exists(COUNTRIES_SAVE_FILE):
        save_countries()


def is_admin(user_id):
    return int(user_id) == int(ADMIN_USER_ID)


COUNTRIES = {
    "hn": "🇭🇳 Honduras",
    "ec": "🇪🇨 Ecuador",
    "tn": "🇹🇳 Tunisia",
    "bz": "🇧🇿 Belize",
    "de": "🇩🇪 Germany",
}

WORKERS = 20
VALIDITY_SECONDS = 300
REQUEST_DELAY_SECONDS = 5
STATUS_CHECK_SECONDS = 10
SERIAL = 2

# ==================================================
# DO NOT EDIT BELOW UNLESS NEEDED
# ==================================================

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

USER_STATES = {}


# ==================================================
# USER HELPERS
# ==================================================

def is_approved_user(user_id):
    return user_id in USER_CONFIGS


def get_config(user_id):
    return USER_CONFIGS.get(user_id)


def get_state(user_id):
    if user_id not in USER_STATES:
        USER_STATES[user_id] = {
            "getting_numbers": False,
            "selected_project": None,
            "selected_country": None,
            "worker_tasks": [],
            "monitor_tasks": [],
            "checking_tasks": [],
            "active_numbers": {},
            "checking_messages": {},
            "target_chat_id": None,
            "run_id": 0,
            "manual_check_mode": False,
            "admin_action": None,
        }
    return USER_STATES[user_id]


def get_project_name(project_code):
    if project_code == "telegram":
        return "💬 Telegram"
    if project_code == "whatsapp":
        return "🟢 WhatsApp"
    return project_code.title()


def get_pid(config, project_code):
    if project_code == "telegram":
        return config["telegram_pid"]
    if project_code == "whatsapp":
        return config["whatsapp_pid"]
    return None


def has_checker_credentials(config):
    return bool(config.get("checker_auth")) and bool(config.get("checker_api_key"))


def is_checker_valid(config):
    try:
        valid_until = config.get("checker_valid_until", "")
        expiry_date = datetime.strptime(valid_until, "%Y-%m-%d").date()
        return datetime.now().date() <= expiry_date
    except Exception:
        return False


def has_checker_credit(config):
    try:
        return int(config.get("checker_credit", 0)) > 0
    except Exception:
        return False


def get_checker_status(config):
    if not has_checker_credentials(config):
        return "Not Configured"
    if not is_checker_valid(config):
        return "Expired"
    if not has_checker_credit(config):
        return "No Credit"
    return "Active"


def use_one_checker_credit(user_id):
    config = get_config(user_id)

    try:
        current_credit = int(config.get("checker_credit", 0))
    except Exception:
        current_credit = 0

    if current_credit <= 0:
        config["checker_credit"] = 0
        save_user_data()
        return False

    config["checker_credit"] = current_credit - 1
    save_user_data()
    return True


def is_checker_enabled(config):
    return bool(config.get("checker_enabled", True))


def normalize_phone_number(number):
    number = str(number).strip()
    if number.startswith("+"):
        return number
    return f"+{number}"

# ==================================================
# KEYBOARDS
# ==================================================

def dashboard_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💬 Telegram", callback_data="project:telegram"),
                InlineKeyboardButton(text="🟢 WhatsApp", callback_data="project:whatsapp"),
            ]
        ]
    )


def country_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=name, callback_data=f"country:{code}")]
            for code, name in COUNTRIES.items()
        ]
    )


def number_action_keyboard(number):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Release", callback_data=f"release:{number}"),
                InlineKeyboardButton(text="🚫 Blacklist", callback_data=f"blacklist:{number}"),
            ]
        ]
    )


def checker_control_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ ON", callback_data="checker_toggle:on"),
                InlineKeyboardButton(text="❌ OFF", callback_data="checker_toggle:off"),
            ]
        ]
    )


def admin_panel_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌍 Add Country", callback_data="admin:add_country")],
            [InlineKeyboardButton(text="📋 Country List", callback_data="admin:country_list")],
            [InlineKeyboardButton(text="❌ Remove Country", callback_data="admin:remove_country")],
        ]
    )


def admin_back_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Back to Admin Panel", callback_data="admin:back")]
        ]
    )


# ==================================================
# TELEGRAM SAFE FUNCTIONS
# ==================================================

async def safe_send(user_id, text, reply_markup=None, parse_mode=None):
    try:
        state = get_state(user_id)
        chat_id = state.get("target_chat_id")
        if chat_id is None:
            print(f"USER {user_id}: TARGET_CHAT_ID IS NONE")
            return None
        return await bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception as e:
        print(f"USER {user_id}: TELEGRAM SEND ERROR:", repr(e))
        return None


async def safe_edit(user_id, message_id, text, reply_markup=None):
    try:
        state = get_state(user_id)
        chat_id = state.get("target_chat_id")
        if chat_id is None:
            print(f"USER {user_id}: TARGET_CHAT_ID IS NONE")
            return
        await bot.edit_message_text(chat_id=chat_id, message_id=message_id, text=text, reply_markup=reply_markup)
    except Exception as e:
        print(f"USER {user_id}: TELEGRAM EDIT ERROR:", repr(e))


async def safe_delete(user_id, message_id):
    try:
        state = get_state(user_id)
        chat_id = state.get("target_chat_id")
        if chat_id is None:
            print(f"USER {user_id}: TARGET_CHAT_ID IS NONE")
            return
        await bot.delete_message(chat_id=chat_id, message_id=message_id)
    except Exception as e:
        print(f"USER {user_id}: TELEGRAM DELETE ERROR:", repr(e))


# ==================================================
# API FUNCTIONS
# ==================================================

async def api_get_json(session, url, params):
    try:
        async with session.get(url, params=params, timeout=20) as r:
            try:
                return await r.json()
            except Exception:
                return {"code": 0, "msg": await r.text(), "data": ""}
    except Exception as e:
        print("API ERROR:", repr(e))
        return None


async def show_live_checking(user_id, number):
    """
    Show number in bot while Checker API is processing.
    Example:
    🔎 +593960460782    Checking...
    """
    state = get_state(user_id)

    msg = await safe_send(
        user_id,
        f"🔎 {number}    Checking..."
    )

    if msg:
        state["checking_messages"][number] = msg.message_id

    return msg


async def remove_live_checking(user_id, number):
    """
    Remove checking message after checker result.
    """
    state = get_state(user_id)
    message_id = state["checking_messages"].get(number)

    if message_id:
        await safe_delete(user_id, message_id)

    state["checking_messages"].pop(number, None)


async def checker_api_validate(user_id, session, number):
    """
    Send number to Checker API.

    Correct logic:
    - PHONE_NUMBER_UNOCCUPIED = fresh/new -> send to bot
    - PHONE_NUMBER_OCCUPIED = old/registered -> release
    - PHONE_NUMBER_BANNED = invalid/banned -> release

    Also:
    - live checking message is always removed
    - checker_credit decreases 1 per check
    - expired/no credit users cannot check
    """
    config = get_config(user_id)
    number = normalize_phone_number(number)

    if not has_checker_credentials(config):
        await safe_send(user_id, "❌ Checker API credentials missing.")
        return False

    if not is_checker_valid(config):
        await safe_send(user_id, "⛔ Checker validity expired. Please renew checker validity.")
        return False

    if not has_checker_credit(config):
        await safe_send(user_id, "⛔ Checker credit finished. Please add checker credit.")
        return False

    # Decrease 1 credit for every checker API attempt
    use_one_checker_credit(user_id)

    payload = {
        "auth": config["checker_auth"],
        "api_key": config["checker_api_key"],
        "phone_numbers": [number],
    }

    try:
        await show_live_checking(user_id, number)

        async with session.get(
            CHECKER_API_URL,
            json=payload,
            ssl=False,
            timeout=20
        ) as response:
            try:
                data = await response.json()
            except Exception:
                data = {"raw": await response.text()}

            print(f"USER {user_id} CHECKER RESPONSE:", data)

            response_text = str(data).upper()
            number_without_plus = number.replace("+", "")

            # Always remove checking display after checker response
            await remove_live_checking(user_id, number)

            if number not in response_text and number_without_plus not in response_text:
                print(f"USER {user_id}: {number} CHECKER UNKNOWN NUMBER RESPONSE, RELEASE")
                return False

            # IMPORTANT: check UNOCCUPIED before OCCUPIED
            fresh_keywords = [
                "PHONE_NUMBER_UNOCCUPIED",
                "UNOCCUPIED",
                "PHONE_NUMBER_FRESH",
                "FRESH",
                "NEW",
                "AVAILABLE",
                "NOT_REGISTERED",
                "NOT REGISTERED",
                "UNREGISTERED",
                "CLEAN",
            ]

            for word in fresh_keywords:
                if word in response_text:
                    print(f"USER {user_id}: {number} FRESH ({word}), SEND TO BOT")
                    return True

            bad_keywords = [
                "PHONE_NUMBER_OCCUPIED",
                "PHONE_NUMBER_BANNED",
                "BANNED",
                "REGISTERED",
                "OLD",
                "USED",
                "INVALID",
                "BAD",
                "NOT_FRESH",
                "NOT FRESH",
                "NOTNEW",
                "NOT_NEW",
                "TAGGED",
                "TAG NUMBER",
            ]

            for word in bad_keywords:
                if word in response_text:
                    print(f"USER {user_id}: {number} NOT FRESH ({word}), RELEASE")
                    return False

            print(f"USER {user_id}: {number} NO FRESH STATUS FOUND, RELEASE")
            return False

    except Exception as e:
        print(f"USER {user_id} CHECKER API ERROR:", repr(e))
        await remove_live_checking(user_id, number)
        return False


async def get_user_info(user_id):
    config = get_config(user_id)
    async with aiohttp.ClientSession() as session:
        params = {"name": config["username"], "ApiKey": config["api_key"]}
        data = await api_get_json(session, GET_USER_INFO_URL, params)
        print(f"USER {user_id} USER INFO RESPONSE:", data)
        if data and data.get("code") == 200 and isinstance(data.get("data"), dict):
            return data["data"]
        return {}


async def get_number(user_id, session, project_code, country_code):
    config = get_config(user_id)
    state = get_state(user_id)
    pid = get_pid(config, project_code)

    params = {
        "name": config["username"],
        "ApiKey": config["api_key"],
        "cuy": country_code,
        "pid": pid,
        "num": 1,
        "noblack": 0,
        "serial": SERIAL,
    }

    data = await api_get_json(session, GET_NUMBER_URL, params)
    print(f"USER {user_id} GET NUMBER RESPONSE:", data)

    if not state["getting_numbers"] or not data:
        return None

    if data.get("code") == 200 and data.get("data"):
        number = data.get("data")
        if isinstance(number, list):
            if not number:
                return None
            number = number[0]

        return {
            "number": str(number).strip(),
            "pid": pid,
            "project_code": project_code,
            "country_code": country_code,
        }

    return None


async def get_sms_code(user_id, session, number, pid):
    """
    Get real OTP code from Durian getMsg API.
    """
    config = get_config(user_id)

    params = {
        "name": config["username"],
        "ApiKey": config["api_key"],
        "pn": number,
        "pid": pid,
        "serial": SERIAL,
    }

    data = await api_get_json(session, GET_MSG_URL, params)
    print(f"USER {user_id} GET SMS RESPONSE:", data)

    if not data:
        return None

    if data.get("code") == 200:
        otp = str(data.get("data", "")).strip()
        if otp:
            return otp

    # Some projects return all SMS with code 407
    if data.get("code") == 407:
        otp = str(data.get("data", "")).strip()
        if otp:
            return otp

    return None


async def check_status(user_id, session, number, pid):
    config = get_config(user_id)
    params = {"name": config["username"], "ApiKey": config["api_key"], "pn": number, "pid": pid}

    data = await api_get_json(session, STATUS_URL, params)
    print(f"USER {user_id} STATUS RESPONSE:", data)

    if not data:
        return "unknown"

    code = data.get("code")
    if code == 201:
        return "received"
    if code == 202:
        return "waiting"
    if code == 203:
        return "not_occupied"

    return "unknown"


async def release_number_api(user_id, session, number, pid):
    config = get_config(user_id)
    params = {
        "name": config["username"],
        "ApiKey": config["api_key"],
        "pn": number,
        "pid": pid,
        "serial": SERIAL,
    }
    data = await api_get_json(session, RELEASE_URL, params)
    print(f"USER {user_id} RELEASE RESPONSE:", data)
    return data


async def blacklist_number_api(user_id, session, number, pid):
    config = get_config(user_id)
    params = {"name": config["username"], "ApiKey": config["api_key"], "pn": number, "pid": pid}
    data = await api_get_json(session, BLACKLIST_URL, params)
    print(f"USER {user_id} BLACKLIST RESPONSE:", data)
    return data




# ==================================================
# MANUAL CHECKER FUNCTIONS
# ==================================================

def extract_phone_numbers(text):
    """
    Extract phone numbers from pasted text or txt file.
    Safe parser:
    - accepts +593993174952
    - accepts numbers separated by spaces, commas, semicolons, new lines
    - removes spaces, dashes, brackets
    """
    if not text:
        return []

    text = text.replace(",", "\n").replace(";", "\n")
    raw_items = text.split()
    numbers = []

    for item in raw_items:
        clean = item.strip()
        clean = clean.replace(" ", "")
        clean = clean.replace("-", "")
        clean = clean.replace("(", "")
        clean = clean.replace(")", "")

        if not clean:
            continue

        if clean.startswith("+"):
            digits = "+" + "".join(ch for ch in clean[1:] if ch.isdigit())
        else:
            digits_only = "".join(ch for ch in clean if ch.isdigit())
            if not digits_only:
                continue
            digits = "+" + digits_only

        if len(digits) >= 8 and digits not in numbers:
            numbers.append(digits)

    return numbers


def classify_checker_response_for_number(data, number):
    """
    Returns: fresh / registered / banned / unknown
    """
    response_text = str(data).upper()

    fresh_keywords = [
        "PHONE_NUMBER_UNOCCUPIED",
        "UNOCCUPIED",
        "PHONE_NUMBER_FRESH",
        "FRESH",
        "NEW",
        "AVAILABLE",
        "NOT_REGISTERED",
        "NOT REGISTERED",
        "UNREGISTERED",
        "CLEAN",
    ]

    banned_keywords = [
        "PHONE_NUMBER_BANNED",
        "BANNED",
        "BAN",
        "INVALID",
        "BAD",
        "TAGGED",
        "TAG NUMBER",
    ]

    registered_keywords = [
        "PHONE_NUMBER_OCCUPIED",
        "OCCUPIED",
        "REGISTERED",
        "OLD",
        "USED",
        "NOT_FRESH",
        "NOT FRESH",
        "NOTNEW",
        "NOT_NEW",
    ]

    # IMPORTANT: UNOCCUPIED contains OCCUPIED text, so check fresh first.
    for word in fresh_keywords:
        if word in response_text:
            return "fresh"

    for word in banned_keywords:
        if word in response_text:
            return "banned"

    for word in registered_keywords:
        if word in response_text:
            return "registered"

    return "unknown"


def build_manual_result_text(result, max_numbers_per_section=80):
    fresh = result["fresh"]
    registered = result["registered"]
    banned = result["banned"]
    unknown = result["unknown"]

    lines = []
    lines.append("📊 Checker Result")
    lines.append("")
    lines.append(f"Total: {result['total']}")
    lines.append(f"✅ Fresh: {len(fresh)}")
    lines.append(f"❌ Registered/Occupied: {len(registered)}")
    lines.append(f"🚫 Banned/Invalid: {len(banned)}")
    lines.append(f"❔ Unknown: {len(unknown)}")
    lines.append("")

    def add_section(title, nums):
        lines.append(title)
        if not nums:
            lines.append("None")
        else:
            for n in nums[:max_numbers_per_section]:
                lines.append(f"`{n}`")
            if len(nums) > max_numbers_per_section:
                lines.append(f"...and {len(nums) - max_numbers_per_section} more")
        lines.append("")

    add_section("✅ FRESH:", fresh)
    add_section("❌ REGISTERED / OCCUPIED:", registered)
    add_section("🚫 BANNED / INVALID:", banned)
    add_section("❔ UNKNOWN:", unknown)

    return "\n".join(lines)


def build_manual_result_file(result):
    lines = []
    lines.append("CHECKER RESULT REPORT")
    lines.append("")
    lines.append(f"TOTAL: {result['total']}")
    lines.append(f"FRESH: {len(result['fresh'])}")
    lines.append(f"REGISTERED / OCCUPIED: {len(result['registered'])}")
    lines.append(f"BANNED / INVALID: {len(result['banned'])}")
    lines.append(f"UNKNOWN: {len(result['unknown'])}")
    lines.append("")

    def section(title, nums):
        lines.append("=" * 40)
        lines.append(title)
        lines.append("=" * 40)
        if nums:
            lines.extend(nums)
        else:
            lines.append("None")
        lines.append("")

    section("FRESH NUMBERS", result["fresh"])
    section("REGISTERED / OCCUPIED NUMBERS", result["registered"])
    section("BANNED / INVALID NUMBERS", result["banned"])
    section("UNKNOWN NUMBERS", result["unknown"])

    return "\n".join(lines)


async def checker_api_check_single_manual(user_id, session, number):
    config = get_config(user_id)
    number = normalize_phone_number(number)

    if not has_checker_credentials(config):
        return "unknown"

    if not is_checker_valid(config):
        return "unknown"

    if not has_checker_credit(config):
        return "unknown"

    use_one_checker_credit(user_id)

    payload = {
        "auth": config["checker_auth"],
        "api_key": config["checker_api_key"],
        "phone_numbers": [number],
    }

    try:
        async with session.get(
            CHECKER_API_URL,
            json=payload,
            ssl=False,
            timeout=25
        ) as response:
            try:
                data = await response.json()
            except Exception:
                data = {"raw": await response.text()}

            print(f"USER {user_id} MANUAL CHECK RESPONSE {number}:", data)
            return classify_checker_response_for_number(data, number)

    except Exception as e:
        print(f"USER {user_id} MANUAL CHECK ERROR {number}:", repr(e))
        return "unknown"


async def run_manual_checker(user_id, numbers, progress_message=None):
    result = {
        "total": len(numbers),
        "fresh": [],
        "registered": [],
        "banned": [],
        "unknown": [],
    }

    config = get_config(user_id)

    if not has_checker_credentials(config):
        return result, "❌ Checker API credentials missing."

    if not is_checker_valid(config):
        return result, "⛔ Checker validity expired."

    if not has_checker_credit(config):
        return result, "⛔ Checker credit finished."

    async with aiohttp.ClientSession() as session:
        for index, number in enumerate(numbers, start=1):
            if not has_checker_credit(config):
                break

            status = await checker_api_check_single_manual(user_id, session, number)

            if status == "fresh":
                result["fresh"].append(number)
            elif status == "registered":
                result["registered"].append(number)
            elif status == "banned":
                result["banned"].append(number)
            else:
                result["unknown"].append(number)

            if progress_message and (index == 1 or index % 25 == 0 or index == len(numbers)):
                try:
                    await progress_message.edit_text(
                        f"⏳ Checking numbers...\n\nDone: {index}/{len(numbers)}\nRemaining Credit: {config.get('checker_credit', 0)}"
                    )
                except Exception as e:
                    print(f"USER {user_id}: MANUAL PROGRESS EDIT ERROR:", repr(e))

            await asyncio.sleep(0.25)

    return result, None


async def send_manual_check_result(user_id, message, numbers, output_as_file=False):
    if not numbers:
        await message.answer("❌ No valid phone number found.\n\nExample:\n+593993174952")
        return

    progress = await message.answer(
        f"⏳ Checking numbers...\n\nTotal: {len(numbers)}"
    )

    result, error = await run_manual_checker(user_id, numbers, progress)

    if error:
        await progress.edit_text(error)
        return

    summary = (
        "✅ Checking Finished\n\n"
        f"Total: {result['total']}\n"
        f"✅ Fresh: {len(result['fresh'])}\n"
        f"❌ Registered/Occupied: {len(result['registered'])}\n"
        f"🚫 Banned/Invalid: {len(result['banned'])}\n"
        f"❔ Unknown: {len(result['unknown'])}\n"
        f"💰 Remaining Credit: {get_config(user_id).get('checker_credit', 0)}"
    )

    if output_as_file or len(numbers) > 80:
        report_text = build_manual_result_file(result)
        file_obj = BufferedInputFile(
            report_text.encode("utf-8"),
            filename="checker_result_report.txt"
        )
        await progress.edit_text(summary + "\n\n📄 Result file attached below.")
        await message.answer_document(file_obj)
    else:
        text = build_manual_result_text(result)
        if len(text) > 3900:
            report_text = build_manual_result_file(result)
            file_obj = BufferedInputFile(
                report_text.encode("utf-8"),
                filename="checker_result_report.txt"
            )
            await progress.edit_text(summary + "\n\n📄 Result file attached below.")
            await message.answer_document(file_obj)
        else:
            await progress.edit_text(text, parse_mode="Markdown")


# ==================================================
# DASHBOARD
# ==================================================

async def send_access_denied(message):
    await message.answer(
        f"""
⛔ Access Required

Your Telegram ID:
🆔 {message.from_user.id}

Please contact admin for access.
"""
    )


async def send_dashboard(message_or_callback_message, user_id):
    config = get_config(user_id)
    user_info = await get_user_info(user_id)

    api_user = user_info.get("username", config["username"])
    credit = user_info.get("score", "Unknown")
    checker_enabled_text = "ON" if is_checker_enabled(config) else "OFF"
    checker_enabled_text = "ON" if is_checker_enabled(config) else "OFF"
    checker_credit = config.get("checker_credit", 0)
    checker_valid_until = config.get("checker_valid_until", "Expired")
    checker_status = get_checker_status(config) if is_checker_enabled(config) else "Disabled" if is_checker_enabled(config) else "Disabled"

    if hasattr(message_or_callback_message, "from_user") and message_or_callback_message.from_user:
        tg_user = message_or_callback_message.from_user
        tg_name = tg_user.full_name or tg_user.first_name or "Unknown"
        tg_id = tg_user.id
    else:
        chat = message_or_callback_message.chat
        tg_name = getattr(chat, "full_name", None) or getattr(chat, "first_name", None) or "Unknown"
        tg_id = chat.id

    text = f"""
🚀 Welcome to {config["welcome_name"]}

🪪 User Info:
├ 👤 Name: {tg_name}
└ 🆔 Telegram ID: {tg_id}

🔗 Durian API Info:
├ 🏷 User: {api_user}
└ ⚡ Credit: {credit}

🔎 Checker Info:
├ 🔘 Checker: {checker_enabled_text}
├ 💰 Remaining: {checker_credit}
├ ⏳ Validity: {checker_valid_until}
└ 📌 Status: {checker_status}

━━━━━━━━━━━━━━
🎯 Powered by {config["powered_by"]}
"""
    await message_or_callback_message.answer(text, reply_markup=dashboard_keyboard())


# ==================================================
# NUMBER MONITOR
# ==================================================

async def monitor_number(user_id, order):
    async with aiohttp.ClientSession() as session:
        try:
            state = get_state(user_id)

            number = order["number"]
            pid = order["pid"]
            project_code = order["project_code"]
            country_code = order["country_code"]

            project_name = get_project_name(project_code)
            country_name = COUNTRIES[country_code]

            state["active_numbers"][number] = {
                "number": number,
                "pid": pid,
                "project_code": project_code,
                "country_code": country_code,
                "released": False,
                "blacklisted": False,
                "message_id": None,
            }

            msg = await safe_send(
                user_id,
                f"""
✅ NUMBER FOUND

📱 {number}
📦 {project_name}
🌍 {country_name}

📩 OTP Status: Waiting...
⏳ Validity: 05:00
""",
                reply_markup=number_action_keyboard(number),
            )

            if msg is None:
                return

            state["active_numbers"][number]["message_id"] = msg.message_id
            start = asyncio.get_event_loop().time()

            while True:
                info = state["active_numbers"].get(number)
                if not info:
                    return

                if info.get("released") or info.get("blacklisted"):
                    return

                elapsed = asyncio.get_event_loop().time() - start
                remaining = max(0, int(VALIDITY_SECONDS - elapsed))

                if remaining <= 0:
                    await release_number_api(user_id, session, number, pid)
                    if number in state["active_numbers"]:
                        state["active_numbers"][number]["released"] = True
                    await safe_delete(user_id, msg.message_id)
                    state["active_numbers"].pop(number, None)
                    return

                status = await check_status(user_id, session, number, pid)

                if status == "received":
                    otp_code = await get_sms_code(user_id, session, number, pid)

                    if not otp_code:
                        otp_code = "Unknown"

                    await safe_edit(
                        user_id,
                        msg.message_id,
                        f"""
✅ OTP RECEIVED

📱 {number}
📦 {project_name}
🌍 {country_name}

📩 OTP Status: ✅ Received
🔐 OTP: {otp_code}

🏁 Result: Success
""",
                        reply_markup=None,
                    )

                    await safe_send(
                        user_id,
                        f"🔔 OTP Received for {number}:\n{otp_code}",
                        reply_markup=None
                    )
                    return

                mins = remaining // 60
                secs = remaining % 60

                await safe_edit(
                    user_id,
                    msg.message_id,
                    f"""
✅ NUMBER FOUND

📱 {number}
📦 {project_name}
🌍 {country_name}

📩 OTP Status: Waiting...
⏳ Validity: {mins:02}:{secs:02}
""",
                    reply_markup=number_action_keyboard(number),
                )

                await asyncio.sleep(STATUS_CHECK_SECONDS)

        except asyncio.CancelledError:
            return
        except Exception as e:
            print(f"USER {user_id} MONITOR ERROR:", repr(e))


# ==================================================
# WORKER
# ==================================================

async def worker(user_id, worker_id, project_code, country_code, run_id):
    async with aiohttp.ClientSession() as session:
        while True:
            state = get_state(user_id)

            # Stop immediately before fetching any new number.
            if not state["getting_numbers"] or state.get("run_id") != run_id:
                break

            try:
                order = await get_number(user_id, session, project_code, country_code)

                # If /stop was pressed while get_number was running,
                # do not fetch/check any new number after this point.
                if not get_state(user_id)["getting_numbers"] or get_state(user_id).get("run_id") != run_id:
                    break

                if order:
                    number = normalize_phone_number(order["number"])
                    order["number"] = number
                    config = get_config(user_id)

                    if is_checker_enabled(config):
                        # Show in bot while checking, then validate through Checker API.
                        is_valid = await checker_api_validate(user_id, session, number)

                        # If /stop was pressed while checker was running:
                        # finish checker result, but do not continue this worker loop.
                        if not get_state(user_id)["getting_numbers"] or get_state(user_id).get("run_id") != run_id:
                            if not is_valid:
                                await release_number_api(user_id, session, number, order["pid"])
                                print(f"USER {user_id}: {number} INVALID AFTER STOP, RELEASED")
                            else:
                                task = asyncio.create_task(monitor_number(user_id, order))
                                get_state(user_id)["monitor_tasks"].append(task)
                            break

                        if not is_valid:
                            # Invalid/not fresh -> do not send to bot.
                            # Release the number from Durian panel.
                            await release_number_api(user_id, session, number, order["pid"])
                            print(f"USER {user_id}: {number} INVALID, RELEASED")
                            await asyncio.sleep(1)
                            continue

                    else:
                        print(f"USER {user_id}: CHECKER OFF, SEND DIRECTLY TO BOT: {number}")

                    # Valid or checker disabled -> send number to bot and start OTP monitoring.
                    task = asyncio.create_task(monitor_number(user_id, order))
                    get_state(user_id)["monitor_tasks"].append(task)

                await asyncio.sleep(REQUEST_DELAY_SECONDS)

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"USER {user_id} WORKER {worker_id} ERROR:", repr(e))
                await asyncio.sleep(3)

# ==================================================
# CONTROL
# ==================================================

async def stop_getting_numbers_only(user_id):
    state = get_state(user_id)

    # /stop means: stop NEW number fetching only.
    # Do NOT cancel current checker/OTP monitoring tasks.
    # Already received numbers will finish checking/monitoring.
    state["getting_numbers"] = False

    # Change run_id so old workers exit after their current checker step.
    state["run_id"] = state.get("run_id", 0) + 1

    # Do not cancel worker_tasks here, because cancellation can leave
    # live Checking... messages stuck and can stop already-running checks.
    state["worker_tasks"] = []

async def start_workers(user_id, project_code, country_code):
    state = get_state(user_id)

    # Stop previous fetch loop marker before starting a new one.
    state["getting_numbers"] = False
    state["run_id"] = state.get("run_id", 0) + 1

    await asyncio.sleep(0.2)

    state["selected_project"] = project_code
    state["selected_country"] = country_code
    state["getting_numbers"] = True
    state["worker_tasks"] = []

    current_run_id = state["run_id"]

    for i in range(WORKERS):
        task = asyncio.create_task(worker(user_id, i + 1, project_code, country_code, current_run_id))
        state["worker_tasks"].append(task)

# ==================================================
# BOT COMMANDS
# ==================================================

@dp.message(Command("start"))
async def start(message: Message):
    user_id = message.from_user.id

    if not is_approved_user(user_id):
        await send_access_denied(message)
        return

    state = get_state(user_id)
    state["target_chat_id"] = message.chat.id

    await send_dashboard(message, user_id)


@dp.callback_query(lambda c: c.data.startswith("project:"))
async def project_selected(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not is_approved_user(user_id):
        await callback.answer("Access denied.", show_alert=True)
        return

    state = get_state(user_id)
    state["target_chat_id"] = callback.message.chat.id

    project_code = callback.data.split(":", 1)[1]
    state["selected_project"] = project_code

    await callback.message.answer(
        f"✅ Selected: {get_project_name(project_code)}\n\n🌍 Select country:",
        reply_markup=country_keyboard()
    )

    await callback.answer()


@dp.callback_query(lambda c: c.data.startswith("country:"))
async def country_selected(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not is_approved_user(user_id):
        await callback.answer("Access denied.", show_alert=True)
        return

    state = get_state(user_id)
    state["target_chat_id"] = callback.message.chat.id

    project_code = state.get("selected_project")
    if not project_code:
        await send_dashboard(callback.message, user_id)
        await callback.answer()
        return

    country_code = callback.data.split(":", 1)[1]

    # Remove country selection keyboard after user selects a country.
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception as e:
        print(f"USER {user_id}: COUNTRY KEYBOARD REMOVE ERROR:", repr(e))

    await start_workers(user_id, project_code, country_code)

    await callback.message.answer(
        f"""
🚀 Loop Started!

🎯 Service: {get_project_name(project_code)}
🌍 Country: {COUNTRIES[country_code]}

🔎 Searching...
/stop to stop.
"""
    )

    await callback.answer()


@dp.message(Command("stop"))
async def stop_command(message: Message):
    user_id = message.from_user.id

    if not is_approved_user(user_id):
        await send_access_denied(message)
        return

    state = get_state(user_id)
    state["target_chat_id"] = message.chat.id

    await stop_getting_numbers_only(user_id)
    await message.answer("🛑 Loop Stopped!")
    await send_dashboard(message, user_id)





@dp.message(Command("countryfile"))
async def country_file_command(message: Message):
    user_id = message.from_user.id

    if not is_admin(user_id):
        await message.answer(
            "⛔ You are not admin.\n"
            "You do not have access to this panel."
        )
        return

    await message.answer(
        f"📁 Countries file path:\n{COUNTRIES_SAVE_FILE}\n\n"
        f"🌍 Total countries loaded: {len(COUNTRIES)}"
    )


@dp.message(Command("admin"))
async def admin_command(message: Message):
    user_id = message.from_user.id

    if not is_admin(user_id):
        await message.answer(
            "⛔ You are not admin.\n"
            "You do not have access to this panel."
        )
        return

    state = get_state(user_id)
    state["target_chat_id"] = message.chat.id
    state["admin_action"] = None

    await message.answer(
        """
🛠 Admin Panel

Choose an option:
""",
        reply_markup=admin_panel_keyboard()
    )


@dp.callback_query(lambda c: c.data.startswith("admin:"))
async def admin_callback(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not is_admin(user_id):
        await callback.answer("You are not admin.", show_alert=True)
        return

    state = get_state(user_id)
    state["target_chat_id"] = callback.message.chat.id

    action = callback.data.split(":", 1)[1]

    if action == "back":
        state["admin_action"] = None
        await callback.message.edit_text(
            """
🛠 Admin Panel

Choose an option:
""",
            reply_markup=admin_panel_keyboard()
        )
        await callback.answer()
        return

    if action == "add_country":
        state["admin_action"] = "add_country"
        await callback.message.edit_text(
            """
🌍 Add Country

Send country data like this:

code|flag country name

Example:
cu|🇨🇺 Cuba
ro|🇷🇴 Romania
""",
            reply_markup=admin_back_keyboard()
        )
        await callback.answer()
        return

    if action == "remove_country":
        state["admin_action"] = "remove_country"
        await callback.message.edit_text(
            """
❌ Remove Country

Send country code to remove.

Example:
cu
ro
""",
            reply_markup=admin_back_keyboard()
        )
        await callback.answer()
        return

    if action == "country_list":
        lines = ["📋 Country List", ""]

        for code, name in COUNTRIES.items():
            lines.append(f"{code} = {name}")

        text = "\n".join(lines)

        if len(text) > 3900:
            file_obj = BufferedInputFile(
                text.encode("utf-8"),
                filename="countries_list.txt"
            )
            await callback.message.answer_document(file_obj)
            await callback.answer()
            return

        await callback.message.edit_text(
            text,
            reply_markup=admin_back_keyboard()
        )
        await callback.answer()
        return


@dp.message(lambda message: message.text is not None and not message.text.startswith("/"))
async def admin_text_handler(message: Message):
    user_id = message.from_user.id

    if not is_admin(user_id):
        return

    state = get_state(user_id)
    action = state.get("admin_action")

    if not action:
        return

    state["target_chat_id"] = message.chat.id
    text = message.text.strip()

    if action == "add_country":
        if "|" not in text:
            await message.answer(
                "❌ Wrong format.\n\nUse:\ncode|flag country name\n\nExample:\ncu|🇨🇺 Cuba"
            )
            return

        code_part, name_part = text.split("|", 1)
        country_code = code_part.strip().lower()
        country_name = name_part.strip()

        if not country_code or not country_name:
            await message.answer("❌ Country code or name missing.")
            return

        COUNTRIES[country_code] = country_name
        save_countries()
        state["admin_action"] = None

        await message.answer(
            f"✅ Country added successfully!\n\n{country_code} = {country_name}",
            reply_markup=admin_panel_keyboard()
        )
        return

    if action == "remove_country":
        country_code = text.strip().lower()

        if country_code not in COUNTRIES:
            await message.answer("❌ Country code not found.")
            return

        removed = COUNTRIES.pop(country_code)
        save_countries()
        state["admin_action"] = None

        await message.answer(
            f"✅ Country removed successfully!\n\n{country_code} = {removed}",
            reply_markup=admin_panel_keyboard()
        )
        return



@dp.message(Command("checker"))
async def checker_command(message: Message):
    user_id = message.from_user.id

    if not is_approved_user(user_id):
        await send_access_denied(message)
        return

    state = get_state(user_id)
    state["target_chat_id"] = message.chat.id

    config = get_config(user_id)
    current = "ON" if is_checker_enabled(config) else "OFF"

    await message.answer(
        f"""
🔎 Checker Control

Current Status: {current}

Do you want to turn checker ON or OFF?
""",
        reply_markup=checker_control_keyboard()
    )


@dp.callback_query(lambda c: c.data.startswith("checker_toggle:"))
async def checker_toggle_callback(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not is_approved_user(user_id):
        await callback.answer("Access denied.", show_alert=True)
        return

    value = callback.data.split(":", 1)[1]
    config = get_config(user_id)

    if value == "on":
        config["checker_enabled"] = True
        status_text = "ON"
    else:
        config["checker_enabled"] = False
        status_text = "OFF"

    save_user_data()

    await callback.message.edit_text(
        f"""
🔎 Checker Control

Checker is now: {status_text}
"""
    )

    await callback.answer(f"Checker {status_text}")


@dp.message(Command("check"))
async def manual_check_command(message: Message):
    user_id = message.from_user.id

    if not is_approved_user(user_id):
        await send_access_denied(message)
        return

    state = get_state(user_id)
    state["target_chat_id"] = message.chat.id
    state["manual_check_mode"] = True

    await message.answer(
        """
📥 Manual Checker Mode

Send phone numbers as message OR upload a .txt file.

Message mode:
- I will reply with result in Telegram message.

TXT file mode:
- I will check the file and send result as TXT file.

♾ No maximum limit.
"""
    )


@dp.message(lambda message: message.document is not None)
async def manual_check_document(message: Message):
    user_id = message.from_user.id

    if not is_approved_user(user_id):
        await send_access_denied(message)
        return

    state = get_state(user_id)

    if not state.get("manual_check_mode"):
        return

    state["target_chat_id"] = message.chat.id

    document = message.document
    filename = document.file_name or ""

    if not filename.lower().endswith(".txt"):
        await message.answer("❌ Please upload a .txt file only.")
        return

    try:
        file = await bot.get_file(document.file_id)
        file_bytes = await bot.download_file(file.file_path)
        content = file_bytes.read().decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"USER {user_id}: TXT READ ERROR:", repr(e))
        await message.answer("❌ Could not read txt file.")
        return

    numbers = extract_phone_numbers(content)

    await send_manual_check_result(
        user_id,
        message,
        numbers,
        output_as_file=True
    )


@dp.message(lambda message: message.text is not None and not message.text.startswith("/"))
async def manual_check_text(message: Message):
    user_id = message.from_user.id

    if not is_approved_user(user_id):
        return

    state = get_state(user_id)

    if state.get("admin_action"):
        return

    if not state.get("manual_check_mode"):
        return

    state["target_chat_id"] = message.chat.id

    try:
        numbers = extract_phone_numbers(message.text)

        if not numbers:
            await message.answer("❌ No valid phone number found. Please send numbers like:\n+593993174952")
            return

        await send_manual_check_result(
            user_id,
            message,
            numbers,
            output_as_file=False
        )

    except Exception as e:
        print(f"USER {user_id}: MANUAL TEXT CHECK ERROR:", repr(e))
        await message.answer(f"❌ Manual check error: {e}")



@dp.message(Command("status"))
async def status(message: Message):
    user_id = message.from_user.id

    if not is_approved_user(user_id):
        await send_access_denied(message)
        return

    state = get_state(user_id)

    if state["getting_numbers"] and state["selected_project"] and state["selected_country"]:
        await message.answer(
            f"""
✅ Running

🎯 Service: {get_project_name(state["selected_project"])}
🌍 Country: {COUNTRIES[state["selected_country"]]}
🔁 Workers: {WORKERS}
"""
        )
    else:
        active_count = len(state["active_numbers"])
        await message.answer(
            f"""
❌ New Number Search Stopped

📌 Active Numbers Monitoring: {active_count}
"""
        )


@dp.callback_query(lambda c: c.data.startswith("release:"))
async def release_button(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not is_approved_user(user_id):
        await callback.answer("Access denied.", show_alert=True)
        return

    state = get_state(user_id)
    number = callback.data.split(":", 1)[1]
    info = state["active_numbers"].get(number)

    if not info:
        await callback.answer("Number not found or already closed.", show_alert=True)
        return

    async with aiohttp.ClientSession() as session:
        await release_number_api(user_id, session, number, info["pid"])

    info["released"] = True

    message_id = info.get("message_id") or callback.message.message_id

    try:
        await safe_edit(
            user_id,
            message_id,
            f"✅ Released...\n\n📱 {number}",
            reply_markup=None
        )
        await asyncio.sleep(0.5)
    except Exception as e:
        print(f"USER {user_id}: RELEASE ANIMATION ERROR:", repr(e))

    await safe_delete(user_id, message_id)
    state["active_numbers"].pop(number, None)

    await callback.answer("Released")


@dp.callback_query(lambda c: c.data.startswith("blacklist:"))
async def blacklist_button(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not is_approved_user(user_id):
        await callback.answer("Access denied.", show_alert=True)
        return

    state = get_state(user_id)
    number = callback.data.split(":", 1)[1]
    info = state["active_numbers"].get(number)

    if not info:
        await callback.answer("Number not found or already closed.", show_alert=True)
        return

    async with aiohttp.ClientSession() as session:
        await blacklist_number_api(user_id, session, number, info["pid"])

    info["blacklisted"] = True

    message_id = info.get("message_id") or callback.message.message_id

    try:
        await safe_edit(
            user_id,
            message_id,
            f"🚫 Blacklisted...\n\n📱 {number}",
            reply_markup=None
        )
        await asyncio.sleep(0.5)
    except Exception as e:
        print(f"USER {user_id}: BLACKLIST ANIMATION ERROR:", repr(e))

    await safe_delete(user_id, message_id)
    state["active_numbers"].pop(number, None)

    await callback.answer("Blacklisted")


# ==================================================
# MAIN
# ==================================================

async def main():
    load_saved_user_data()
    ensure_user_data_file()
    load_saved_countries()
    ensure_countries_file()

    print("MULTI USER DURIAN BOT STARTED")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

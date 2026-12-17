import os
import telebot
from telebot import types
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
bot = telebot.TeleBot(os.getenv("BOT_TOKEN"))

# Для нативных опросов
poll_results = {}
poll_options = {}

# Для пошагового опроса подбора тура
tour_surveys = {}


# МЕНЮ
@bot.message_handler(commands=["menu"])
def cmd_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    btn1 = types.KeyboardButton("🌍 Подобрать тур")
    btn2 = types.KeyboardButton("✈️ Авиабилеты")
    btn3 = types.KeyboardButton("🏨 Отели")
    btn4 = types.KeyboardButton("🔥 Горящие туры")
    btn5 = types.KeyboardButton("👨‍💼 Менеджер")
    btn6 = types.KeyboardButton("ℹ️ О компании")

    markup.add(btn1, btn2)
    markup.add(btn3, btn4)
    markup.add(btn5, btn6)

    bot.send_message(
        message.chat.id,
        "✈️ Добро пожаловать в наше авиаагентство!\n\n"
        "Выберите интересующий вас раздел:",
        reply_markup=markup
    )

# ОБРАБОТКА КНОПОК МЕНЮ

@bot.message_handler(func=lambda m: m.text == "🌍 Подобрать тур")
def start_tour_survey(message):
    """Запускает пошаговый опрос для подбора тура"""
    user_id = message.from_user.id
    
    tour_surveys[user_id] = {
        "step": "budget",
        "answers": {}
    }
    
    bot.send_message(
        message.chat.id,
        "🌍 <b>Подбор тура</b>\n\n"
        "Давайте подберём идеальный тур для вас!\n"
        "Ответьте на несколько вопросов.\n\n"
        "💰 <b>Вопрос 1 из 7:</b>\n"
        "Какой у вас бюджет на поездку? (в рублях, число)\n"
        "<i>Например: 80000</i>",
        parse_mode="HTML"
    )


@bot.message_handler(func=lambda m: m.text in ["✈️ Авиабилеты", "🏨 Отели", "🔥 Горящие туры", "👨‍💼 Менеджер", "ℹ️ О компании"])
def menu_buttons(message):
    """Заглушки для кнопок меню"""
    responses = {
        "✈️ Авиабилеты": "✈️ Раздел 'Авиабилеты' в разработке",
        "🏨 Отели": "🏨 Раздел 'Отели' в разработке",
        "🔥 Горящие туры": "🔥 Раздел 'Горящие туры' в разработке",
        "👨‍💼 Менеджер": "👨‍💼 Менеджер скоро свяжется с вами",
        "ℹ️ О компании": "ℹ️ Мы — лучшее турагентство с 2010 года!"
    }
    bot.send_message(message.chat.id, responses.get(message.text, "Раздел в разработке"))



# ПОШАГОВЫЙ ОПРОС
@bot.message_handler(content_types=["text"])
def process_tour_survey(message):
    user_id = message.from_user.id
    text = message.text.strip()
    
    # Если не в опросе — игнорируем
    if user_id not in tour_surveys:
        return
    
    survey = tour_surveys[user_id]
    step = survey["step"]

    # ШАГ 1: Бюджет
    if step == "budget":
        # Убираем пробелы и проверяем число
        clean_text = text.replace(" ", "").replace(",", "")
        if not clean_text.isdigit():
            bot.send_message(message.chat.id, "❌ Введите число (например: 80000)")
            return
        
        budget = int(clean_text)
        if budget < 10000:
            bot.send_message(message.chat.id, "❌ Минимальный бюджет: 10 000 ₽")
            return
        if budget > 1000000:
            bot.send_message(message.chat.id, "❌ Максимальный бюджет: 1 000 000 ₽")
            return
        
        survey["answers"]["budget"] = budget
        survey["step"] = "tourists"
        
        bot.send_message(
            message.chat.id,
            f"✅ Бюджет: {budget:,} ₽\n\n"
            f"👥 <b>Вопрос 2 из 7:</b>\n"
            f"Сколько человек поедет? (число от 1 до 10)",
            parse_mode="HTML"
        )
    
    # ШАГ 2: Количество туристов
    elif step == "tourists":
        if not text.isdigit():
            bot.send_message(message.chat.id, "❌ Введите число")
            return
        
        tourists = int(text)
        if tourists < 1 or tourists > 10:
            bot.send_message(message.chat.id, "❌ От 1 до 10 человек")
            return
        
        survey["answers"]["tourists"] = tourists
        survey["step"] = "type"
        
        # Inline-кнопки для выбора типа отдыха
        markup = types.InlineKeyboardMarkup()
        markup.row(
            types.InlineKeyboardButton("🏖 Пляжный", callback_data="type_beach"),
            types.InlineKeyboardButton("🏛 Экскурсионный", callback_data="type_tour")
        )
        markup.row(
            types.InlineKeyboardButton("🎿 Активный", callback_data="type_active"),
            types.InlineKeyboardButton("👨‍👩‍👧 Семейный", callback_data="type_family")
        )
        markup.row(
            types.InlineKeyboardButton("💕 Романтический", callback_data="type_romantic"),
            types.InlineKeyboardButton("🍽 Гастрономический", callback_data="type_food")
        )
        markup.add(types.InlineKeyboardButton("🛍 Шопинг", callback_data="type_shopping"))
        
        bot.send_message(
            message.chat.id,
            f"✅ Туристов: {tourists}\n\n"
            f"🎯 <b>Вопрос 3 из 7:</b>\n"
            f"Какой тип отдыха предпочитаете?",
            reply_markup=markup,
            parse_mode="HTML"
        )
    

    # ШАГ 3: Тип отдыха (обработка inline-кнопок)
    elif step == "type" and text.startswith("type_"):
        # Этот шаг обрабатывается в callback_handler ниже
        pass

    # ШАГ 4: Дата поездки
    elif step == "date":
        try:
            # Пробуем разные форматы даты
            for fmt in ["%d.%m.%Y", "%d/%m/%Y", "%Y-%m-%d"]:
                try:
                    date = datetime.strptime(text, fmt)
                    break
                except ValueError:
                    continue
            else:
                raise ValueError
            
            # Проверяем, что дата в будущем
            if date.date() < datetime.now().date():
                bot.send_message(message.chat.id, "❌ Дата должна быть в будущем")
                return
            
            survey["answers"]["date"] = date.strftime("%d.%m.%Y")
            survey["step"] = "duration"
            
            bot.send_message(
                message.chat.id,
                f"✅ Дата: {survey['answers']['date']}\n\n"
                f"📅 <b>Вопрос 5 из 7:</b>\n"
                f"На сколько дней планируете поездку? (число от 3 до 30)",
                parse_mode="HTML"
            )
        except ValueError:
            bot.send_message(
                message.chat.id,
                "❌ Неверный формат даты.\n"
                "Используйте: ДД.ММ.ГГГГ (например: 15.06.2024)"
            )
    
    # ШАГ 5: Продолжительность
    elif step == "duration":
        if not text.isdigit():
            bot.send_message(message.chat.id, "❌ Введите число")
            return
        
        duration = int(text)
        if duration < 3 or duration > 30:
            bot.send_message(message.chat.id, "❌ От 3 до 30 дней")
            return
        
        survey["answers"]["duration"] = duration
        survey["step"] = "departure"
        
        # Inline-кнопки для города вылета
        markup = types.InlineKeyboardMarkup()
        markup.row(
            types.InlineKeyboardButton("Москва", callback_data="city_moscow"),
            types.InlineKeyboardButton("Санкт-Петербург", callback_data="city_spb")
        )
        markup.row(
            types.InlineKeyboardButton("Казань", callback_data="city_kazan"),
            types.InlineKeyboardButton("Екатеринбург", callback_data="city_ekb")
        )
        markup.add(types.InlineKeyboardButton("Новосибирск", callback_data="city_nsk"))
        
        bot.send_message(
            message.chat.id,
            f"✅ Продолжительность: {duration} дней\n\n"
            f"🛫 <b>Вопрос 6 из 7:</b>\n"
            f"Из какого города вылет?",
            reply_markup=markup,
            parse_mode="HTML"
        )

    # ШАГ 6: Город вылета (обработка inline-кнопок)
    elif step == "city" and text.startswith("city_"):
        # Этот шаг обрабатывается в callback_handler ниже
        pass
    
    # ШАГ 7: Предпочтения по климату
    elif step == "climate":
        climate_map = {
            "жарко": "жаркий",
            "тепло": "тёплый",
            "умеренно": "умеренный",
            "холодно": "холодный"
        }
        
        text_lower = text.lower()
        if text_lower not in climate_map:
            bot.send_message(
                message.chat.id,
                "❌ Выберите из вариантов: жарко, тепло, умеренно, холодно"
            )
            return
        
        survey["answers"]["climate"] = climate_map[text_lower]
        
        # Подбираем страны
        recommendations = get_recommendations(survey["answers"])
        
        # Формируем итоговое сообщение
        a = survey["answers"]
        type_names = {
            "beach": "Пляжный",
            "tour": " Экскурсионный",
            "active": " Активный",
            "family": " Семейный",
            "food": "Гастрономический",
            "shopping": " Шопинг"
        }
        
        result = (
            f"🎉 <b>Подбор завершён!</b>\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 <b>Бюджет:</b> {a['budget']:,} ₽\n"
            f"👥 <b>Туристов:</b> {a['tourists']}\n"
            f"🎯 <b>Тип отдыха:</b> {type_names[a['type']]}\n"
            f"📅 <b>Дата:</b> {a['date']}\n"
            f"⏱ <b>Дней:</b> {a['duration']}\n"
            f"🛫 <b>Вылет:</b> {a['city']}\n"
            f"🌤 <b>Климат:</b> {a['climate']}\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
        )
        
        if recommendations:
            result += "✨ <b>Рекомендуем:</b>\n\n"
            for i, country in enumerate(recommendations, 1):
                result += f"{i}. {country}\n"
            result += "\n Для бронирования свяжитесь с менеджером!"
        else:
            result += "😔 К сожалению, не нашли подходящих вариантов.\n"
            result += "Попробуйте изменить параметры или свяжитесь с менеджером."
        
        bot.send_message(message.chat.id, result, parse_mode="HTML")
        
        # Логируем
        print(f" Подбор тура: {a}")
        
        # Удаляем из хранилища
        del tour_surveys[user_id]

# ОБРАБОТКА INLINE-КНОПОК
@bot.callback_query_handler(func=lambda call: call.data.startswith("type_"))
def handle_type_selection(call):
    user_id = call.from_user.id
    
    if user_id not in tour_surveys or tour_surveys[user_id]["step"] != "type":
        bot.answer_callback_query(call.id, "Сначала начните подбор: /menu")
        return
    
    type_key = call.data.split("_")[1]
    tour_surveys[user_id]["answers"]["type"] = type_key
    tour_surveys[user_id]["step"] = "date"
    
    type_names = {
        "beach": " Пляжный",
        "tour": " Экскурсионный",
        "active": " Активный",
        "family": " Семейный",
        "food": " Гастрономический",
        "shopping": " Шопинг"
    }
    
    bot.answer_callback_query(call.id, f"Выбрано: {type_names[type_key]}")
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f" Тип отдыха: {type_names[type_key]}\n\n <b>Вопрос 4 из 7:</b>\nКогда планируете поездку? (ДД.ММ.ГГГГ)",
        parse_mode="HTML",
        reply_markup=None
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("city_"))
def handle_city_selection(call):
    user_id = call.from_user.id
    
    if user_id not in tour_surveys or tour_surveys[user_id]["step"] != "duration":
        bot.answer_callback_query(call.id, "Сначала начните подбор: /menu")
        return
    
    city_key = call.data.split("_")[1]
    city_names = {
        "moscow": "Москва",
        "spb": "Санкт-Петербург",
        "kazan": "Казань",
        "ekb": "Екатеринбург",
        "nsk": "Новосибирск"
    }
    
    tour_surveys[user_id]["answers"]["city"] = city_names[city_key]
    tour_surveys[user_id]["step"] = "climate"
    
    bot.answer_callback_query(call.id, f"Выбрано: {city_names[city_key]}")
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f" Город вылета: {city_names[city_key]}\n\n🌤 <b>Вопрос 7 из 7 (последний):</b>\nКакой климат предпочитаете?\n(жарко / тепло / умеренно / холодно)",
        parse_mode="HTML",
        reply_markup=None
    )


# ЛОГИКА ПОДБОРА СТРАН
def get_recommendations(answers):
    """Подбирает страны на основе ответов"""
    budget = answers["budget"]
    tourists = answers["tourists"]
    tour_type = answers["type"]
    duration = answers["duration"]
    climate = answers["climate"]
    
    # Маппинг типов
    type_map = {
        "beach": "пляжный",
        "tour": "экскурсионный",
        "active": "активный",
        "family": "семейный",
        "food": "гастрономический",
        "shopping": "шопинг"
    }
    
    tour_type_rus = type_map.get(tour_type, "")
    
    recommendations = []
    
    for country in countries_db:
        score = 0
        
        # Проверка бюджета (учитываем количество туристов)
        total_budget = budget * tourists
        country_budget_min = country["budget_min"] * tourists
        country_budget_max = country["budget_max"] * tourists
        
        if country_budget_min <= total_budget <= country_budget_max:
            score += 3
        elif total_budget >= country_budget_min:
            score += 1
        
        # Проверка типа отдыха
        if tour_type_rus in country["types"]:
            score += 3
        
        # Проверка климата
        if climate in country["climate"]:
            score += 2
        
        # Проверка продолжительности
        if country["duration_min"] <= duration <= country["duration_max"]:
            score += 2
        
        # Если набрал достаточно очков — добавляем
        if score >= 5:
            recommendations.append((country["name"], score))
    
    # Сортируем по score и берём топ-3
    recommendations.sort(key=lambda x: x[1], reverse=True)
    return [name for name, score in recommendations[:3]]

# НАТИВНЫЕ ОПРОСЫ (из предыдущего кода)
@bot.message_handler(commands=["poll"])
def send_poll(message):
    sent = bot.send_poll(
        chat_id=message.chat.id,
        question="Какой твой любимый язык программирования?",
        options=["Python 🐍", "JavaScript 🌐", "C++ ⚙️", "Java ☕", "Другой"],
        is_anonymous=False,
        allows_multiple_answers=False,
    )
    poll = sent.poll
    poll_results[poll.id] = {}
    poll_options[poll.id] = {opt.id: opt.text for opt in poll.options}


@bot.poll_answer_handler()
def handle_poll_answer(poll_answer):
    poll_id = poll_answer.poll_id
    user_id = poll_answer.user.id
    option_ids = poll_answer.option_ids
    
    if poll_id not in poll_results:
        poll_results[poll_id] = {}
    
    if option_ids:
        poll_results[poll_id][user_id] = option_ids[0]
    else:
        poll_results[poll_id].pop(user_id, None)


@bot.message_handler(commands=["results"])
def show_results(message):
    if not poll_results:
        bot.send_message(message.chat.id, "Опросов пока не было.")
        return
    
    lines = ["📊 Результаты опросов:\n"]
    for poll_id, votes in poll_results.items():
        lines.append(f"Опрос {poll_id}:")
        counts = {}
        for opt_id in votes.values():
            text = poll_options[poll_id].get(opt_id, "?")
            counts[text] = counts.get(text, 0) + 1
        for text, cnt in counts.items():
            lines.append(f"  • {text}: {cnt}")
        lines.append("")
    
    bot.send_message(message.chat.id, "\n".join(lines))


# СТАРТ
@bot.message_handler(commands=["start"])
def cmd_start(message):
    bot.send_message(
        message.chat.id,
        " Добро пожаловать!\n\n"
        "/menu — главное меню\n"
        "/poll — голосование\n"
        "/results — результаты голосования"
    )


bot.infinity_polling()

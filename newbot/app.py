import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

# Импортируем функции из map2.py
from map import get_road_distance

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Токен бота (замените на свой)
BOT_TOKEN = "7686754250:AAF_ihU6ktt5UG2AP2dR9fAcnWkKKlu1mAo"

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# Состояния FSM
class RouteStates(StatesGroup):
    waiting_from = State()
    waiting_to = State()


d = {
    "восточный": 120,
    "северный": 100,
}


# Клавиатура с популярными маршрутами
def get_main_keyboard():
    # Создаем кнопки из словаря
    district_buttons = []
    for i in d.keys():
        district_buttons.append([KeyboardButton(text=i)])

    # Добавляем остальные кнопки
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            *district_buttons,  # Распаковываем кнопки районов
            [
                KeyboardButton(text="📍 Москва - СПб"),
                KeyboardButton(text="📍 СПб - Москва"),
            ],
            [
                KeyboardButton(text="🏛️ Кремль - Эрмитаж"),
                KeyboardButton(text="🎯 Красная площадь - Невский пр."),
            ],
            [
                KeyboardButton(text="💡 Примеры адресов"),
                KeyboardButton(text="❌ Отмена"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие...",
    )
    return keyboard


# Команда /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🚗 <b>Добро пожаловать в бот для расчета маршрутов!</b>\n\n"
        "Я могу рассчитать расстояние и время в пути между любыми адресами в России.\n\n"
        "Выберите действие на клавиатуре или введите адреса вручную в формате:\n"
        "<code>Откуда → Куда</code>\n\n"
        "Например: <code>Москва Красная площадь → Санкт-Петербург Невский проспект</code>",
        parse_mode="HTML",
        reply_markup=get_main_keyboard(),
    )


# Обработка кнопки "Рассчитать маршрут"
@dp.message(lambda message: message.text == "🚗 Рассчитать маршрут")
async def start_route_calculation(message: types.Message, state: FSMContext):
    await message.answer(
        "📍 Введите <b>откуда</b> выезжаем:\n\nНапример: <i>Москва Красная площадь</i>",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove(),
    )
    await state.set_state(RouteStates.waiting_from)


# Обработка ввода пункта отправления
@dp.message(RouteStates.waiting_from)
async def process_from_address(message: types.Message, state: FSMContext):
    await state.update_data(from_address=message.text)
    await message.answer(
        "📍 Теперь введите <b>куда</b> едем:\n\n"
        "Например: <i>Санкт-Петербург Невский проспект</i>",
        parse_mode="HTML",
    )
    await state.set_state(RouteStates.waiting_to)


# Обработка ввода пункта назначения и расчет маршрута
@dp.message(RouteStates.waiting_to)
async def process_to_address(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    from_address = user_data["from_address"]
    to_address = message.text

    # Показываем статус обработки
    processing_msg = await message.answer("🔍 Ищем адреса и рассчитываем маршрут...")

    # Расчет маршрута
    result = get_road_distance(from_address, to_address)

    if result:
        response_text = (
            f"🚗 <b>Маршрут рассчитан!</b>\n\n"
            f"📍 <b>От:</b> {result['from_address']}\n"
            f"📍 <b>До:</b> {result['to_address']}\n\n"
            f"📏 <b>Расстояние:</b> {result['distance_km']} км\n"
            f"⏱️ <b>Время в пути:</b> {result['time_min']} мин\n\n"
            f"<i>Примерное время без учета пробок и остановок</i>"
        )
    else:
        response_text = (
            "❌ <b>Не удалось построить маршрут</b>\n\n"
            "Попробуйте:\n"
            "• Указать адреса более конкретно\n"
            "• Использовать формат: <i>Город Улица</i>\n"
            "• Выбрать готовый маршрут из меню"
        )

    await processing_msg.delite()
    await message.answer(
        response_text, parse_mode="HTML", reply_markup=get_main_keyboard()
    )
    await state.clear()


# Обработка отмены
@dp.message(lambda message: message.text == "❌ Отмена")
async def cancel_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Действие отменено", reply_markup=get_main_keyboard())


# Запуск бота
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    print("Бот запущен...")
    asyncio.run(main())

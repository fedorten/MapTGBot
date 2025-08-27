from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

from map import get_coordinates, get_road_distance


PRICE_PER_KM = 99


class Road(StatesGroup):
    first_city = State()
    second_city = State()


storage = MemoryStorage()
bot = Bot(token="7686754250:AAF_ihU6ktt5UG2AP2dR9fAcnWkKKlu1mAo")
dp = Dispatcher(storage=storage)


# Создаем клавиатуру один раз
def create_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="/start"), KeyboardButton(text="/distance_road")],
        ],
        resize_keyboard=True,
        one_time_keyboard=False,
    )


main_keyboard = create_main_keyboard()


@dp.message(Command("start"))
async def start_command(message: Message) -> None:
    """Обработчик команды /start"""
    user = message.from_user
    await message.answer(f"Привет, {user.first_name}! 👋", reply_markup=main_keyboard)


@dp.message(Command("distance_road"))
async def distance_road_command(message: Message, state: FSMContext) -> None:
    """Обработчик команды /distance_road"""
    await message.answer("📍 Введите название города отправления:")
    await state.set_state(Road.first_city)


@dp.message(Road.first_city)
async def process_first_city(message: Message, state: FSMContext) -> None:
    """Обработка первого города"""
    city_name = message.text.strip()
    first_city_coords = get_coordinates(city_name)

    if not first_city_coords:
        await message.answer("❌ Город не найден. Попробуйте ввести еще раз:")
        return

    await state.update_data(first_city=first_city_coords, first_city_name=city_name)
    await message.answer("📍 Введите название города прибытия:")
    await state.set_state(Road.second_city)


@dp.message(Road.second_city)
async def process_second_city(message: Message, state: FSMContext) -> None:
    """Обработка второго города и расчет стоимости"""
    city_name = message.text.strip()
    second_city_coords = get_coordinates(city_name)

    if not second_city_coords:
        await message.answer("❌ Город не найден. Попробуйте ввести еще раз:")
        return

    # Получаем данные из состояния
    data = await state.get_data()
    first_city_coords = data.get("first_city")
    first_city_name = data.get("first_city_name", "Город 1")

    # Рассчитываем расстояние
    try:
        distance = get_road_distance(first_city_coords, second_city_coords)
        total_price = distance * PRICE_PER_KM

        # Форматируем числа для лучшей читаемости
        formatted_distance = f"{distance:,.0f}".replace(",", " ")
        formatted_price = f"{total_price:,.0f}".replace(",", " ")

        await message.answer(
            f"🚛 Расчет стоимости перевозки\n\n"
            f"📍 Маршрут: {first_city_name} → {city_name}\n"
            f"📏 Расстояние: {formatted_distance} км\n"
            f"💰 Тариф: {PRICE_PER_KM} руб/км\n"
            f"💵 Общая стоимость: {formatted_price} руб\n\n"
            f"_Для нового расчета используйте /distance_road_"
        )

    except Exception as e:
        await message.answer(
            "❌ Произошла ошибка при расчете расстояния. Попробуйте позже."
        )
    await state.clear()


@dp.message()
async def handle_unknown_messages(message: Message) -> None:
    """Обработчик неизвестных сообщений"""
    await message.answer(
        "🤖 Я понимаю только команды:\n"
        "/start - начать работу\n"
        "/distance_road - рассчитать стоимость перевозки",
        reply_markup=main_keyboard,
    )


if __name__ == "__main__":
    dp.run_polling(bot)

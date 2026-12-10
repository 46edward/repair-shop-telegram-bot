from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from bot.db import get_session
from src.exceptions import RepairShopError
from src.services import OrderService

router = Router()

class NewOrderStates(StatesGroup):
    client_name = State()
    client_phone = State()
    device_type = State()
    brand = State()
    problem_description = State()
    initial_labor_cost = State()

@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Bot is running."
        "Commands:"
        "/new_order - Create new order"
        "/orders - List of all orders"
        "/cancel - Cancel the current order"
        )

@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    current_state = await state.get_state()
    if current_state is None:
        await message.answer("There are no active steps to cancel them")
        return
    await state.clear()
    await message.answer("Order creation has been canceled")

@router.message(Command("orders"))
async def cmd_orders(message: Message) -> None:
    with get_session() as session:
        service = OrderService(session)
        orders = service.list_orders()

        if not orders:
            await message.answer("There are no orders yet. Create new using /new_order")
            return

        lines = ["<b>List of orders</b>\n"]
        for order in orders:
            lines.append(
                f"<b>#{order.id}</b> | {order.device.brand} ({order.device.device_type})"
                f"<code>{order.device.status.value}</code>\n"
                f"Client: {order.client.full_name} ({order.client.phone})\n"
                f"Problem: {order.device.problem_description}"
            )

    await message.answer("\n".join(lines), parse_mode="HTML")

@router.message(Command("new_order"))
async def cmd_new_order(message: Message, state: FSMContext) -> None:
    await state.set_state(NewOrderStates.client_name)
    await message.answer("Client name:")

@router.message(NewOrderStates.client_name)
async def process_client_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if not name:
        await message.answer("Name can not be empty. Enter client name:")
        return
    await state.update_data(client_name=name)
    await state.set_state(NewOrderStates.client_phone)
    await message.answer("Enter client phone: (example: +123456789)")

@router.message(NewOrderStates.client_phone)
async def process_client_phone(message: Message, state: FSMContext) -> None:
    phone = (message.text or "").strip()
    if not phone:
        await message.answer("Phone can not be empty. Enter client phone:")
        return
    await state.update_data(client_phone=phone)
    await state.set_state(NewOrderStates.device_type)
    await message.answer("Enter device type: (phone, laptop, smartwatch)")

@router.message(NewOrderStates.device_type)
async def process_device_type(message: Message, state: FSMContext) -> None:
    device_type = (message.text or "").strip()
    if not device_type:
        await message.answer("Device type can not be empty. Enter device type:")
        return
    await state.update_data(device_type=device_type)
    await state.set_state(NewOrderStates.brand)
    await message.answer("Enter brand: (exaple: Apple, Samsung)")

@router.message(NewOrderStates.brand)
async def process_brand(message: Message, state: FSMContext) -> None:
    brand = (message.text or "").strip()
    if not brand:
        message.answer("Brand can not be empty. Enter brand:")
        return
    await state.update_data(brand=brand)
    await state.set_state(NewOrderStates.problem_description)
    await message.answer("Describe the problem")

@router.message(NewOrderStates.problem_description)
async def process_problem_description(message: Message, state: FSMContext) -> None:
    problem = (message.text or "").strip()
    if not problem:
        message.answer("Problem description can not be empty. Please, describe problem:")
        return
    await state.update_data(problem_description=problem)
    await state.set_state(NewOrderStates.initial_labor_cost)
    await message.answer("Enter labor cost: (example 50.0)")

@router.message(NewOrderStates.initial_labor_cost)
async def process_initial_labor_cost(message: Message, state: FSMContext) -> None:
    raw_cost = (message.text or "").strip().replace(",", ".")
    try:
        labor_cost = float(raw_cost)
    except ValueError:
        await message.answer("Enter correct number: (exaple: 50 or 70.0)")
        return

    data = await state.get_data()

    try:
        with get_session() as session:
            service = OrderService(session)
            order = service.create_order(
                client_name=data["client_name"],
                client_phone=data["client_phone"],
                device_type=data["device_type"],
                brand=data["brand"],
                problem_description=data["problem_description"],
                initial_labor_cost=labor_cost,
            )
            order_id=order.id
            status_value = order.device.status.value
    except RepairShopError as exc:      
        await state.clear()
        await message.answer(f"Error {exc}")
        return

    await state.clear()
    await message.answer(
        f"Order <b>#{order_id}</b> crete. Status: <code>{status_value}</code>",
        parse_mode="HTML"
    )
    
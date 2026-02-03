"""FSM-состояния бота."""

from aiogram.fsm.state import State, StatesGroup


class DoCommandState(StatesGroup):
    """Состояния для потока команды /do."""

    waiting_for_input = State()  # Ожидание голосового или текстового ввода после /do

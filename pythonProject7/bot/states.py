from aiogram.fsm.state import State, StatesGroup

class AddWalletState(StatesGroup):
    waiting_for_address = State()

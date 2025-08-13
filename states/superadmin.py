from aiogram.fsm.state import State, StatesGroup
class AddSuperadmin(StatesGroup):
    fio = State()
    tg_id = State()


class RemoveSuperadmin(StatesGroup):
    fio = State()

class AddChannel(StatesGroup):
    channel_url = State()
    channel_id = State()


class delChannels(StatesGroup):
    channel_id = State()

class editChannels(StatesGroup):
    channel_name = State()
    channel_new_name = State()

class addBots(StatesGroup):
    url = State()

class delbot_urls(StatesGroup):
    urls = State()

class ADCadd(StatesGroup):
    adc_title = State()
    msg_id = State()
    til = State()

class types_adc_state(StatesGroup):
    text = State()
    call_data = State()
    status = State()

class AddKonkurs(StatesGroup):
    title = State()
    maqsad = State()
    image = State()
    description = State()
    channel_url = State()
    count_permission = State()


class delKonkurs(StatesGroup):
    channel_url = State()

class Addkonkurs(StatesGroup):
    gifts = State()


class Removekonkurs(StatesGroup):
    konkursid = State()
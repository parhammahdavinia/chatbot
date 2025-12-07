from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def stream_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Spotify", callback_data="svc_spotify")],
        [InlineKeyboardButton(text="Apple Music", callback_data="svc_apple")],
        [InlineKeyboardButton(text="YouTube Music", callback_data="svc_youtube")],
        [InlineKeyboardButton(text="SoundCloud", callback_data="svc_soundcloud")],
        [InlineKeyboardButton(text="Radio Javan", callback_data="svc_radiojavan")],
        [InlineKeyboardButton(text="Castbox", callback_data="svc_castbox")],
        [InlineKeyboardButton(text="Musixmatch", callback_data="svc_musixmatch")],
        [InlineKeyboardButton(text="Deezer", callback_data="svc_deezer")],
        [InlineKeyboardButton(text="SiriusXM", callback_data="svc_siriusxm")],
        [InlineKeyboardButton(text="DJcity", callback_data="svc_djcity")],
        [InlineKeyboardButton(text="iHeartRadio", callback_data="svc_iheartradio")],
        [InlineKeyboardButton(text="TuneIn", callback_data="svc_tunein")],
        [InlineKeyboardButton(text="FitRadio", callback_data="svc_fitradio")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="order")],
    ])

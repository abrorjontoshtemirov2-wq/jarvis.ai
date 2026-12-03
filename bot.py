import asyncio
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp

# Yangi olgan tokeningizni shu yerga qo'ying
TOKEN = os.getenv("9255678952:AAEHXgTrDPBijHEab2kNn4HcPT0TbP7JDrM")

bot = Bot(token=TOKEN)
dp = Dispatcher()

user_lang = {}

TEXTS = {
    "uz": {
        "welcome": "✅ O'zbek tili tanlandi!\nInstagram video yoki Reels havolasini yuboring.",
        "wrong_link": "❌ Iltimos, to'g'ri Instagram havolasini yuboring.",
        "downloading": "⏳ Video yuklanmoqda, biroz kuting...",
        "caption": "🎬 Mana videongiz!",
        "error": "⚠️ Xatolik yuz berdi. Profil yopiq (private) yoki video 50 MB dan katta bo'lishi mumkin."
    },
    "en": {
        "welcome": "✅ English selected!\nSend an Instagram video or Reels link.",
        "wrong_link": "❌ Please send a valid Instagram link.",
        "downloading": "⏳ Downloading video, please wait...",
        "caption": "🎬 Here is your video!",
        "error": "⚠️ An error occurred. The profile might be private or video is over 50 MB."
    },
    "ru": {
        "welcome": "✅ Выбран русский язык!\nОтправьте ссылку на видео или Reels из Instagram.",
        "wrong_link": "❌ Пожалуйста, отправьте правильную ссылку на Instagram.",
        "downloading": "⏳ Видео загружается, подождите немного...",
        "caption": "🎬 Вот ваше видео!",
        "error": "⚠️ Произошла ошибка. Возможно, профиль закрыт или видео больше 50 МБ."
    },
    "es": {
        "welcome": "✅ ¡Español seleccionado!\nEnvía un enlace de video o Reels de Instagram.",
        "wrong_link": "❌ Por favor, envía un enlace válido de Instagram.",
        "downloading": "⏳ Descargando video, por favor espera...",
        "caption": "🎬 ¡Aquí tienes tu video!",
        "error": "⚠️ Ocurrió un error. El perfil puede ser privado."
    },
    "de": {
        "welcome": "✅ Deutsch ausgewählt!\nSenden Sie einen Instagram-Video- oder Reels-Link.",
        "wrong_link": "❌ Bitte senden Sie einen gültigen Instagram-Link.",
        "downloading": "⏳ Video wird heruntergeladen, bitte warten...",
        "caption": "🎬 Hier ist Ihr Video!",
        "error": "⚠️ Ein Fehler ist aufgetreten. Das Profil ist möglicherweise privat."
    },
    "fr": {
        "welcome": "✅ Français sélectionné !\nEnvoyez un lien vidéo ou Reels Instagram.",
        "wrong_link": "❌ Veuillez envoyer un lien Instagram valide.",
        "downloading": "⏳ Téléchargement de la vidéo, veuillez patienter...",
        "caption": "🎬 Voici votre vidéo !",
        "error": "⚠️ Une erreur s'est produite. Le profil est peut-être privé."
    },
    "tr": {
        "welcome": "✅ Türkçe seçildi!\nInstagram video veya Reels bağlantısını gönderin.",
        "wrong_link": "❌ Lütfen geçerli bir Instagram bağlantısı gönderin.",
        "downloading": "⏳ Video indiriliyor, lütfen bekleyin...",
        "caption": "🎬 İşte videonuz!",
        "error": "⚠️ Bir hata oluştu. Profil gizli olabilir."
    },
    "ar": {
        "welcome": "✅ تم اختيار اللغة العربية!\nأرسل رابط فيديو أو ريلز من إنستغرام.",
        "wrong_link": "❌ يرجى إرسال رابط إنستغرام صحيح.",
        "downloading": "⏳ جاري تحميل الفيديو، يرجى الانتظار...",
        "caption": "🎬 تفضل الفيديو الخاص بك!",
        "error": "⚠️ حدث خطأ. قد يكون الحساب خاصًا."
    },
    "it": {
        "welcome": "✅ Italiano selezionato!\nInvia un link video o Reels di Instagram.",
        "wrong_link": "❌ Per favore, invia un link Instagram valido.",
        "downloading": "⏳ Download del video in corso, attendere...",
        "caption": "🎬 Ecco il tuo video!",
        "error": "⚠️ Si è verificato un errore. Il profilo potrebbe essere privato."
    },
    "pt": {
        "welcome": "✅ Português selecionado!\nEnvie um link de vídeo ou Reels do Instagram.",
        "wrong_link": "❌ Por favor, envie um link válido do Instagram.",
        "downloading": "⏳ Baixando vídeo, aguarde...",
        "caption": "🎬 Aqui está o seu vídeo!",
        "error": "⚠️ Ocorreu um erro. O perfil pode ser privado."
    },
    "kk": {
        "welcome": "✅ Қазақ тілі таңдалды!\nInstagram видео немесе Reels сілтемесін жіберіңіз.",
        "wrong_link": "❌ Дұрыс Instagram сілтемесін жіберіңіз.",
        "downloading": "⏳ Видео жүктелуде, сәл күтіңіз...",
        "caption": "🎬 Міне, сіздің видеоңыз!",
        "error": "⚠️ Қате пайда болды. Профиль жабық болуы мүмкін."
    },
    "ky": {
        "welcome": "✅ Кыргыз тили тандалды!\nInstagram видео же Reels шилтемесин жөнөтүңүз.",
        "wrong_link": "❌ Туура Instagram шилтемесин жөнөтүңүз.",
        "downloading": "⏳ Видео жүктөлүүдө, бир аз күтүңүз...",
        "caption": "🎬 Мына сиздин видеоңуз!",
        "error": "⚠️ Ката кетти. Профиль жабык болушу мүмкін."
    },
    "tg": {
        "welcome": "✅ Забони тоҷикӣ интихоб шуд!\nПайванди видео ё Reels-и Instagram-ро фиристед.",
        "wrong_link": "❌ Лутфан, пайванди дурусти Instagram-ро фиристед.",
        "downloading": "⏳ Видео боргирӣ мешавад, каме интизор шавед...",
        "caption": "🎬 Ана видеои шумо!",
        "error": "⚠️ Хатогӣ рӯй дод. Профил метавонад пӯшида бошад."
    },
    "ko": {
        "welcome": "✅ 한국어가 선택되었습니다!\n인스타그램 동영상 또는 릴스 링크를 보내주세요.",
        "wrong_link": "❌ 올바른 인스타그램 링크를 보내주세요.",
        "downloading": "⏳ 동영상을 다운로드 중입니다. 잠시만 기다려주세요...",
        "caption": "🎬 요청하신 동영상입니다!",
        "error": "⚠️ 오류가 발생했습니다. 비공개 계정일 수 있습니다."
    },
    "ja": {
        "welcome": "✅ 日本語が選択されました！\nInstagramの動画またはリールのリンクを送信してください。",
        "wrong_link": "❌ 有効なInstagramのリンクを送信してください。",
        "downloading": "⏳ 動画をダウンロードしています。少々お待ちください...",
        "caption": "🎬 動画はこちらです！",
        "error": "⚠️ エラーが発生しました。非公開アカウントの可能性があります。"
    }
}

def get_lang_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")
        ],
        [
            InlineKeyboardButton(text="🇪🇸 Español", callback_data="lang_es"),
            InlineKeyboardButton(text="🇩🇪 Deutsch", callback_data="lang_de"),
            InlineKeyboardButton(text="🇫🇷 Français", callback_data="lang_fr")
        ],
        [
            InlineKeyboardButton(text="🇹🇷 Türkçe", callback_data="lang_tr"),
            InlineKeyboardButton(text="🇸🇦 العربية", callback_data="lang_ar"),
            InlineKeyboardButton(text="🇮🇹 Italiano", callback_data="lang_it")
        ],
        [
            InlineKeyboardButton(text="🇵🇹 Português", callback_data="lang_pt"),
            InlineKeyboardButton(text="🇰🇿 Қазақша", callback_data="lang_kk"),
            InlineKeyboardButton(text="🇰🇬 Кыргызча", callback_data="lang_ky")
        ],
        [
            InlineKeyboardButton(text="🇹🇯 Тоҷикӣ", callback_data="lang_tg"),
            InlineKeyboardButton(text="🇰🇷 한국어", callback_data="lang_ko"),
            InlineKeyboardButton(text="🇯🇵 日本語", callback_data="lang_ja")
        ]
    ])

@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    await message.answer(
        "🌍 Qaysi tilni tanlaysiz? / Choose your language / Выберите язык:",
        reply_markup=get_lang_keyboard()
    )

@dp.callback_query(F.data.startswith("lang_"))
async def set_language(callback: types.CallbackQuery):
    lang = callback.data.split("_")[1]
    user_lang[callback.from_user.id] = lang
    await callback.message.edit_text(TEXTS[lang]["welcome"])
    await callback.answer()

@dp.message()
async def download_instagram(message: types.Message):
    lang = user_lang.get(message.from_user.id, "uz")
    t = TEXTS[lang]

    url = message.text.strip() if message.text else ""
    if "instagram.com" not in url:
        await message.answer(t["wrong_link"])
        return

    wait_msg = await message.answer(t["downloading"])
    filename = f"video_{message.from_user.id}_{message.message_id}.mp4"

    ydl_opts = {
        'outtmpl': filename,
        'format': 'best[ext=mp4][filesize<50M]/best[ext=mp4]',
        'quiet': True
    }

    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(ydl_opts).download([url]))

        video_file = types.FSInputFile(filename)
        await message.answer_video(video_file, caption=t["caption"])
        await wait_msg.delete()
    except Exception:
        await wait_msg.edit_text(t["error"])
    finally:
        if os.path.exists(filename):
            os.remove(filename)

# Render.com serverini yoniq ushlab turish uchun kichik veb-sahifa
async def handle_ping(request):
    return web.Response(text="Jarvis Instagram Bot ishlayapti!")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await start_web_server()
    print("Bot va Web-server ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

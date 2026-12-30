[README_MYANMAR.md](https://github.com/user-attachments/files/36992841/README_MYANMAR.md)
# SHADOW TikTok Downloader Bot

Telegram မှ TikTok link လက်ခံပြီး ဗီဒီယိုဖိုင်ရယူပို့ပေးမည့် Python bot ဖြစ်သည်။

## လိုအပ်ချက်
- Python 3.10+
- Telegram account
- BotFather မှ ရရှိသော bot token

## 1. Bot Token ရယူရန်
1. Telegram တွင် `@BotFather` ကိုဖွင့်ပါ။
2. `/newbot` ပို့ပါ။
3. Bot အမည်နှင့် username သတ်မှတ်ပါ။
4. ရရှိလာသော token ကို လုံခြုံစွာသိမ်းပါ။ Token ကို အခြားသူထံ မပို့ပါနှင့်။

## 2. Windows PC တွင် Run ရန်
Command Prompt ကိုဖွင့်ပြီး project folder ထဲဝင်ပါ။

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set BOT_TOKEN=YOUR_TOKEN_HERE
python bot.py
```

## 3. Android (Termux) တွင် Run ရန်
Termux ကိုဖွင့်ပြီး အောက်ပါ command များကို တစ်ခုချင်း run ပါ။

```bash
pkg update && pkg upgrade
pkg install python git
pip install -r requirements.txt
export BOT_TOKEN="YOUR_TOKEN_HERE"
python bot.py
```

ဖုန်းမှာ Termux ပိတ်သွားခြင်း၊ Android က background process ရပ်ခြင်းတို့ကြောင့် 24/7 မရနိုင်ပါ။

## 4. Cloud Hosting (အရေးကြီး)
ဒီ project က Telegram long-polling bot ဖြစ်ပါတယ်။ Render ရဲ့ free plan မှာ background worker မပါဝင်သလို free web service ကလည်း idle ဖြစ်ရင် sleep ဖြစ်နိုင်ပါတယ်။ ဒါကြောင့် Render free ကို 24/7 hosting အဖြစ် မယူဆပါနှင့်။ လက်ရှိ plan စည်းကမ်းများကို [Render Free Docs](https://render.com/docs/free) မှာ စစ်ဆေးပါ။

အခမဲ့ 24/7 ကို အာမခံနိုင်တဲ့ hosting မရှိနိုင်ပါ။ Always-on VPS/worker အတွက် အခကြေးငွေ လိုနိုင်ပါတယ်။ အခမဲ့စမ်းသပ်ချင်ရင် PC သို့မဟုတ် Android Termux မှာ run လုပ်နိုင်ပေမယ့် device၊ internet နဲ့ power ဖွင့်ထားရပါမယ်။ Cloud ကို deploy မလုပ်မီ ဒီ bot အတွက် webhook-compatible web-service setup သို့မဟုတ် always-on worker လိုအပ်ပါတယ်။

## အသုံးပြုပုံ
Bot ကို `/start` ပို့ပြီး TikTok video URL ကိုပို့ပါ။

## ကန့်သတ်ချက်နှင့် မူပိုင်ခွင့်
- TikTok က download ကို ကန့်သတ်ထားသည့် video များ မရနိုင်ပါ။
- 49 MB ကျော်သောဖိုင်များကို Bot က ပြန်မပို့ပါ။
- ဒီ bot သည် watermark ဖယ်ရှားသည့် tool မဟုတ်ပါ။ Source မှ ရရှိလာသောဖိုင်အတိုင်းသာ ပို့ပေးသည်။
- ကိုယ်ပိုင်ဗီဒီယို သို့မဟုတ် download လုပ်ခွင့်ရှိသော content များအတွက်သာ အသုံးပြုပါ။
- TikTok/Telegram ၏ စည်းမျဉ်းများနှင့် မူပိုင်ခွင့်ဥပဒေများကို လိုက်နာပါ။

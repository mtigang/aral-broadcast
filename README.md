# Aral Broadcast (یک پوشه کامل)

محتویات:

| فایل | توضیح |
|------|--------|
| `broadcast_draft.json` | متن اطلاعیه + entities (بولد کامل، لینک، ایموجی پرمیوم) |
| `user_ids_15k.json` | ۱۵۰۰۰ آیدی کاربر |
| `user_ids_15k.txt` | همان آیدی‌ها خط‌به‌خط |
| `broadcast_fast.py` | اسکریپت ارسال سریع + سنجاق دوطرفه + پیشرفت زنده |

## لینک‌های مستقیم

- پیش‌نویس: https://raw.githubusercontent.com/mtigang/aral-broadcast/main/broadcast_draft.json
- آیدی‌ها: https://raw.githubusercontent.com/mtigang/aral-broadcast/main/user_ids_15k.json
- اسکریپت: https://raw.githubusercontent.com/mtigang/aral-broadcast/main/broadcast_fast.py

## اجرا روی PyDroid

1. هر سه فایل را در یک پوشه دانلود کن
2. داخل `broadcast_fast.py` توکن ربات را بگذار
3. اجرا:

```bash
python broadcast_fast.py
```

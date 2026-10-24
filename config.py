#
#alembic для общение с базой 
#надо создать столбец
# demo и понять для чего файл в папке сервер
# что знавит is active в users
#
#services/
#├── sub_service.py      # Подписки и расчет дат
#├── referral_service.py # Реферальная система
#├── vpn_service.py      # Связь с VPN-панелью (API)
#└── scheduler_tasks.py  # Фоновые проверки по времени 

import os
from dotenv import load_dotenv

load_dotenv()

admin_ids_raw = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = [int(admin_id.strip()) for admin_id in admin_ids_raw.split(",") if admin_id.strip()]

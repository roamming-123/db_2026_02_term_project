ITEM_POOL = [
    {"name": " 죽음의 데스 (무기)",      "item_type": "무기",   "emoji": "🪄"},
    {"name": " 블랙 타임피스 (모자)",     "item_type": "모자",   "emoji": "👑"},
    {"name": " 고요한 은하 (망토)",       "item_type": "망토",   "emoji": "🌌"},
    {"name": " 수정 이슬 (전신옷)",       "item_type": "전신옷", "emoji": "👕"},
    {"name": " 토끼 장갑 (장갑)",         "item_type": "장갑",   "emoji": "🧤"},
    {"name": " 새벽 발걸음 (신발)",       "item_type": "신발",   "emoji": "👟"},
    {"name": " 소원 배달원 모자 (모자)",  "item_type": "모자",   "emoji": "🎩"},
    {"name": " 소프트크림 바 (무기)",     "item_type": "무기",   "emoji": "🍦"},
    {"name": " 감자칩 머리띠 (모자)",     "item_type": "모자",   "emoji": "🥔"},
    {"name": " 사신의 날개 (망토)",       "item_type": "망토",   "emoji": "🦅"},
    {"name": " 33 안경 (눈장식)",        "item_type": "눈장식", "emoji": "🕶️"},
]

# item_id: 1-based 고정
ITEM_ID_MAP   = {i["name"]: idx + 1 for idx, i in enumerate(ITEM_POOL)}
ITEM_NAME_LIST = [i["name"] for i in ITEM_POOL]
ITEM_TYPE_MAP  = {i["name"]: i["item_type"] for i in ITEM_POOL}
ITEM_EMOJI_MAP = {i["name"]: i["emoji"]     for i in ITEM_POOL}
CUBE_ITEMS     = [i["name"] for i in ITEM_POOL]

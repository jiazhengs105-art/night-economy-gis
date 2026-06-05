"""
城市夜经济脉搏 — Mock 数据生成器
围绕上海 5 个商圈做高斯聚类，生成 8000 条 GCJ-02 打卡记录
坐标体系：GCJ-02（高德/火星坐标系），入库存储为 CGCS2000 (≈WGS84 厘米级)
"""

import random
import datetime
from pathlib import Path

# ─── 商圈定义（GCJ-02 坐标） ────────────────────────────────
# center: (lng, lat), sigma_km: 标准差（越小越聚集）, weight: 商圈权重（决定分配到的数据量）
DISTRICTS = [
    {"name": "外滩-南京东路",  "center": (121.490, 31.240), "sigma_km": 0.6,  "weight": 25, "category": "游客打卡"},
    {"name": "南京西路-静安寺", "center": (121.450, 31.228), "sigma_km": 0.5,  "weight": 25, "category": "高端商圈"},
    {"name": "新天地-淮海中路", "center": (121.475, 31.219), "sigma_km": 0.45, "weight": 20, "category": "酒吧夜店"},
    {"name": "五角场-大学路",  "center": (121.515, 31.300), "sigma_km": 0.55, "weight": 15, "category": "夜宵摊位"},
    {"name": "虹桥-古北",     "center": (121.397, 31.210), "sigma_km": 0.7,  "weight": 15, "category": "深夜食堂"},
]

# ─── 数据模板 ───────────────────────────────────────────────
PLATFORMS = ["大众点评", "小红书", "抖音", "美团", "饿了么"]
TOTAL = 8000

# 每条商圈的打卡评论池
CONTENT_POOLS = {
    "外滩-南京东路": [
        "外滩夜景绝了，拍完照来杯鸡尾酒微醺刚好🍸",
        "南京路步行街越夜越热闹，凌晨一点还人挤人",
        "看完灯光秀在和平饭店旁边找到一家隐秘小酒吧",
        "带朋友来外滩打卡，江风吹着太舒服了",
        "外滩十八号的露台酒吧，人均200但夜景值了",
        "深夜在外白渡桥拍照，出片率100%",
        "南京东路地铁口出来全是夜市摊，烟火气拉满",
        "外滩源头酒吧街的氛围太好了，推荐来跨年",
    ],
    "南京西路-静安寺": [
        "恒隆广场旁边新开的精酿啤酒馆，IPA超正",
        "静安寺商圈夜生活太丰富了，太古汇深夜不打烊",
        "南京西路夜跑完来一杯热红酒，生活感拉满",
        "久光百货楼下藏着巨好吃的日式烧鸟",
        "吴江路小吃街升级后夜宵选择更多了",
        "静安嘉里中心的深夜电影院体验不错",
        "静安寺附近找到一家开到凌晨三点的咖啡馆",
        "南京西路后街的隐藏酒吧，门都没有——要自己找",
    ],
    "新天地-淮海中路": [
        "新天地北里的livehouse氛围炸裂，乐队太顶了🔥",
        "凌晨两点从新天地出来，街上全是人",
        "淮海中路这家地下club的DJ太会打了",
        "新天地南里新开的威士忌吧，藏酒300+种",
        "TX淮海的夜店周末排队两小时起步",
        "在新天地喝完酒出来被拉着吃了路边煎饼果子",
        "复兴中路的精酿pub，每周末有驻唱",
        "淮海路夜骑到凌晨，路边24h罗森救了命",
    ],
    "五角场-大学路": [
        "大学路夜宵一条街，串串香吃到凌晨三点🍢",
        "五角场合生汇关门晚，学生党夜生活聚集地",
        "复旦后门的炸鸡店深夜还在排队，学生真能熬",
        "大学城的深夜食堂，人均30吃到撑",
        "五角场万达影城的午夜场，看完去吃海底捞",
        "政民路上全是深夜还在聊天的学生，青春啊",
        "大学路新开的剧本杀店通宵营业",
        "五角场夜市的烤冷面阿姨凌晨四点才收摊",
    ],
    "虹桥-古北": [
        "古北的日式居酒屋一条街，深夜才是主场🏮",
        "虹桥这边深夜食堂真的多，日本人扎堆来",
        "仙霞路的烧肉店深夜还排大队，太卷了",
        "古北家乐福旁边藏着一家深夜关东煮老店",
        "虹桥天地的深夜精酿啤酒节太上头了",
        "在古北找到一家凌晨还在营业的鳗鱼饭店",
        "虹桥路的韩国烤肉店24小时不打烊",
        "古北夜市虽然小但每一家都是宝藏",
    ],
}


def lng_offset_km_to_deg(km: float, lat: float) -> float:
    """纬度 lat 处，km 对应的经度偏移量（近似）"""
    return km / (111.32 * abs(__import__("math").cos(__import__("math").radians(lat))))


def lat_offset_km_to_deg(km: float) -> float:
    """km 对应的纬度偏移量（近似）"""
    return km / 111.32


def generate():
    """主生成逻辑"""
    import math

    random.seed(42)  # 可复现
    rows = []

    for district in DISTRICTS:
        n = int(TOTAL * district["weight"] / 100)
        center_lng, center_lat = district["center"]
        sigma_lng = lng_offset_km_to_deg(district["sigma_km"], center_lat)
        sigma_lat = lat_offset_km_to_deg(district["sigma_km"])
        pool = CONTENT_POOLS[district["name"]]

        for _ in range(n):
            # 高斯聚类坐标
            lng = random.gauss(center_lng, sigma_lng)
            lat = random.gauss(center_lat, sigma_lat)

            # 随机热度权重（1-10，但热门商圈有加成）
            weight_bonus = 2 if district["weight"] >= 20 else 1
            weight = min(10, max(1, int(random.gauss(6 + weight_bonus, 2))))

            # 夜间时间戳：18:00 ~ 次日 04:00，周末更集中
            hour = int(random.gauss(22, 3))  # 均值 22 点
            hour = max(18, min(28, hour))     # 18:00 ~ 28:00(=次日04:00)
            if hour >= 24:
                hour -= 24
                day_offset = 1
            else:
                day_offset = 0

            base_date = datetime.date(2026, 6, 1)  # 不要用 Date.today()，不可复现
            post_time = datetime.datetime(
                base_date.year, base_date.month, base_date.day,
                hour, random.randint(0, 59), random.randint(0, 59)
            ) + datetime.timedelta(days=day_offset)

            platform = random.choice(PLATFORMS)
            content = random.choice(pool)

            rows.append({
                "platform": platform,
                "content": content,
                "weight": weight,
                "post_time": post_time,
                "lng": round(lng, 7),
                "lat": round(lat, 7),
                "district": district["name"],
                "category": district["category"],
            })

    # 打乱顺序（避免商圈扎堆在 SQL 文件里）
    random.shuffle(rows)
    return rows


def write_sql(rows: list[dict], path: Path):
    """将数据写入 SQL INSERT 文件"""
    with open(path, "w", encoding="utf-8") as f:
        f.write("-- 城市夜经济脉搏 — Mock 打卡数据（GCJ-02 坐标，8000 条）\n")
        f.write("-- 生成时间：2026-06-05\n\n")
        f.write("BEGIN;\n\n")

        for r in rows:
            f.write(
                "INSERT INTO social_checkins (platform, content, weight, post_time, geom) "
                "VALUES (\n"
                f"    '{r['platform']}',\n"
                f"    '{r['content']}',\n"
                f"    {r['weight']},\n"
                f"    '{r['post_time'].strftime('%Y-%m-%d %H:%M:%S+08')}',\n"
                f"    ST_GeomFromText('POINT({r['lng']} {r['lat']})', 4490)\n"
                ");\n"
            )

        f.write("\nCOMMIT;\n")

    print(f"[OK] SQL 文件已生成: {path} ({len(rows)} 条)")


def write_csv(rows: list[dict], path: Path):
    """同时输出 CSV 方便查看"""
    import csv
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] CSV 文件已生成: {path} ({len(rows)} 条)")


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    data = generate()

    # 统计
    print(f"共生成 {len(data)} 条打卡记录")
    for d in DISTRICTS:
        cnt = sum(1 for r in data if r["district"] == d["name"])
        print(f"  {d['name']}: {cnt} 条")

    write_sql(data, base / "mock_checkins.sql")
    write_csv(data, base / "mock_checkins.csv")

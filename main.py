"""
城市夜经济脉搏 — FastAPI 后端主入口
PostGIS 空间数据库底座 API 服务
"""

import asyncio
import json
import sys
from contextlib import asynccontextmanager
from typing import Any

import asyncpg

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

# ─── Windows 事件循环兼容 ──────────────────────────────────────
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# ─── 数据库连接配置 ───────────────────────────────────────────
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "password": "123456",
    "database": "postgres",
}

# 全局连接池引用
pool: asyncpg.Pool | None = None


# ─── 应用生命周期 ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI 生命周期管理：
    - 启动时创建 asyncpg 异步连接池
    - 关闭时释放连接池
    """
    global pool
    pool = await asyncpg.create_pool(**DB_CONFIG, min_size=2, max_size=10)
    print(f"[night-eco] 数据库连接池已建立 -> {DB_CONFIG['host']}:{DB_CONFIG['port']}")
    yield
    if pool:
        await pool.close()
        print("[night-eco] 数据库连接池已释放")


# ─── FastAPI 实例 ────────────────────────────────────────────
app = FastAPI(
    title="城市夜经济脉搏 API",
    description="基于 PostGIS 的夜间经济空间数据服务",
    version="0.1.0",
    lifespan=lifespan,
)


# ─── API 路由 ────────────────────────────────────────────────
@app.get("/api/checkins")
async def get_checkins():
    """
    查询所有社交媒体打卡记录。
    返回包含空间坐标 WKT 的 JSON 数组。
    """
    if pool is None:
        return {"error": "数据库连接池未初始化"}

    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT id, platform, content, weight, post_time,
                   ST_AsText(geom) AS geom_wkt
            FROM social_checkins
            ORDER BY id
            """
        )

    # 将 asyncpg.Record 列表转为 JSON 友好的 dict 列表
    results: list[dict[str, Any]] = []
    for row in rows:
        results.append({
            "id": row["id"],
            "platform": row["platform"],
            "content": row["content"],
            "weight": row["weight"],
            "post_time": row["post_time"].isoformat() if row["post_time"] else None,
            "geom_wkt": row["geom_wkt"],
        })

    return results


# ─── 首页：Deck.gl 3D 热力图 ─────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index():
    """3D 蜂窝热力图 — MapLibre 暗黑底图 + Deck.gl HexagonLayer"""
    return """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>城市夜经济脉搏 — 3D 热力图</title>

  <script src="https://unpkg.com/maplibre-gl@3.x/dist/maplibre-gl.js"></script>
  <link href="https://unpkg.com/maplibre-gl@3.x/dist/maplibre-gl.css" rel="stylesheet" />
  <script src="https://unpkg.com/deck.gl@8.9.33/dist.min.js"></script>

  <style>
    body { margin: 0; padding: 0; overflow: hidden; background-color: #111; }
    #map-container { width: 100vw; height: 100vh; }
    #ui-panel {
      position: absolute; top: 20px; left: 20px; z-index: 100;
      background: rgba(20, 20, 20, 0.88); color: #fff;
      padding: 16px 26px; border-radius: 10px; font-family: "Microsoft YaHei", sans-serif;
      border: 1px solid #333; box-shadow: 0 4px 20px rgba(0,0,0,0.6);
      backdrop-filter: blur(8px);
    }
    #ui-panel h1 { margin: 0 0 6px 0; font-size: 1.3rem; font-weight: 600; color: #ffab40; }
    #ui-panel .stat { margin-top: 8px; font-size: 0.9rem; color: #ccc; }
    #ui-panel .stat span { color: #ffab40; font-weight: bold; }
    #status-bar {
      position: absolute; bottom: 20px; right: 20px; z-index: 100;
      background: rgba(20,20,20,0.8); color: #888; font-size: 12px;
      padding: 6px 14px; border-radius: 6px; font-family: "Microsoft YaHei", sans-serif;
    }
  </style>
</head>
<body>

  <div id="ui-panel">
    <h1>🌃 城市夜经济脉搏</h1>
    <div class="stat">打卡点数：<span id="count">--</span></div>
    <div class="stat">总热度值：<span id="total-weight">--</span></div>
  </div>

  <div id="status-bar">按住 Ctrl + 拖动鼠标旋转视角 | 滚轮缩放</div>
  <div id="map-container"></div>

  <script>
    window.mapboxgl = maplibregl;

    // ─── 从后端 API 拉取真实数据 ────────────────────────────────
    fetch('/api/checkins-geojson')
      .then(r => r.json())
      .then(geojson => {
        // 更新面板
        document.getElementById('count').textContent = geojson.features.length;
        let totalW = 0;
        const points = geojson.features.map(f => {
          const [lng, lat] = f.geometry.coordinates;
          const w = f.properties.weight;
          totalW += w;
          return { coordinates: [lng, lat], weight: w };
        });
        document.getElementById('total-weight').textContent = totalW;

        // ─── Deck.gl 3D 蜂窝热力图层 ──────────────────────────────
        const hexagonLayer = new deck.HexagonLayer({
          id: 'night-economy-heatmap',
          data: points,
          pickable: true,
          extruded: true,
          radius: 50,
          elevationScale: 30,
          getPosition: d => d.coordinates,
          getElevationWeight: d => d.weight,
          colorRange: [
            [1, 152, 189],
            [73, 227, 206],
            [216, 254, 181],
            [254, 237, 177],
            [254, 173, 84],
            [209, 55, 78]
          ],
          onHover: ({object, x, y}) => {
            const el = document.getElementById('tooltip');
            if (object) {
              el.innerHTML = `🔥 ${object.points.length} 个打卡点`;
              el.style.display = 'block';
              el.style.left = x + 'px';
              el.style.top = y + 'px';
            } else {
              el.style.display = 'none';
            }
          }
        });

        // ─── 挂载 DeckGL + 暗黑底图 ──────────────────────────────
        new deck.DeckGL({
          container: 'map-container',
          mapStyle: 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json',
          initialViewState: {
            longitude: 121.47,
            latitude: 31.23,
            zoom: 12.5,
            pitch: 45,
            bearing: -15
          },
          controller: {
            dragRotate: true,
            scrollZoom: true,
            dragPan: true
          },
          layers: [hexagonLayer]
        });

        // Tooltip
        const tooltip = document.createElement('div');
        tooltip.id = 'tooltip';
        tooltip.style.cssText = 'position:absolute;z-index:1000;pointer-events:none;'
          + 'background:rgba(0,0,0,0.85);color:#fff;padding:8px 14px;'
          + 'border-radius:6px;font-size:13px;display:none;font-family:"Microsoft YaHei",sans-serif;';
        document.body.appendChild(tooltip);
      });
  </script>
</body>
</html>
"""


# ─── GeoJSON 接口（地图用） ────────────────────────────────────
@app.get("/api/checkins-geojson")
async def get_checkins_geojson():
    """返回 GeoJSON FeatureCollection，坐标系 CGCS2000 / EPSG:4490"""
    if pool is None:
        return {"error": "数据库连接池未初始化"}

    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT id, platform, content, weight, post_time,
                   ST_AsGeoJSON(geom)::json AS geojson
            FROM social_checkins
            ORDER BY id
        """)

    features = []
    for row in rows:
        geom = row["geojson"]
        if isinstance(geom, str):
            geom = json.loads(geom)
        features.append({
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "id": row["id"],
                "platform": row["platform"],
                "content": row["content"],
                "weight": row["weight"],
                "post_time": row["post_time"].isoformat() if row["post_time"] else None,
            }
        })

    return {"type": "FeatureCollection", "features": features}


# ─── 健康检查（可选） ────────────────────────────────────────
@app.get("/api/health")
async def health():
    """简单的健康检查端点"""
    return {"status": "ok", "service": "night-economy-gis"}

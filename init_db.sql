-- 创建社交媒体打卡记录表（采用国内 CGCS2000 坐标系，SRID 为 4490）
CREATE TABLE social_checkins (
    id SERIAL PRIMARY KEY,
    platform VARCHAR(50),                -- 数据来源
    content TEXT,                        -- 打卡评论文本
    weight INT DEFAULT 1,                -- 热度/消费权重
    post_time TIMESTAMPTZ,               -- 带时区的时间戳，防止时区错乱
    geom GEOMETRY(Point, 4490)           -- 核心空间字段：CGCS2000点几何体
);

-- 为空间字段建立 GiST 索引，保障海量空间热力数据的查询性能
CREATE INDEX idx_checkins_geom ON social_checkins USING GIST(geom);

-- 插入一条位于上海市中心（121.47, 31.23）的测试数据进行 PoC 验证
INSERT INTO social_checkins (platform, content, weight, post_time, geom)
VALUES (
    'mock_data',
    '这家深夜烧烤太有烟火气了！',
    8,
    '2023-10-25 23:30:00+08',
    ST_GeomFromText('POINT(121.47 31.23)', 4490)
);


-- ============================================================
-- 夜间消费场所表（CGCS2000 坐标系，SRID 4490）
-- ============================================================
CREATE TABLE night_venues (
    id SERIAL PRIMARY KEY,
    name        VARCHAR(200) NOT NULL,          -- 场所名称
    category    VARCHAR(50),                     -- 类型：烧烤/酒吧/KTV/夜市/深夜食堂…
    address     TEXT,                            -- 地址描述
    geom        GEOMETRY(Point, 4490),           -- CGCS2000 空间坐标
    open_time   TIME,                            -- 营业起始时间
    close_time  TIME,                            -- 营业结束时间
    avg_price   INT,                             -- 人均消费（元）
    rating      DECIMAL(2,1) DEFAULT 0,          -- 评分 1.0~5.0
    created_at  TIMESTAMPTZ DEFAULT NOW()        -- 录入时间
);

-- 空间索引
CREATE INDEX idx_venues_geom ON night_venues USING GIST(geom);

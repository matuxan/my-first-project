import math
import time
from mcpi.minecraft import Minecraft

mc = Minecraft.create()
mc.postToChat("Турбо-режим TNT запущен!")

# Радиус области сканирования вокруг игрока (12 блоков во все стороны)
RADIUS = 12
last_block = None

while True:
    # 1. Получаем позицию и углы
    pos = mc.player.getPos()
    yaw = mc.player.getRotation()
    pitch = mc.player.getPitch()

    yaw_rad = math.radians(yaw)
    pitch_rad = math.radians(pitch)

    dx = -math.sin(yaw_rad) * math.cos(pitch_rad)
    dy = -math.sin(pitch_rad)
    dz = math.cos(yaw_rad) * math.cos(pitch_rad)

    eye_x, eye_y, eye_z = pos.x, pos.y + 1.62, pos.z
    px, py, pz = math.floor(eye_x), math.floor(eye_y), math.floor(eye_z)

    # 2. Забираем СРАЗУ ВСЕ блоки в радиусе 12 блоков одним мгновенным запросом
    min_x, max_x = px - RADIUS, px + RADIUS
    min_y, max_y = py - RADIUS, py + RADIUS
    min_z, max_z = pz - RADIUS, pz + RADIUS
    size = RADIUS * 2 + 1

    # getBlocks возвращает плоский список всех ID (порядок: Y -> X -> Z)
    blocks = list(mc.getBlocks(min_x, min_y, min_z, max_x, max_y, max_z))

    # 3. Ищем блок по лучу прямо в памяти Python (за 0.0001 секунды!)
    for step in range(2, RADIUS * 2):
        dist = step * 0.5
        bx = math.floor(eye_x + dx * dist)
        by = math.floor(eye_y + dy * dist)
        bz = math.floor(eye_z + dz * dist)

        if not (min_x <= bx <= max_x and min_y <= by <= max_y and min_z <= bz <= max_z):
            break

        if (bx, by, bz) == last_block:
            break

        # Вычисляем индекс блока в массиве blocks
        idx = (by - min_y) * size * size + (bx - min_x) * size + (bz - min_z)
        if blocks[idx] != 0:
            # Мгновенно убираем блок и спавним активный TNT
            mc.setBlock(bx, by, bz, 0)
            mc.spawnEntity(bx + 0.5, by, bz + 0.5, 20)
            last_block = (bx, by, bz)
            break

    time.sleep(0.03)

# 小猫走路 / 松树遮挡 生成脚本（WIP，未上线）

分支 `claude/cat-walk-wip`，基于 master 02776ca（sw v16）。合并前要 rebase 到最新 master、sw.js 升到线上 +1。

线上 index.html 里的产物：
- `cat-w0`…`cat-w11`：十二帧走路，webp，`height:107px`。停下显示原画 `cat-idle`，坐下用 `cat-sit`（都没改）。
- `CAT_STRIDE = 36`（实测着地爪不打滑），`CAT_SPEED = 85`。
- `occ-pine`（右下松，按笔墨抠出，left 360 top 870 360×440）与新增 `occ-pineL`（左下松，left 0 top 850 270×250）；`OCCLUDER_BASE_Y` pine 1190、pineL 1090（Serena 2026-12-03 要求猫能走到松后）。

## 重新生成（在本目录运行；需要 numpy、pillow、opencv-python-headless、scipy）
1. `python3 extract.py` → old-cat-wa.png、old-cat-idle.png、old-cat-sit.png、bg.png
2. `python3 split.py <FrolicForge 走路条.png>` → f00–f11.png。素材来自 FrolicForge「Cat Animation High-Res」，Serena 提供。许可可商用可改，但不得转卖或单独分发，所以原条不进仓库。私有副本在 project files 的 xiuxinjie/cat-walk-wip/。
3. `python3 tex.py` → furtex.png（原画身上毛色贴图）
4. `python3 hires2.py` → t00–t11.png（756×552）。这是最新版：圆胖身形、原画头与铃铛、身上贴原画毛色、腿贴原画白毛、细墨线。依赖 hires.py、deco.py（headoff）、tailmask.py、recolor.py。
5. 注入：每帧缩到 2/3（504×368），存成 webp（q88，alpha 90），替换 `id="cat-wN"` 的 data URI。
6. `python3 pines.py` → occ-pine.png、occ-pineL.png；存成 webp（q90，alpha 95）后替换或新增对应 img。

`hybrid.py` 和 `hybrid2.py` 是被否掉的第四版（原画身子接重画腿，Serena 说身腿分家），留作参考。

## 检查（本地 `python3 -m http.server 8766` 于仓库根）
- `rec2.js` / `rec3.js`：录走路、松树遮挡小样。
- `slide.js`：记录逐帧位置，用来算着地爪是否打滑。
- `spots2.js`：所有热点左右朝向，390×844 与 375×667。

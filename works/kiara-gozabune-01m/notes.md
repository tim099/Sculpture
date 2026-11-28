# 日本海御座船（高松藩飛龍丸原型） — 建造筆記（0.1 m／格）

TASK-1414（《Blocksail》東亞造船第二批⑤）。
時代與角色定位：1669 年高松藩建造之藩主御座船「飛龍丸」原型（用於 1666 劇本時作「無名海御座船」代表型）；參勤交代與瀨戶內海公用高級座船，關船系 500 石級平底海船殼，配二層屋形（含御座の間）、單桅大和方帆與兩舷多對大櫓。

## 一、座標、比例與作品拆法（步驟 2）

- **比例尺**：`meters_per_voxel = 0.1`（1 格 = 0.1 m；船殼 `kiara-gozabune-01m`、主組裝件 `kiara-gozabune-01m-assembly` 及全部船體子作品一律顯式設為 `0.1`；細部通用元件如櫓採用 `0.05` 並在引用時顯式給 `scale`）。
- **軸向與框架**：
  - X 軸：船長（船頭朝 `+X`，`x = 0..299`）；主船殼擬跨 `x = 24..273`（LOA ≈ 25.0 m，落於規格 20–27 m 區間）。
  - Y 軸：船寬（中線 `yc = 75`，`y < 75` 為左舷 P、`y > 75` 為右舷 S；框寬 `151` 格，鏡像 `y <-> 150 - y`）。
  - Z 軸：高度（`z = 0` 為平底「瓦（kawara）」底面；設計水線 `DWL z = 12`，即 1.20 m 吃水）。
- **作品清單與框**：
  - `kiara-gozabune-01m`（任務委託作品／船殼，`300×151×90`，`tags=sub`，`meters_per_voxel=0.1`）：關船系平底起翹船殼、高翹水押（miyoshi）、外張棚板與朱漆黑金塗裝、兩舷垣立（kakitatsu）護板與登船舷門缺口、櫓床（rodoko）外伸基座、敞開艫部（tomo）供艫舵貫穿。
  - `kiara-gozabune-01m-assembly`（主作品，`parent_work=kiara-gozabune-01m`，無 `sub`，`300×151×210`，`meters_per_voxel=0.1`）：組裝船殼、三層甲板與樓梯、裝飾模型、單桅與帆桁模型、索具帆旗、船上物件、舵與錨、兩舷櫓列。
  - 預定子作品（全部 `tags=sub`, `parent_work=kiara-gozabune-01m`）：
    - `kiara-gozabune-01m-deck-hold`（下層貨艙／壓艙鋪板 `level=0`）
    - `kiara-gozabune-01m-deck-main`（主甲板＋兩舷櫓床走道＋下層屋形隨從室與通廊 `level=1`）
    - `kiara-gozabune-01m-deck-upper`（二層御座の間屋形＋迴廊＋入母屋屋頂 `level=2`）
    - `kiara-gozabune-01m-ladders`（`hold-ladder` 與 `upper-ladder`，接通碼頭登船口 → 主甲板 → 御座の間）
    - `kiara-gozabune-01m-mast`（單根和船帆柱，立於屋形前方）
    - `kiara-gozabune-01m-rudder`（大型和船艫舵＋舵棒）
    - 外觀與窗玻璃子作品（`deco=1` 裝飾／`material=glass` 障子窗格，視步驟 6 定案）

## 二、既有 `sub=components` 盤點與複用決策（步驟 2）

經 `senate cmd sculpture --arg op=work --arg sub=components` 掃描全庫 466 件被引用元件並搭配單體結構檢視，決策如下：
- **帆桁（步驟 7）**：`sirius-bezaisen-01m-yard`（0.1 m／格，`4×110×6`，`pivot=1,54,2`，`ear-p=1,8,2`，`ear-s=1,100,2`，`meta yard`）。與 TASK-1414 要求「沿用弁才船的和船用桅件」吻合，步驟 7 將作為外部模型掛載並依本船 18 反方帆比例適度縮放。
- **櫓（步驟 13）**：TASK-1413（小早）尚在 `todo` 未動工，故無小早櫓可接。既有目錄中同屬東亞長櫓者為 `kotoko-ganzengchuan-01m-oar`（5.7 m、2 人搖、0.05 m／格，`pivot=5,30,49`, `blade=5,117,3`, `seat=5,12,26`）。步驟 13 將優先實測該元件於本船櫓床（`z≈24`）至水線（`z=12`）與船員站位之幾何相容性；若入水角或支點位置無法無碰撞貼合，則新造可共用的 `kiara-gozabune-01m-oar`（0.05 m／格、`tags=sub`）供後續 `TASK-1413` 沿用。
- **錨（步驟 11）**：`kotoko-fusta-01m-anchor-grapnel`（四爪鐵錨 `grapnel`，0.05 m／格，`meta anchor:bower`）與江戶和船四爪鐵「碇（ikari）」形態相符，將按比例縮放並標記 `material=iron, render=voxel` 掛於船首。
- **甲板物件與燈具（步驟 10）**：沿用 `meadow-monitor-01m-hatch`（艙蓋）、`gura-pinas-01m-door`（艙門）、`summit-rocher-01m-crate`／`summit-rocher-01m-barrel`（貨艙物資）、`pinnacle-tekpai-01m-bitt` 或 `kiara-tunis-sandal-01m-bitt`（繫纜柱）、`gura-tridente-01m-lantern`（船尾／御座燈籠，`kind=light, light=amber`）。
- **專屬自製件（不複用）**：和船艫舵＋舵棒、兩層御座屋形與障子玻璃窗、水押金箔飾／幔幕／藩紋名牌（依 `Ship_Setup §2.1` 個性裝飾每艘自製）。

## 三、新圖紙與線型驗證（步驟 3）

- **史料檔案**：`references/research_hiryumaru_2026-11-28.md`、`design/plan.json`、`design/lines.py`、`design/draft_lines.py`。
- **主尺度（0.1 m／格）**：
  - `LOA = 250` 格（**25.0 m**，`x = 28..277`，含前伸高翹水押 *miyoshi* 至 `x=277, z=49`）。
  - `Hull Beam = 63` 格（**6.3 m**，`y = 44..106`，中線 `y=75`）；含外伸櫓床／垣立 `Beam = 71` 格（**7.1 m**）。
  - `LWL = 226` 格（`22.6 m`），`BWL = 53` 格（`5.3 m`），`DWL = z=13`（吃水 `1.30 m`）。
  - 舯部：`x=140`，`sheer_z = 27`（2.7 m），`half_beam_at_sheer = 31.6`。
- **水靜力與對帳指標**：
  - `cells = 27,944`（色彩分佈：`32` 黑漆 1,881、`68` 水下深焦油木 5,512、`140` 杉檜外板 6,493、`164` 朱漆 1,648、`177` 內板 11,751、`208` 金箔飾帶 659）。
  - `components = 1`、`cavities = 0`、`mirror_diff = 0`。
  - `displacement_t = 92.33 t`（`hull_mass_t = 16.21 t`，扣除船殼後可用淨載＋上構＋人員餘裕 `free_payload_t = 76.12 t`）。
- **可重現與反向對照**：
  - 連跑兩次 `draft_lines.py` 之 `design/masks/hull/hull.vox.txt` SHA-256 逐位元組一致：`A8CA4F3460FC582F7C9DE0F49FC242B2BB1F0578C0AB3893D2111CA77A83E09F`。
  - 負對照 `--probe=half_beam=+3,x_fwd=-10`：`hull_beam_cells` 由 `63 → 69`、`loa_cells` 由 `250 → 228`（`bow_tip_x 277 → 255`）、`lwl_cells 226 → 217`、`cells 27,944 → 25,471`。
  - 目視檢查 `design/sheet01_lines_v1.png`：側視平底瓦板、前伸水押、十處外伸櫓床缺口、登船口、敞開艫部與三站剖面皆清晰無破格。

## 四、船殼落格、塗裝與雙帳驗收（步驟 4）

- **落格執行**：`design/tools/stamp_lists.py kiara-gozabune-01m 0 design/masks/hull/hull.vox.txt` → `cells=27944 exit=0 placed=27944`（實落一次命中），已打標記 `hull`（`2026-11-28/221406_484_2db02a.json`），並以 `船殼` 關聯掛入 `kiara-gozabune-01m-assembly` `@0,0,0`（`kind=ship, waterline_z=13`）。
- **獨立結果帳 (`design/tools/check_hull.py`)**：
  - `shift=0`: `list=27944, work=27944, missing=0, extra=0, color_diff=0, components=1, cavities=0, mirror_diff=0, mirror_color_diff=0`。
  - 負對照 `--shift=3`：`missing=20492, extra=20492, color_diff=5412`。
- **CLI `stats` 獨立複核 (`structure=1 mirror=y:75`)**：
  - `total_voxels=27944, components=1, largest_component=27944, cavities=0, mirror_missing_low=0, mirror_missing_high=0, mirror_color_diff=0`。
- **目視檢查（`design/overlays/stage1_hull_{3quarter,side,section}.png`）**：三視圖及剖面確認空心船殼厚 1 格無封閉空腔、艫敞口與兩舷 10 處櫓缺口及登船口位置準確。

## 五、甲板、二層屋形與雙梯道（步驟 5）

- **子作品與關聯**（全數 `tags=sub, meters_per_voxel=0.1`）：
  - `kiara-gozabune-01m-deck-hold`（`6,063` 格，`甲板-hold`：`kind=deck, deck=hold, level=0, name="下層貨艙", floor="54:6,206:6", thick=2`）。
  - `kiara-gozabune-01m-deck-main`（`15,379` 格，`甲板-main`：`kind=deck, deck=main, level=1, name="主甲板與櫓床", floor="32:27,256:27", thick=2`），含主甲板、兩舷外伸櫓床走道、一層屋形壁體（前後門及兩側櫓床門）、疊蓆艙位與貨艙梯井／桅孔。
  - `kiara-gozabune-01m-deck-upper`（`16,465` 格，`甲板-upper`：`kind=deck, deck=upper, level=2, name="二層御座の間", floor="60:49,146:49", thick=2`），含二層迴廊欄干、御座の間疊蓆室、前後與側廊道及 6 連通入母屋式大屋頂（大棟金飾高至 `z=78`；補齊階梯瓦內襯後組裝件達 `components=1, cavities=0`）。
  - `kiara-gozabune-01m-ladders`（`602` 格，`梯子`：`kind=ladders, hold-ladder.decks="hold,main", upper-ladder.decks="main,upper"`），登記 8 個固定點：
    - `hold-ladder`：`foot=(174,75,6)`, `lo=(172,75,7)`, `hi=(152,75,27)`, `head=(150,75,27)`
    - `upper-ladder`：`foot=(112,75,27)`, `lo=(114,75,28)`, `hi=(135,75,49)`, `head=(137,75,49)`
- **對帳與連通驗證（`design/draft_decks.py` → `verify_decks.json`）**：
  - 全部與船殼／甲板間之格重疊均為 **0**；合併後 3D 封閉空腔 = **0**。
  - 雙向步行有向圖（頭上 1.2 m 全空、上 ≤ 6／下 ≤ 8）：從登船口主甲板 `(156,49,27)` 至下層貨艙、一層屋形、二層御座の間、二層前陽台全數可達且可返（`trapped_cells_from_gangway = 0`）。
  - 反向對照（移除 `upper-ladder`）：`gangway_to_upper_goza` 與 `gangway_to_upper_verandah` 即刻轉為 `false`。

## 六、外觀裝飾與障子窗玻璃（步驟 6）

- **障子窗玻璃（`kiara-gozabune-01m-glass`，`1,312` 格）**：
  - 精確嵌入一層與二層屋形窗洞（1 格厚、6 連通成片、後方為中空室內空間），以關聯 `障子窗玻璃` `@0,0,0` 掛入組裝件並僅標 `material=glass`（不標 `render` 與 `deco`）。
- **可隱藏御座裝飾（`deco=1` 外部模型，共 4 種 13 個實例，`644` 格）**：
  - `kiara-gozabune-01m-crest`（`75` 格，高松藩紋黑漆金邊牌匾 ×2：上屋前後門楣）
  - `kiara-gozabune-01m-ridge-finial`（`67` 格，入母屋大棟金龍鬼瓦冠 ×2）
  - `kiara-gozabune-01m-miyoshi-cap`（`24` 格，船首水押金箔冠 ×1）
  - `kiara-gozabune-01m-manmaku`（`42` 格，古代紫白條幔幕 ×8：懸於二層屋簷兩側，避開門窗、登船口與櫓口）
- **對帳與反向對照（`design/draft_deco.py` → `verify_deco.json`）**：
  - `glass_hits = 0`、`deco_hits = 0`；`work sub=models`：`models_drawn = 13, models_broken = 0`。
  - 負對照 `shift_in = 2`（裝飾內移 2 格）：`deco_hits` 由 `0` 跳升至 `59`。

## 七、單根帆柱與沿用帆桁（步驟 7）

- **子作品與關聯**：
  - `kiara-gozabune-01m-mast`（`1,469` 格，`300×151×210`, `tags=sub`, `meters_per_voxel=0.1`）：設於屋形與貨艙梯井前方 `x=182, y=75`，踩貨艙地板 `z=6` 上升至桅頂金帽 `z=192`（桅高出主甲板 `16.5 m`），頂端設和船滑車頭 *semi*，登記固定點 `heel`, `halyard`, `head`, `truck`。以關聯 `main` `@0,0,0` 掛入組裝件，標記 `kind=mast, mast=main`。
- **沿用帆桁模型**：
  - 直接引用 `sirius-bezaisen-01m-yard`（`0.1 m/格`）作為外部模型 `yard` 掛於 `kiara-gozabune-01m-mast`（`at=186,75,180`, `pivot=1,54,2`, `scale=1.15`, `rotate=0,0,0`；桁長約 `11.4 m`），meta 標 `kind=yard, mast=main, yard=course, sail=course, pivot_anchor=pivot, turn_axis=z, rotate_z_deg=0`（不標 `boom`）。
- **對帳與反向對照（`design/draft_masts.py` → `verify_masts.json`）**：
  - `overlap_ship = 0`；帆桁繞 Z 軸 ±40° 轉風掃掠 `yard_swing_hits = 0`（遠離屋形屋頂且於正橫前後無穿桅）。
  - 負對照 `mast_dx = +3`：`overlap_ship` 由 `0` 跳升為 `9`（撞擊主甲板桅孔邊緣）。

## 八、索具、單面大和方帆與旗幟（步驟 8）

- **船尾旗桿（`kiara-gozabune-01m-flagstaff`）**：`35` 格，立於艫右舷 `x=32, y=84, z=28..62`（避開中線艫舵棒空間），關聯 `旗桿` `@0,0,0`。
- **帆與旗（`work sub=sail` + `meta`）**：
  - `main-course`（18 反豎縫大和方帆，`124.85 m²`，`design/textures/sail_gozabune.png` 附高松藩黑圓紋船印）：上緣綁 `model:main/yard/ear-p` 與 `ear-s`，下兩角 `clew-s/p` `free`，`fullness=1.05`，`meta={"kind":"sail","mast":"main","sail":"course","set":1}`。
  - `pennant`（桅頂吹流長旗，`design/textures/pennant.png`）：`meta={"kind":"flag","flag":"pennant","mast":"main","nation":"none"}`。
  - `ensign`（船尾日之丸國旗，`design/textures/ensign.png`）：`meta={"kind":"flag","flag":"ensign","nation":"japan"}`。
- **帆裝三段張帆表（`Ship_Rigging §9.1`）**：
  - `0`（全收）：無（全收帆布）
  - `1`（收帆）：`main-course`（單帆明確設 `set=1`）
  - `2`（戰鬥帆）：`main-course`
  - `3`（滿帆）：`main-course`
- **繩索（`15` 條）**：前支索 `forestay`、兩舷後支索 `backstay-p/s`、四條靜索 `shroud-p1/p2/s1/s2`、昇降索 `main.halyard`＋`halyard-fall`、雙帆腳索 `sheet-p/s`、雙前帆腳索 `tack-p/s`、雙轉桁索 `brace-p/s`。
- **對帳與風場檢查**：
  - 靜態最小淨空 `36.0` 格（`3.6 m` 高出前甲板與屋頂），`sail_static_occ_hits = 0`；負對照 `clew_z=-40` 淨空跌為 `-4.0` 格。
  - 設預設風 `wind=4.5,-1.5,0`，`ropecheck`：`ropes = 15, ends_ok = 30, loose = 0, ok = true`。

## 九、甲板物件、貨位、繫纜木樁與夜燈（步驟 10）

- **全數引用目錄通用元件（`22` 件實例，`models_broken = 0`）**：
  - 貨艙物資（`kiara-gozabune-01m-deck-hold`，`deco=1`）：`summit-rocher-01m-crate` ×6、`summit-rocher-01m-barrel` ×4（`scale=0.5`，對稱擺放於 `x=76..126` 留出中央與梯道淨空）。
  - 一層屋形備品（`kiara-gozabune-01m-deck-main`，`deco=1`）：`summit-rocher-01m-crate` ×4（分置兩側翼避開中央御座通廊）。
  - 繫纜木樁（`kiara-gozabune-01m-deck-main`，`deco=1`）：`pinnacle-tekpai-01m-bitt` ×4（`scale=1.0`，艏艫各一對）。
  - 停泊與御座夜燈（`kiara-gozabune-01m-deck-main`／`upper`，**不標 `deco`**）：`gura-tridente-01m-lantern` ×4（`scale=0.25`，`kind=light, light=amber`）。
- **對帳與反向對照（`design/draft_fittings.py` → `verify_fittings.json`）**：
  - `occ_sample_hits = 0`、`unsupported = 0`、`pair_overlaps = 0`；負對照 `shift_out=8` 碰撞與懸空同步告警。

## 十、舵與四爪鐵碇（步驟 11）

- **和船艫舵（`kiara-gozabune-01m-rudder`，`344` 格，`tags=sub`, `meters_per_voxel=0.1`）**：
  - 大型垂直艫舵葉（`x=12..26, z=2..22`，底切齊 `z=2` 高於船底瓦板確保淺灣淨空）、舵立柱（`z=2..36`，登記 `stock-top` `@27,75,30`）與延伸至艫甲板之長舵棒 *kajibo*（`x=27..48, z=34`）。
  - 以外部模型 `舵` 掛入組裝件（`hinge=(26.5,75.5,2.0)`, `max_deg=35`, `turn_axis=hinge`, `spin=rudder`, `spin_k=35`, `spin_min=-35`, `spin_max=35`, `spin_lag=0.3`）。
  - ±35° 舵掃掠碰撞：`rudder_sweep_35deg_hits = 0`；負對照 `rudder_dx=4` 跳升為 `195` 處撞擊。
- **四爪鐵碇（沿用 `kotoko-fusta-01m-anchor-grapnel`，`0.05 m/格`, `scale=0.5`）**：
  - 掛於右舷艏 `at=238.5,90.0,31.0`（`pivot=9.5,9.5,23.5`, `rotate=0,0,45`），錨冠底 `z=19.0` 高於設計水線 `DWL=13` 計 `0.6 m`；登記 `船殼/hawse-S` `@238,85,29`，meta 標 `kind=anchor, anchor=bower, hawse="238,85,29", material=iron, render=voxel`。
  - `anchor_hits = 0`；負對照 `anchor_in=3` 跳升為 `122` 處穿入船首殼。

## 十一、兩舷和船櫓列與材質標記（步驟 13）

- **既有元件評估與新造決定**：
  - `TASK-1413`（小早）尚在 `todo` 未動工；比對 `kotoko-ganzengchuan-01m-oar`（`0.05 m/格`, `pivot=5,30,49`, `seat=5,12,26`）於 `scale=0.5` 時，`seat` 落於 `pivot` 下方 `11.5` 格（即 `z=20.5`，低於本船櫓床走道 `z=27` 達 `6.5` 格），故新造可共用的立式長櫓通用元件 `kiara-gozabune-01m-oar`（`0.05 m/格`, `202` 格, `tags=sub`, 預設 `render=pole`，可供後續小早 `TASK-1413` 沿用）。
- **兩舷 20 支大櫓（每舷 10 支，`oar-S1..S10`、`oar-P1..P10`）**：
  - 掛於 `kiara-gozabune-01m`（`oar_xs = [62, 71, 80, 89, 98, 107, 116, 125, 134, 143]`，`z=32.0`, `scale=0.5`, 左舷 `mirror=y`），`meta={"kind":"oar","rowers":1,"side":"S|P","stroke_deg":28,"dip_deg":12}`。
  - 靜態碰撞 `static_hits = 0`、全划槳掃掠（±28° × 0..12°）`sweep_hits = 0`、`bad_seats = 0`、槳葉入水深 `blade_tip_z = 13.0`（精準貼齊設計水線 `DWL=13`）。
  - 負對照 `oar_drop=4`：下移 4 格立刻觸發 `static_hits` 與 `sweep_hits` 大幅告警。
- **材質標記**：船殼／甲板／屋形／桅／舵／櫓保持木質預設（遊戲設定 `pine`）；`障子窗玻璃` 標 `material=glass`；`錨-S` 標 `material=iron, render=voxel`；`kiara-gozabune-01m-oar` 設預設 `render=pole`。


## 十二、給遊戲的 meta、匯入、交船與試航驗證（步驟 14–15／試航）

- **艫槽水密修正（2026-11-28）**：
  - `shipcheck` 初次量測測得艫部舵口開孔（`draft_lines.py` 原切至 `z=21`）在 `+0.80 m` 越過主甲板尾緣 `z=26` 下緣滲入；將 `draft_lines.py` 艫槽開口收緊為 `z=31..SZ`（維持舵葉／舵柱與舵棒 ±35° `rudder_sweep_35deg_hits=0` 淨空），重生成並補印 `kiara-gozabune-01m`（`27,999` 格、`missing=0, extra=0, color_diff=0, components=1, cavities=0`），船殼與主甲板重疊 `0`，組裝總體積 `69,324` 格（`link_overlap=0`）。
- **雕刻端匯出與繩端核對（步驟 14）**：
  - `ropecheck`：`ropes=15, ends_ok=30`；Blockside `ropebind --id gozabune`：格子 `24` 端、母繩 `4` 端、帆桁 `2` 端（外框猜測 `0` 端）。
  - Sculpture 匯出：`D:/Unity/Valhalla/Sculpture/exports/gozabune.vxk`（`69,324` 格、18 色、非空 `16³` 區塊 `222`、checksum `722556377`、SHA-256 `6F19A1F62F58EDBED52F2A1E00E05995FC1F8E18A5339B19D71C2E64CD511FAA`）。
- **Blockside 隔離 worktree 匯入與檢查（`D:/Unity/Blocksail/external/.wt-kiara-gozabune` 分支 `kiara/gozabune-1414`）**：
  - 快取 `_cache/gozabune.vxk`（經 `ropebind` 寫入綁定檔頭後 SHA-256 `D89F9895679CDD17A61F27635A3537561B08C294CB1AF0FB19D90E26033C156F`）、成品分片 `ships/ship-gozabune.js` SHA-256：`76BBC12D718946EFAC3E44D84FE4F4899F9582B51541FD09AC96A31C44532C33`。
  - 設定檔 `src/config/ships/gozabune.json`：`role="merchant"`, `cargoT=25`, `material="pine"`, `cfg={"base":4.5,"agile":2.6,"upwind":2.0,"pump":1.6}`, `geo={"spar":[26,35],"marines":[45,70],"marineY":16,"qx":145,"center":32,"aim":28,"aimZ":[8,180],"deckAim":[25,49],"rigAim":[50,180]}`, `crew=34`（含 20 名槳手＋軍官 2＋舵手 1＋水手 8＋木匠 1＋帆匠 1＋航海士 1）, `floodRim=[[156.5,46.5,28],[156.5,103.5,28],[210.5,57.5,30],[210.5,92.5,30]]`, `gangway=[[156.5,31.5,30.5],[156.5,118.5,30.5]]`。
  - **結構高度對照**（基準 `waterline_z=13` ＝ `1.30 m`）：貨艙走路面 `z=6`（`-0.70 m`）、主甲板與櫓床 `z=27`（`+1.40 m`）、二層御座之間與外廊 `z=49`（`+3.60 m`）、上層大棟終飾頂 `z=80`（`+6.70 m`）、主帆桁 `z=180`（`+16.70 m`）、主桅頂 `z=192`（`+17.90 m`）、水押尖端 `x=277`（總長 `25.0 m`／水線長 `22.7 m`）。
  - `disp --id gozabune`：空載 `37.3 t`（浮高 `+0.69 m`）、標準 `67 t`、滿載 `92 t`、壓艙空間 `55.1 t`、可換載重 `25 t`（`27%`，固定壓艙 `29 t`）、頂層甲板 `+3.60 m`、最深線 `+3.90 m`（`363.3 t`）、每 cm 吃水 `0.86 t`。
  - `shipcheck --id gozabune`：**`✗ 0　⚠ 0`**（34 船員、30 模型、31 裝飾、20/20 槳、15 繩、3 帆＋1 陣營旗、1 主桅、3 層甲板、2 座梯子、右舷單錨；超載極限 `+1.40 m`／`+137 t` 由露天甲板舷牆頂入水；穿模報 0、浮空 0、開場就摔 0）。
  - `ladcheck --id gozabune`：**`✗ 0　⚠ 0`**（2 座梯子 `hold-ladder` 與 `upper-ladder` 皆 `✓`；`h0` 59.8 m²、`h1` 100.8 m²、`h2` 32.6 m² 全通無孤島）。
  - `ancbake`（`77` 筆）、`showlod`（`78×41×56` 塊、留 `3,463` 塊、貼圖 `38 KB`）、`thumbs`（`gozabune` 1/1 擷取並目視檢查 `thumb_gozabune.png`）、`layers`、`srccheck`（指紋 `cbac57b2481f9538`）、`verify`（2,201 份網格逐三角形一致）全數通過。
- **瀏覽器實機模擬與試航驗證（步驟 15／試航：`design/tools/verify_gozabune_sim.py` @ `?debug=1&prefs=0`）**：
  - 出生靜態檢查：`lostModels(0) = []`、`ropes(0) = []`、`sailDev` 3 面正常、20 支長櫓全數到崗。
  - **純櫓／帆裝切段**：手動切至 `全收 0%` 純櫓全速 `8.16 kn`（`sim_stage0_furled_oars.png`）；升滿帆側順風 `55°` 推進 `10.28 kn`（實航側順風可達 `14.9–16.0 kn`，`sim_stage3_fullsail.png`）。
  - **操舵與差動轉向**：左滿舵轉 `+129.88°`（`yawDeg=+26.76°/s`, 兩舷推力比 `[-0.5, 1]`）、右滿舵轉 `-75.82°`（`yawDeg=-26.96°/s`, `[1, -0.5]`）。
  - **拋錨／起錨**：右舷單錨拋下由 `11.97 kn` 煞停至 `2.26 kn`（放鏈 `36.8`, 觸底 `-20.0`），起錨後恢復推進至 `7.55 kn`。
  - **超載與國旗切換**：`__game.leak(0, 0)` 平正吃水 `+1.40 m`（`+137 t`）自露天甲板舷牆頂溢流、沉沒線 `278 t`，`10°` 橫傾 `+1.0 m`（`+95 t`）；`__game.nation(0, 'spain')` 切換成功（`ok=true`, `variants=['spain']`, `own={'2':'japan'}`）。
  - **第一人稱動線與夜間燈火**：登船口 `(156, 48, 27)`、`navGangway.reach=true`、二層御座之間 `(138, 75, 49)`、`navUpper.reach=true`、外廊 `(120, 56, 49)`（`sim_fps_goza.png`）及貨艙 `(174, 75, 6)`、`navHold.reach=true` 全段可走通；`?tod=22&shiplamps=tod` 夜間 `36/36` 窗格與四盞提燈亮起（`sim_night_lamps.png`）。
- **和式紙燈籠改裝與復測（2026-11-28 晚間，Tim 追加要求）**：
  - 新造專用子元件 `kiara-gozabune-01m-lantern`（`17×17×36`, `0.05 m/格`, `tags=sub`, `2,449` 格, `components=1, cavities=0`, `kind=light, light=amber, light_color=#ffb85c`，固定點 `base=(8,8,0)`, `wick=(8,8,18)`, `bail=(8,8,35)`）：黑漆交叉底座配金釘、朱紅四柱木框、八角米黃和紙燈籠筒附深色橫骨與琥珀內芯、藍灰瓦葺小屋根配白灰懸魚、黃銅提環，視覺對齊高松藩御座船屋形色系（`design/draft_lantern.py`、`overlays/lantern_japanese.png`）。
  - `design/draft_fittings.py` 將 `艉燈-P/S`（`light-1/2`）與 `廊燈-P/S`（`light-3/4`）改掛 `kiara-gozabune-01m-lantern`：`occ_sample_hits = 0`、`unsupported = 0`、`pair_overlaps = 0`（`overlays/stage9_lanterns_3quarter.png`）。
  - 重匯 `D:/Unity/Valhalla/Sculpture/exports/gozabune.vxk`（`69,324` 格，SHA-256 `F7254BF151210D025B85A495B63D4CE5E25EB36A0FBFD264F47FD088E95552A`），於 `D:/Unity/Blocksail/external/Blockside` `dev` 分支更新 `_cache/gozabune.vxk`（SHA-256 `AA6A177B4513E13DFEA52DCA707C6ED8C114BBB288D690345BC07C8E7C776C85`）與 `ships/ship-gozabune.js`（SHA-256 `053668A84A8DDF1E86C75673FCFE7523FC1EF87F525A4F3A6FF9028128EAE215`）。
  - 全套檢查再驗：`build --ship gozabune`、`ancbake`（`77` 筆）、`showlod`（`78×41×56` 塊、留 `3,463` 塊、貼圖 `37 KB`）、`shipcheck`（**`✗ 0 ⚠ 0`**）、`ladcheck`（**`2 座，✗ 0、⚠ 0`**）、`srccheck`、`verify`（`2,201` 份網格逐三角形一致）、`check`（62 艘船）全數通過。
  - 實機復測（`verify_gozabune_sim.py`）：`lostModels=[]`、`ropesFloat=[]`、純櫓全收 `8.66 kn`、滿帆實測 `9.85 → 10.30 kn`（收尾 `10.10 kn`）、左／右滿舵轉向 `+117.91° / -79.46°`（`yawDeg=+27.274 / -25.931°/s`）、拋錨煞停 `12.59 → 2.19 kn` 並起錨復速至 `7.58 kn`、平正超載 `+1.40 m / 137 t`、切換 `spain` 正常、夜間 `36/36` 窗格與四盞和式紙燈籠發光正常。
- **一層屋形頂端前後縫隙延伸修補與程式檢查（2026-11-29）**：
  - 原 `draft_decks.py` 二層平台與欄杆僅鋪 `x=60..146`，較一層外牆 `x=56..148` 內縮（後退 `4` 格、前退 `2` 格），造成一層頂端 `z=47..48` 前後出現透天縫隙（`270` 柱空缺：`aft=180`、`front=90`；外周孔各 `98` 格；外天 6-連通滲入 `14,936` 格）。
  - 將 `draft_decks.py` 二層平台（`z=48`）、外周托樑（`z=47`）及黑漆朱柱欄杆（`z=49..51`）與 `build_decks.py` `甲板-upper` `floor` meta 延伸至 `x=56..148, y=53..97` 切齊一層外牆；新增程式化密閉檢查 `check_yakata_enclosure`（含垂直遮蓋、牆頂 `z44..48`/`z65..69` 接縫、以及封閉梯井後的 6-連通外天洪泛滲入檢查）並附舊框 `x=60..146` 反向對照：`enclosure_positive.ok=true`（`1f_ceiling_gaps_total=0`、`1f_top_sky_leak_cells=0`、`2f_roof_gaps_total=0`、`2f_top_sky_leak_cells=0`）、`enclosure_negative_old_x60_146.ok=false`。
  - 增量修補並驗證 `kiara-gozabune-01m-deck-upper`（`carve=452`, `stamp=804`, 回讀 `16,817/16,817`, `missing=0, extra=0, color_diff=0`），重匯 `exports/gozabune.vxk`（`69,676` 格，SHA-256 `A700C0E1B1BF241254C9D544D54D4312806A1070DE75B6BC7D08E83A54151F40`）。
  - `Blockside` `reimport --only` 更新 `VoxelKit/_cache/gozabune.vxk`（SHA-256 `5199EEA0A0ED673BC81225CE1EA3780466637E3DDE6E156804D0D422B3018C94`）與 `ships/ship-gozabune.js`（SHA-256 `EBA49E192B8ACE2228831EDB0F9233F46B074D61931006AE61E7801A1E355B61`）；`ropebind`、`ancbake`（`77` 筆）、`shipcheck`（**`✗ 0 ⚠ 0`**）、`showlod`（`3,486` 塊）、`ladcheck`（**`2 座，✗ 0、⚠ 0`**）、`srccheck`、`verify`（`2,201` 份網格）、`check`（62 艘船）全數通過。
  - 瀏覽器實機復測（`verify_gozabune_sim.py`）：`lostModels=[]`、`ropesFloat=[]`、純櫓全收 `8.09 kn`、滿帆 `9.66 → 10.26 kn`（收尾 `10.07 kn`）、左／右滿舵 `+129.83° / -75.85°`、拋錨煞停 `14.07 → 2.18 → 6.33 kn`、平正超載 `+1.40 m / 137 t`、切換 `spain` 正常、夜間 `36/36` 窗格與四盞和式紙燈籠發光正常。

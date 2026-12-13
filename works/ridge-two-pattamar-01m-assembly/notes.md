# Pattamar 帕塔馬爾沿岸商船

TASK-1519 · TASK-1513 印度洋 I02 · 印度西岸 · 中型沿岸貨運 · 船庫 pattamar

![右舷及三面帆](pattamar.png)

## 形制和年代

[《A History of the Maratha Navy and Merchantships》圖 33 和相鄰文字](https://sahitya.marathi.gov.in/ebooks/A%20HISTORY%20OF%20THE%20MARATHA%20NAVY%20AND%20MERCHANTSHIPS.pdf#page=208) 描寫的 Phatemar 船身低狹，首柱高尖，船尾常為方形，後傾艉柱掛一面大舵。參照書中的約 75 × 20 英呎、貨艙深約 7 英呎、龍骨約 40 英呎。圖 34–36 亦有不同帆裝。這次取雙桅貨運型。[英國圖書館西岸船圖說明](https://searcharchives.bl.uk/catalog/040-003851803) 另有一至三桅的記載。[孟買地方志](https://gazetteers.maharashtra.gov.in/cultural.maharashtra.gov.in/english/gazetteer/Bombay%20City/volume_1/Navigation.html) 記述雙桅加前伸斜桅、大帆兩面及前帆，船員約 10–17 人。

這些資料涵蓋不同年代和尺度。遊戲將這種後世資料較完整的形制前推至 1666 年。主尺度、帆桁長度與前傾方向參考史料，剖面站線、前傾角、舷弧、配色、索具走向、主甲板貨艙口與裝飾由設計決定。側面看兩桅皆向前傾，後帆赭黃、主帆麻白，水線上用靛青與象牙色帶，艉板嵌成對菱形。

## 圖紙與部件

- 每格 0.1 m，+X 向首，Y=70 中線。X=65–293，船體外包長 22.9 m，設計型寬 6.1 m，舷側飾條另計。水線 Z=23，最低龍骨 Z=1，航行吃水 2.2 m。Blockside 的 disp 表按 Z=0 原點列 2.30 m。遊戲水線長 18.2 m。全長含斜桅約 27.3 m。
- [設計表](../ridge-two-pattamar-01m/design/plan.json) 各行為 X、底高、半寬、舷緣高。甲板可站立高度為貨艙 17、主甲板 38，向首漸升至 43。貨口附活動格柵，另設通道及斜梯。船尾長舵柄與舵葉共一模型，轉軸沿艉柱，左右各 32°。
- 主桅由 (202,70,38) 至 (247,70,222)，後桅由 (126,70,38) 至 (153,70,148)。斜桅只掛前帆和支索，遊戲計兩根承桁桅。兩根斜桁各約 21.3 m、13.7 m。第一段開後帆，第二段加主帆，第三段再張前帆。桅頂無平台，無常駐桅頂員。
- 按船形新製船殼、底板、主甲板、梯、桅和舵。沿用 apex-one-tartane 的兩支斜桁和貨艙蓋，basecamp 的絞盤和雙錨、summit 的羅經櫃與木桶、pinnacle 的繫柱。來源、比例與固定點見 [組裝程式](../ridge-two-pattamar-01m/design/assemble.py)。

## 重驗

在 Senate 目錄執行，需要 Python、NumPy、SciPy 及 Senate CLI。readback 只匯出已建造的格子。其餘組裝步驟用於初建，勿重複套用於已登記 ID 的作品。

~~~powershell
$d = 'D:/Unity/Valhalla/Sculpture/works/ridge-two-pattamar-01m/design'
$out = New-Item -ItemType Directory -Force "$env:TEMP/pattamar-check"
python "$d/assemble.py" $out readback check
python "$d/design.py" $out
~~~

八份格子回讀缺、多、色差皆 0。固定結構 47,419 格，1 個連通元件，鏡像差、空腔、重疊、裁切為 0。另有可動舵及舵柄 1,452 格。反例刪一格、增一格、改一格色各抓到 1。含回讀的 plan.json 重產兩次 SHA-256 同為 FA4270F6F3B1C36C533387FBC6E195F02148C523289665E72AF3411EDB948B43。VXK checksum 78919760。135 條索具的 270 個端點全部有效，遊戲綁在母繩 207、實體格 61、帆桁 2。

## 遊戲設定與實測

- 空載約 33.2 t，設計排水量 68 t。試配 45 t 超過壓艙空間，改配 32 t，13 人。建造費 1400、維護費 1.4、港口限制與最低 6 人皆為遊戲設計。
- 自由選船可搜尋 Pattamar。建造限孟買、蘇拉特、果阿、卡利卡特，未加入全球自動選船。蘇拉特、果阿、卡利卡特三座起始小船廠准造，馬德拉斯不准造。孟買驗證可下錨。
- 航行核心無浪無洋流，來風 8 m/s，初始風舷角 120°，180 秒後收帆 0 節、半帆 4.54 節、滿帆 9.11 節。玩家版從選船換上實船，入鏡後圖鑑解鎖。開發版顯示 58 型，I02 已對應本船。

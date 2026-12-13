# 馬德拉斯接駁艇 Masula

TASK-1515 · 印度洋 I03 · 船庫 masula · 近世印度東岸，接駁漁業。

![組裝預覽](masula.png)

## 考證與取捨

[1673 年馬德拉斯上岸記述](https://www.rarebooksocietyofindia.org/book_archive/196174216674_10153066590016675.pdf#page=55) 記載十人划行，後兩人以槳控制方向。採用十槳，五對分列兩舷，無帆、無固定舵。[Powerhouse 收藏模型](https://collection.powerhouse.com.au/object/254322) 也有十槳，製作年代早於 1889 年，僅供形制比對。

[牛津研究圖 4 與說明](https://ora.ox.ac.uk/objects/uuid%3Ac5c4c8d7-8c8c-44b2-b4e7-c3f8532d6c84/files/dqn59q4587#page=92) 提供平底、外撇、兩端尖收，以及長約 9.14–10.66 m、寬約 1.83–2.74 m 的尺度參考。遊戲將這一船型前推到 1666 年使用。未見該年實測線圖。選用 10.4 × 2.7 m 的外包尺寸，首尾翹度、站線、座板和走道位置均由設計決定。靛色舷帶、淺色飾邊與赭色縫綁紋用來提示縫合板材。保留開敞船腹，靠五排槳、上翹兩端及連續舷帶與珠江舢舨等小艇區別。

## 結構與重驗

每格 0.1 m，+X 向首，Y=60 為中線，Z=5 為設計水線。X=40、54、68、82、98 左右各一座，中線留五格通道。底板 Z=2，首尾踏面及座板 Z=8。船殼與內構分開，位置表見 [plan.json](../ridge-two-masula-01m/design/plan.json)。十支槳取自 basecamp-piragua-01m-oar，縮放 0.5。石錨來自 apex-one-punt-01m-anchor-stone，首尾繫纜樁來自 pinnacle-tekpai-01m-bitt。

由 Senate 目錄執行，需 NumPy、SciPy。以下只回讀既有作品並重算設計檔。assemble.py 的 setup、hull、deck、link、oars、anchor 為初建操作，已登記物件 ID 的成品勿重複登記。

~~~powershell
$d = 'D:/Unity/Valhalla/Sculpture/works/ridge-two-masula-01m/design'
$out = New-Item -ItemType Directory -Force "$env:TEMP/masula-check"
senate cmd sculpture --arg op=export --arg format=list --arg work=basecamp-piragua-01m-oar --arg "out=$out/oar.txt"
python "$d/assemble.py" $out readback
python "$d/design.py" $out --readback
~~~

船殼 5227 格、內構 1451 格，合計 6678，VXK checksum 647738940。兩件各自回讀缺格、多格、色差皆 0。船殼和組裝後都僅一連通元件，鏡像差、封閉空腔與重疊均 0。反例改一格、增一格、刪一格各抓到 1。每槳對船殼及內構掃過 ±26°、抬槳 0–12°，每 2° 一步共 189 姿態，體素中心命中 0，降低 3 格後每槳命中 1470 次。左右舷共用行程和時間參數，槳葉探至 Z=4.924。

## 遊戲驗收

- 10 名槳手，加引擎的木匠、帆匠各 1 人。排水量空載 4.7 t、標準 5 t、滿載 7 t，載貨 2 t，吃水 0.5 m。圖鑑水線長 9.7 m。售價 135、維護費 0.3 與配員、載重皆為遊戲平衡設定。
- 航行核心採左右槳差動，未獨立模擬尾端二人的操槳。無風靜水 180 秒前進與倒划各約 3.77 節，兩側滿舵各 12 秒轉約 75.67°。馬德拉斯港確認下錨。可自由選船，建造限當地船廠，不加入全球配船池。
- shipcheck 0 錯誤，保留 2 項提示。Blockside 對沒有獨立舵的船使用船尾虛擬舵。小艇沒有可放鏈式抽水機的泵井，停用走路格自動補放，保留基礎抽水。ladcheck 甲板連通與縮圖檢查通過。

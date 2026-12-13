# 古拉布印度西岸巡航艦（Ghurab）

TASK-1531 · TASK-1513 印度洋 W01 · 印度西岸 · 中型巡防 · ghurab

![雙桅斜帆、橙色長旒與前伸長艏](ghurab.png)

## 史料與推定

[A History of the Maratha Navy and Merchantships，第 172 頁附近](https://sahitya.marathi.gov.in/ebooks/A%20HISTORY%20OF%20THE%20MARATHA%20NAVY%20AND%20MERCHANTSHIPS.pdf#page=172) 在 Shivaji 時代的船型中列出 gurab，並引述 Orme 對較晚期船身比例、桅數與長艏的描述。另參考 [Military System of the Marathas](https://www.rarebooksocietyofindia.org/book_archive/196174216674_10157052957036675.pdf#page=183) 與[康坎海岸低船身記述](https://sahitya.marathi.gov.in/ebooks/A%20HISTORY%20OF%20THE%20MARATHA%20NAVY%20AND%20MERCHANTSHIPS.pdf#page=182)。

採用較寬的中後段、淺底和逐漸收束的長艏，雙桅接近直立，保留通長甲板。以橙色雙旒、對稱艉紋與高起的艏端區分沿岸貨船 Pattamar。帆面、斜桁、色彩、尺度、載重、船員、價格及港口都是為 1666 年遊戲場景所作的推定。這版是無武裝巡航艦，擔任海軍巡防。

## 結構與操帆

每格 0.1 m，空間 370 × 141 × 290，船首朝 +X，中線 y=70，水線 z=20。艉板 x=65，長艏止於 x=320。貨艙踏面 z=17、主甲板 z=38，艙梯自 x=148 通往 x=165，兩個開口分別供通行與物資裝卸。主桅 x=210，後桅 x=120。艙梯及舵的製法來自 ridge-two-pattamar，斜桁與艙蓋採 apex-one-tartane 的共用元件。詳細來源與綁點見 assemble.py。

| 帆段 | 後帆 | 主帆 |
|---|---|---|
| 0 全收 | 收 | 收 |
| 1 縮帆 | 張 | 收 |
| 2 戰鬥帆 | 張 | 張 |
| 3 滿帆 | 張 | 張 |

雙旒不提供推力。航行核心初始航向 120°，風向量 (0,−8)，無浪。180 秒後滿帆 9.11 節、半帆 4.54 節、收帆 0 節。左右舵各 15 秒，航向分別為 68.70° 和 171.36°。航行長 25.5 m、寬 7.2 m、吃水 2.0 m。

## 重產與核對

需要 Senate、NumPy、SciPy 與既有暫存目錄。在船殼 design 目錄執行以下命令。design.py 保存站線、剖面及分件落格，assemble.py 記錄初次組裝順序。

~~~powershell
python assemble.py $tmp readback check
python design.py $tmp
Get-FileHash plan.json
~~~

七件分別回讀，缺格、多格、色差皆 0。船殼 35,772 格，固定結構 57,898 格，活動舵組另 1,452 格。固定結構單一連通元件，鏡像差、封閉空腔與重疊皆 0。增格、刪格、改色反例各檢出 1 格。含回讀的 plan.json 兩次 SHA-256 均為 0CFF9B6D0C7E9AC88F1FF643055A51E011D57ECD81F65769739924AE38491279。分件重算與匯出 checksum 均為 3586339746。索具 130 條、260 端檢查通過。

## 遊戲

自由選船，24 名船員採用印度立繪，貨量 18 t。船卡以水線尺度計長 19.5 m，航行尺度包含前伸長艏。維賈伊杜爾格、拉賈布爾、達波爾以生成港口的小型及大型船廠測例核對。三處均用簡化地形著色的瀏覽器測試自港口座標進入下錨狀態。未新增開局建築。馬拉塔海軍取得船廠訂單資格時優先選用，商人不自動選用。

初次尋路發現艉部受三道舷緣橫條阻隔。移除 x=109、117、125 處跨過通道的 177 格後，貨艙 84.7 m²、露天甲板 98.4 m² 的走路格全部接通，艙梯檢查通過，繩端綁定無懸空或依外框猜測。

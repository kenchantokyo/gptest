#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Japanese step-by-step PDF for the photokyol IR magnet trick."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                                Image, Table, TableStyle, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "IR_magnet_trick_手順書.pdf"
KEY = "key"

pdfmetrics.registerFont(TTFont("JP", "/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf"))
pdfmetrics.registerFont(TTFont("JPM", "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"))

base = ParagraphStyle("base", fontName="JP", fontSize=10, leading=15, alignment=TA_LEFT, wordWrap="CJK")
h1 = ParagraphStyle("h1", parent=base, fontSize=18, leading=24, spaceBefore=6, spaceAfter=8,
                    textColor=colors.HexColor("#8b1e5a"))
h2 = ParagraphStyle("h2", parent=base, fontSize=13, leading=18, spaceBefore=10, spaceAfter=5,
                    textColor=colors.HexColor("#222222"))
small = ParagraphStyle("small", parent=base, fontSize=8, leading=11, textColor=colors.HexColor("#555555"))
cap = ParagraphStyle("cap", parent=base, fontSize=8, leading=11, textColor=colors.HexColor("#444444"))
title = ParagraphStyle("title", parent=base, fontSize=22, leading=30, textColor=colors.HexColor("#8b1e5a"))
sub = ParagraphStyle("sub", parent=base, fontSize=11, leading=16, textColor=colors.HexColor("#444444"))
bullet = ParagraphStyle("bullet", parent=base, leftIndent=12, bulletIndent=0)
mono = ParagraphStyle("mono", parent=base, fontName="JPM", fontSize=8.5, leading=12,
                      backColor=colors.HexColor("#f4f4f4"), leftIndent=6, rightIndent=6,
                      borderPadding=4)

def P(t, s=base):
    return Paragraph(t, s)

def B(items):
    return [Paragraph(f"・{t}", bullet) for t in items]

def fig(fname, caption, w=52*mm):
    """Vertical 9:16 frame at width w."""
    path = os.path.join(KEY, fname)
    im = Image(path, width=w, height=w*16/9)
    return [im, P(caption, cap)]

def figrow(specs, w=52*mm):
    cells = [fig(f, c, w) for f, c in specs]
    t = Table([cells], colWidths=[w+6*mm]*len(cells))
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
    return t

def steptable(rows):
    data = [[P("<b>#</b>"), P("<b>やること</b>"), P("<b>ポイント / 動画内の根拠</b>")]]
    for n, a, b in rows:
        data.append([P(str(n)), P(a), P(b)])
    t = Table(data, colWidths=[9*mm, 78*mm, 83*mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "JP"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3dbe7")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t

story = []

# ---------- Cover ----------
story += [
    P("25年前のデジカメで「赤外線フルカラー」を撮る", title),
    P("Sony Cyber-shot F707 / F717 / F828 の NightShot 機構を磁石でハックし、<br/>"
      "写真・映像で「マンティスシュリンプの視界」を作る手順書", sub),
    Spacer(1, 6),
    P("元動画: Instagram リール @photokyol 「Maganets, how do they work」(2026-09-15 投稿, 96秒)<br/>"
      "https://www.instagram.com/reel/DdUFOpRhpuy/<br/>"
      "この文書は上記動画の字幕(全文)と映像を読み取って手順化したもの。掲載フレームは動画からの引用で、"
      "個人の学習・制作メモ用途。", small),
    Spacer(1, 10),
]
story.append(figrow([("k_29.0.jpg", "磁石を当てた直後。通常モードのまま液晶がピンクに(0:29)"),
                     ("k_71.0.jpg", "完成イメージ。フィルター3枚+F5〜8で撮った結果(1:11)"),
                     ("k_73.0.jpg", "建物と樹木。植物の葉が白〜ピンクに飛ぶIR特有の表現(1:13)")], w=56*mm))
story.append(Spacer(1, 8))
story += [
    P("この文書の使い方", h2),
    *B(["<b>第1章</b>: 仕組み(なぜ磁石で変わるのか)を1分で理解する",
        "<b>第2章</b>: 写真の手順(チェックリスト形式)",
        "<b>第3章</b>: 映像(動画)でやる場合の考え方",
        "<b>第4章</b>: 必要な機材と入手ガイド(中古相場つき)",
        "<b>第5章</b>: 注意点・トラブルシュート",
        "<b>付録</b>: 動画の全文字起こし(英語+日本語訳)"]),
    PageBreak(),
]

# ---------- Chapter 1 ----------
story += [
    P("第1章 仕組み: NightShot と電磁石", h1),
    P("Sony F707 は「NightShot」を初めて搭載したデジタルスチルカメラ。NightShot はレンズ後ろの"
      "<b>赤外線カットフィルター(IRカット)</b>を<b>電磁石</b>で光路から退避させ、カメラ自身の赤外線ライトで"
      "真っ暗闇でも撮れる機能。"),
    P("1998年に Handycam に初搭載された際、昼間に赤外フィルターを付けると薄い服が透けて見える"
      "(メディア騒動)ため、Sony は後継機で <b>NightShot 中は露出設定を変更できない</b>ようにロックした。"
      "F707 でも NightShot を昼間に入れると「NIGHT SHOT IS INVALID」と出て露出が固定される。"),
    P("ところが、IRカットフィルターの退避は<b>電磁石ひとつ</b>で制御されているので、外から<b>強い磁石を当てる</b>"
      "だけでフィルターが退避する。<b>NightShot は OFF のまま</b>=通常のカラーモードのままなので、"
      "露出も色もフルに操作できる。これが「チートコード」。"),
    Spacer(1, 6),
]
story.append(figrow([("k_8.5.jpg", "NIGHTFRAMING / NIGHTSHOT スイッチ(0:08)"),
                     ("k_25.5.jpg", "NightShot ONだと「NIGHT SHOT IS INVALID」=露出ロック(0:25)"),
                     ("k_27.4.jpg", "NightShot OFFのまま磁石を鏡筒に当てる(0:27)")]))
story.append(Spacer(1, 6))
story += [
    P("見える光の変化", h2),
    *B(["通常: 可視光のみ(IRカットあり)",
        "磁石でフィルター退避後: 可視光 + 近赤外(NIR)。植物の葉が強く反射するので白〜ピンクに、空は暗く落ちる",
        "さらに <b>近赤外フィルター2枚 + 近紫外フィルター1枚</b> を重ねると、可視光を大きく削って"
        "IR中心の「偽色(フォルスカラー)」の世界になる。動画の作例はこの状態"]),
    PageBreak(),
]

# ---------- Chapter 2 ----------
story += [P("第2章 写真の手順(チェックリスト)", h1)]
story.append(steptable([
    (1, "カメラを通常モードで起動。<b>NightShot は OFF</b>。モードダイヤルは A(絞り優先)か M。",
        "NightShot ONだと露出ロック+昼間は無効表示(0:24〜0:27)。トリックは OFF 前提。"),
    (2, "強力ネオジム磁石(棒/円柱型)を用意する。",
        "動画では直径1cm程度・長さ2〜3cmの円柱磁石(0:51〜0:52)。"),
    (3, "<b>F707/F717</b>: 鏡筒の側面、CERTIFICATION ラベル(製造年月シール)のすぐ横、本体寄りの位置に"
        "磁石を<b>コツンと当てる</b>。液晶がピンク〜マゼンタになれば成功。",
        "0:27 と 0:53 のフレーム参照。当てるのは一瞬でよい(ラッチ式で保持される)。"),
    (4, "<b>F828</b>: 鏡筒下側の「ACC」表示の右あたりに磁石を当てる。位置は<b>マーカーで印</b>をつけておく。",
        "1:24〜1:28。動画主は黒いマークを付けている。"),
    (5, "ホワイトバランスを<b>緑の芝生でワンプッシュ</b>取得(WHT BAL ボタン)。",
        "0:57〜1:00。IRで白飛びする葉を基準にすると色が整理される。"),
    (6, "フィルターを重ねる: <b>近赤外(NIR) → 近紫外(UV pass) → 近赤外(NIR)</b> のサンドイッチ。",
        "1:00〜1:05。フィルター径は F707/F717/F828 とも 58mm。"),
    (7, "絞りを <b>F5〜F8</b> に設定。シャッターは 1〜2.5 秒程度になる。",
        "1:06〜1:10。液晶表示: F4.0=2.5s / F5.0=2s / F6.3=1.3s / F7.1=1s。三脚必須。"),
    (8, "撮影。F828 なら <b>RAW</b> で撮って現像時に色をさらに追い込む。",
        "1:16〜1:23。F707/F717 は JPEG のみ。"),
    (9, "戻すとき: 電源を入れ直す、または NightShot を一度 ON→OFF する(推測)。",
        "動画内に明示なし。フィルターは電磁ラッチなので通常操作で復帰する想定。要検証。"),
]))
story.append(Spacer(1, 8))
story.append(figrow([("k_53.0.jpg", "F707 の磁石位置: ラベル横・本体寄り(0:53)"),
                     ("k_57.0.jpg", "WHT BAL ボタン(0:57)"),
                     ("k_61.5.jpg", "近紫外フィルター(青い UV pass)(1:01)"),
                     ("k_64.5.jpg", "近赤外フィルター(赤黒い IR pass)(1:04)")], w=38*mm))
story.append(Spacer(1, 4))
story.append(figrow([("k_68.5.jpg", "F6.3 / 1.3秒。F5〜8 の範囲(1:08)"),
                     ("k_85.0.jpg", "F828 の磁石位置: ACC 表示横に印(1:25)"),
                     ("k_87.3.jpg", "F828 の印の位置に磁石をタップ(1:27)")], w=38*mm))
story.append(Spacer(1, 10))

# ---------- Chapter 3 ----------
story += [
    P("第3章 映像(動画)でやる場合", h1),
    P("動画主は「NightShot 対応カムコーダーでも同じ種類のトリックが可能。次の動画で公開する」と言って終わっている"
      "(1:29〜1:36)。現時点で分かっていること、そして今すぐ試せる選択肢を整理する。"),
    P("A. F707 / F717 / F828 のムービー機能で撮る(いちばん確実)", h2),
    *B(["磁石トリックはカメラの通常モードで効くので、そのまま <b>MPEG ムービー</b>を撮れば IR 映像になる。",
        "解像度は低い(F707: 320×240 / F717・F828: 640×480 の MPEG)。「古いデジカメの質感」として割り切る表現向き。",
        "フィルター3枚+F5〜8 は静止画向けの設定。動画では暗くなりすぎるので、フィルターを NIR 1枚に減らす、"
        "絞りを開ける、日中の強い光で撮る、のどれかで調整する。"]),
    P("B. NightShot 対応 Handycam を使う", h2),
    *B(["<b>NightShot スイッチそのもの</b>が IR カットフィルターを退避させる。カムコーダーは動画専用なので"
        "そのまま IR 映像が撮れる(磁石は不要な場合が多い)。",
        "1998年7月以降の Handycam は、昼間に NightShot を入れると<b>露出がロック</b>されて真っ白に飛ぶ。"
        "この場合は <b>ND フィルター(ND8〜ND1000)+近赤外フィルター(R72等)</b> を重ねて減光する。",
        "動画主の予告どおり、Handycam 側にも磁石で「NightShot OFF のまま IR カットだけ退避」させる箇所が"
        "あるはず。位置は次回動画待ち。自力で探すなら、レンズユニット後端付近を磁石でなぞって液晶が"
        "ピンクになる場所を探す。",
        "候補機種: CCD-TRV(Hi8)、DCR-TRV(MiniDV)、DCR-PC、HDR-HC(HDV, ハイビジョン) の NightShot 搭載機。"
        "動画では Hi8 の CCD-TRV 系(72x DIGITAL ZOOM 表記)が登場。"]),
    P("C. 表現としての狙いどころ", h2),
    *B(["植物・木・草が白く発光し、空が暗く落ちる「エアリアル効果」。逆光の木漏れ日と相性がよい。",
        "肌がなめらかに白く写る。人物ポートレートで「幽体・夢」の質感。",
        "偽色(ピンク〜マゼンタ)は WB とフィルター構成で振れる。RAW(F828)ならチャンネル入れ替えで青空+白い木の"
        "定番 IR ルックも作れる。",
        "低解像度・CCD のノイズ・にじみをそのまま活かすとレトロ表現に、AI アップスケールで解像感を足すと現代寄りになる。"]),
    Spacer(1, 6),
]
story.append(figrow([("k_78.5.jpg", "F828。RAW が撮れるので色調整の自由度が高い(1:18)"),
                     ("k_92.5.jpg", "NightShot 搭載 Handycam。次回動画の予告(1:32)"),
                     ("k_24.3.jpg", "F707 のモードダイヤル(A / M / SCN)(0:24)")], w=44*mm))
story.append(Spacer(1, 10))

# ---------- Chapter 4 ----------
story += [
    P("第4章 機材リストと入手ガイド", h1),
    P("必要なもの", h2),
]
gear = [
    ("カメラ本体", "Sony DSC-F707(2001, 5MP) / DSC-F717(2002, 5MP, 動画640×480) / DSC-F828(2003, 8MP, RAW対応)。"
     "いずれも NightShot 搭載で鏡筒が回転するタイプ。"),
    ("磁石", "ネオジム磁石。円柱型 φ10×20mm 前後(N35〜N52)。100均やホームセンター、Amazon で数百円。"),
    ("近赤外フィルター ×2", "58mm。Hoya R72(720nm)や Kenko PRO1D R72、中華製 IR720/IR760 など。2枚重ねる。"),
    ("近紫外フィルター ×1", "58mm。「UV pass」「UG1」「U-360」「ZWB2」等。見た目は濃い青〜黒。"
     "国内では入手しにくいので Amazon/AliExpress の ZWB2 が現実的。"),
    ("三脚", "シャッター 1〜2.5 秒になるため必須。"),
    ("記録メディア", "F707: メモリースティック(無印, 128MBまで)。F717: メモリースティック PRO 対応。"
     "F828: メモリースティック PRO / CF / Microdrive。"),
    ("バッテリー", "全機種 NP-FM50(InfoLITHIUM M)。互換品が安価にある。充電器は本体 AC 充電。"),
    ("PC 転送", "USB(F707 は USB 1.1)。メモリースティックはカードリーダーで読むほうが早い。"),
]
gt = Table([[P("<b>品目</b>"), P("<b>内容</b>")]] + [[P(a), P(b)] for a, b in gear],
           colWidths=[38*mm, 132*mm])
gt.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3dbe7")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
story += [gt, Spacer(1, 8), P("中古相場(2026年9月時点の検索結果)", h2)]
price = [
    ("DSC-F707", "ヤフオク落札 1,900円〜1万円前後。数が少なく、動作未確認ジャンクが多い。"),
    ("DSC-F717", "落札 1,000〜49,000円と幅広い。平均は2万円前後。動作品・付属品ありは高め。"),
    ("DSC-F828", "落札 999〜23,800円、平均 8〜9千円。RAW が撮れてこの価格は割安。"),
    ("NightShot Handycam", "CCD-TRV / DCR-TRV 系は 3千〜1.5万円程度。テープ機はメカ劣化に注意。"),
]
pt = Table([[P("<b>機種</b>"), P("<b>目安</b>")]] + [[P(a), P(b)] for a, b in price],
           colWidths=[38*mm, 132*mm])
pt.setStyle(gt.getStyle() if hasattr(gt, "getStyle") else TableStyle([]))
pt.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3dbe7")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
story += [pt, Spacer(1, 8), P("どこで買うか", h2)]
story += B([
    "<b>ヤフオク / メルカリ</b>: 最安。落札相場ページで「動作確認済」「NightShot 動作」を条件に絞る。"
    "動作未確認ジャンクは液晶不良・CCD 不良(2000年代 Sony CCD の既知不良)のリスクあり。",
    "<b>ハードオフ</b>: ジャンクコーナーに F707/F717 が出ることがある。店頭でバッテリー入れて起動確認できるのが利点。",
    "<b>マップカメラ / カメラのキタムラ / フジヤカメラ</b>: 保証つき。価格は高めだが CCD 不良の返品ができる。",
    "<b>海外(eBay)</b>: 台数が多い。F828 は US 版が豊富。送料と関税込みで比較する。",
])
story += [P("買うときのチェック項目", h2)]
story += B([
    "NightShot スイッチで液晶が緑になるか(=電磁石とフィルター機構が生きているか)。これが動けば磁石トリックも動く。",
    "液晶に線・にじみがないか。CCD 不良は「画像が紫〜黒に崩れる」症状。",
    "鏡筒の回転が固くないか、レンズ内のカビ・くもり。",
    "バッテリー NP-FM50 と充電手段が付属するか(なければ互換品 +2千円)。",
    "F707 はメモリースティック(無印)しか使えない。128MB 以下のメモステが手に入るか。",
])
story.append(Spacer(1, 10))

# ---------- Chapter 5 ----------
story += [
    P("第5章 注意点とトラブルシュート", h1),
    *B(["<b>磁石をメディアに近づけない</b>: メモリースティックや CF は磁気に強いが、Microdrive(小型 HDD)や"
        "テープ機のテープは磁気で壊れる。PC・時計・クレジットカードも同様。",
        "<b>強力磁石の挟み事故</b>: ネオジム磁石は指を挟むと血豆になる。取り扱い注意。",
        "<b>機構への負荷</b>: フィルターを磁石で無理に動かすので、電磁ラッチが弱る可能性はゼロではない。"
        "何十回も連打しない。自己責任で。",
        "<b>ピンクにならない</b>: 位置が少しずれている。鏡筒の周囲をゆっくりなぞって、液晶を見ながら探す。"
        "磁石が弱い場合は N52 クラスに変える。",
        "<b>白飛びする</b>: フィルターを追加する / 絞る / ISO を最低にする。NightShot が ON になっていないかも確認。",
        "<b>真っ暗になる</b>: フィルター3枚は昼の屋外前提。曇天や日陰では NIR 1枚に減らす。",
        "<b>ピントが合わない</b>: IR は可視光とピント位置がずれる。絞りを F8 側に振って被写界深度でカバー、"
        "またはマニュアルフォーカスで少し手前に。",
        "<b>長秒露光で太陽を直接狙わない</b>: CCD 焼けの原因。"]),
    Spacer(1, 10),
    P("付録A 動画の全文字起こし(英語)", h1),
    P("This 25-year-old camera has a cheat code to unlock a new dimension of color. This is the Sony F707. "
      "It was the first digital camera to feature NightShot, which lets you see in the dark. It first appeared "
      "in Handycams in 1998, and caused a bit of a media boogaloo because it could see through clothing. "
      "Sony kind of fixed this in future cameras like this one, preventing you from changing exposure settings "
      "in NightShot mode. But in doing so, accidentally made it worse. See, there's a little infrared filter "
      "inside here. When NightShot mode is on, an electromagnet pulls the filter away from the lens and light "
      "from outside the visible spectrum becomes visible. This includes the camera's own infrared light, which "
      "is what allows it to see in complete darkness. And since this is all controlled with one electromagnet, "
      "all you need to do is get a magnet. Tap it right here and now our camera can see like a mantis shrimp. "
      "For better results, I'll set the white balance against this grass. Then I'll take a near ultraviolet "
      "filter and sandwich it between two near infrared filters. From here, simply dial in the aperture. "
      "Somewhere between 5 and 8. The result is a fun and interesting way to inject new life into this quarter "
      "century old digicam. This trick works on the F828 as well, with the added benefit of shooting raw. This "
      "will allow you to color balance even harder. Just make sure to mark this spot on the lens and then tap it "
      "with a strong magnet. A similar kind of trick is possible with NightShot camcorders, but I'll save that "
      "one for another video. So stay tuned.", mono),
    Spacer(1, 8),
    P("付録B 日本語訳", h1),
    P("この25年前のカメラには、新しい色の次元を解放するチートコードがある。Sony F707。NightShot を初めて搭載した"
      "デジタルカメラで、暗闇でも見える。NightShot は1998年に Handycam で初登場し、服が透けて見えるとして"
      "ちょっとしたメディア騒動になった。Sony はこのカメラのような後継機で、NightShot モード中は露出設定を変えられない"
      "ようにして対処した。でもそのせいで、結果的にもっと「悪化」した。中には小さな赤外線フィルターが入っていて、"
      "NightShot を ON にすると電磁石がそのフィルターをレンズから引き離し、可視光の外側の光が見えるようになる。"
      "カメラ自身の赤外線ライトもこれに含まれ、だから真っ暗でも見える。すべてが電磁石ひとつで制御されているので、"
      "必要なのは磁石だけ。ここにコツンと当てれば、カメラはマンティスシュリンプ(シャコ)のように見えるようになる。"
      "よりよい結果のために、この芝生でホワイトバランスを取る。次に近紫外フィルターを、近赤外フィルター2枚で"
      "サンドイッチする。あとは絞りを合わせるだけ。5〜8 のあいだ。結果は、この四半世紀前のデジカメに新しい命を"
      "吹き込む、楽しくて面白い方法になる。このトリックは F828 でも使えて、しかも RAW で撮れるおまけつき。"
      "色をさらに追い込める。レンズのこの位置に印をつけて、強い磁石でタップするだけ。NightShot 搭載カムコーダーでも"
      "似たトリックができるけど、それは別の動画で。お楽しみに。"),
    Spacer(1, 8),
    P("出典: Instagram @photokyol reel DdUFOpRhpuy / 中古相場: Yahoo!オークション落札相場・オークファン(2026-09 検索) / "
      "1998年 NightShot 騒動: Snopes ほか。", small),
]

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                        topMargin=16*mm, bottomMargin=16*mm,
                        title="25年前のデジカメで赤外線フルカラーを撮る手順書",
                        author="kenchan (from @photokyol reel)")
doc.build(story)
print("wrote", OUT)

import re,unicodedata
R=[l.rstrip('\n').split('|') for l in open('trabajo/refs.txt',encoding='utf-8')]; R=[r for r in R if len(r)>2 and re.fullmatch('[0-9a-f]+',r[0])]
out=['## álbum y música: títulos que ya venían en letras latinas']; vis=set()
def medio(s): return unicodedata.normalize('NFKC',s.replace('⑳',' ').replace('．','.')).replace('’',"'")
for r in R:
    a=int(r[0],16); s=r[1]
    if (0x8a110f0<=a<=0x8a11190 or 0x8a11410<=a<0x8a114b0 or 0x8a14614<=a<0x8a14848) and re.fullmatch(r'[Ａ-Ｚａ-ｚ⑳　’！？]+',s) and s not in vis: vis.add(s); out.append(s+'='+medio(s).strip())
out+='''Ｆｉｌｅ：=Imagen 
## ficha de la música
作曲・編曲=Música y arreglos
Ｔａｋｅｓｈｉ⑳Ａｂｏ=Takeshi Abo
作詞：あきづきかおる　　作曲：加藤⑳英彦=Letra: Kaoru Akizuki  Música: Hidehiko Kato
編曲：Ｓｕｎｆｌｏｗｅｒ　　歌：山本⑳麻里安=Arreglos: Sunflower  Voz: Marian Yamamoto
勇気の翼=Las alas del valor
やさしい星座=Dulces constelaciones
作詞・作曲：志倉⑳千代丸=Letra y música: Chiyomaru Shikura
編曲：磯江⑳俊道　　歌：ＫＡＯＲＩ=Arreglos: Toshimichi Isoe  Voz: KAORI
永遠のメモリーズ=Recuerdos eternos
作詞：彩音=Letra: Ayane
作曲・編曲：Ｔａｔｓｈ　　歌：彩音=Música y arreglos: Tatsh  Voz: Ayane
## reparto de los créditos'''.split('\n')
N='''桧月⑳彩花=Ayaka Hizuki|山本⑳麻里安=Marian Yamamoto|今坂⑳唯笑=Yue Imasaka|那須⑳めぐみ=Megumi Nasu|音羽⑳かおる=Kaoru Otowa|田村⑳ゆかり=Yukari Tamura|双海⑳詩音=Shion Futami|利田⑳優子=Yuko Kagata|伊吹⑳みなも=Minamo Ibuki|河合⑳久美=Kumi Kawai|霧島⑳小夜美=Koyomi Kirishima|浅野⑳るり=Ruri Asano|稲穂⑳信=Shin Inaho|間島⑳淳司=Junji Majima|白河⑳ほたる=Hotaru Shirakawa|水樹⑳奈々=Nana Mizuki|南⑳つばめ=Tsubame Minami|池澤⑳春菜=Haruna Ikezawa|飛世⑳巴=Tomoe Tobise|仲西⑳環=Tamaki Nakanishi|寿々奈⑳鷹乃=Takano Suzuna|千葉⑳紗子=Saeko Chiba|相摩⑳希=Nozomi Soma|南里⑳侑香=Yuka Nanri|相摩⑳希＆望=Nozomi y Nozomu Soma|白河⑳静流=Shizuru Shirakawa|菊池⑳志穂=Shiho Kikuchi|舞方⑳香菜=Kana Maikata|松来⑳未祐=Miyu Matsuki|中森⑳翔太=Shota Nakamori|福山⑳潤=Jun Fukuyama|伊波⑳健=Ken Inami|小尾⑳元政=Motomasa Obi|サブキャラクター=Personajes secundarios|友永⑳朱音=Akane Tomonaga|川瀬⑳ゆうこ=Yuko Kawase|あかがわ⑳まき=Maki Akagawa|内野⑳一=Hajime Uchino|松尾⑳銀三=Ginzo Matsuo|ＣＡＳＴ=REPARTO'''.split('|')
D=dict(x.split('=') for x in N); ok=set()
for r in R:
    s=r[1]; q=s.lstrip('　')
    if q in D and s!=q and s not in vis: vis.add(s); ok.add(q); out.append(s+'='+s[:len(s)-len(q)]+D[q])
print('no están:',[k for k in D if k not in ok])
open('texto/menus.txt','a',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out[1:46]))

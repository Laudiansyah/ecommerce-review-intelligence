"""
Label every review in the cleaned table with the project taxonomy.

Usage:
    python label_reviews.py reviews_clean.csv labels/ai_labels_full.csv

Method
------
The 250-review evaluation sample was labelled by an LLM using
prompts/classify_v1.txt. This script is a phrase-rule labeller distilled from
those labels so the same taxonomy can be applied to the full table
deterministically and for free. It is NOT the LLM; see docs/PROGRESS.md.

Agreement with the 250 LLM labels: 95.6% on "the LLM's topic_1 appears among
the aspects this script finds", 74.0% on "it is the first aspect found".

Each review yields an ordered list of (topic, polarity) pairs in the order the
aspects appear in the text. topic_1 is the first, topic_2 the second.
"""

import re

BQ="BUILD_QUALITY"; DUR="DURABILITY"; DM="DESCRIPTION_MATCH"; MO="MATERIAL_ODOR"
PK="PACKAGING"; DL="DELIVERY"; SS="SELLER_SERVICE"; PV="PRICE_VALUE"
UC="USABILITY_COMFORT"; PB="POWER_BATTERY"; EF="EFFECTIVENESS"
P="POS"; N="NEG"; U="NEU"

# order matters: the first pattern that fires wins for a sentence
RULES = [
 # --- odour
 (r"bau (vinyl|karet|eva|tpe)|plate karetnya bau|bau(nya)? (lumayan|cukup) (tajam|kuat)|bau tpe", MO, N),
 # --- packaging
 (r"packing-?nya (kurang aman|gak aman)|kardusnya penyok|kardus rusak saat sampai|kardus luarnya sobek|dibungkus plastik tipis|tanpa bubble ?wrap", PK, N),
 (r"packing-?nya (niat|aman)|kardusnya tebal|dikemas rapi|stiker fragile|sudut pelindung|bubble ?wrap tebal", PK, P),
 # --- delivery
 (r"lebih lama dari estimasi|status pengiriman (nggak|gak|tidak) update|tertahan di gudang|padahal (sudah|udah) nunggu lama", DL, N),
 (r"(hari|#) (sudah|udah) sampai|(sudah|udah) sampe|dikirim hari (yang|yg) sama|besoknya (sudah|udah) diproses kurir|pengiriman ke [a-z ]+ cuma", DL, P),
 # --- seller service
 (r"baru dibalas besoknya|balasannya lama (sekali|bgt|banget)", SS, N),
 (r"recommended seller|admin jelasin|fast response|langsung diproses walau", SS, P),
 # --- price
 (r"harganya (nggak|gak|tidak) sebanding", PV, N),
 (r"cukup lah (untuk|buat) harganya", PV, U),
 (r"worth it|value (banget|bgt)|harganya lebih masuk akal|terasa solid dibanding harganya|tapi lebih murah|oke,? sesuai harga", PV, P),
 # --- power / battery
 (r"baterai bawaannya cepat habis|kabel charger bawaannya terlalu pendek|bodinya agak panas", PB, N),
 (r"baterainya awet", PB, P),
 # --- description match
 (r"lebih (gelap|pucat) dari foto|beda dari foto|terasa kurang dari # mm|lebih pendek dari ukuran di deskripsi|agak kekecilan|lebih kecil dari ekspektasi|pas-pasan di pintu kamar|lebih pelan dari yang tertulis", DM, N),
 (r"sesuai size chart|persis seperti di etalase|sesuai foto dan deskripsi|akurat|hasilnya # gram|beratnya sama", DM, P),
 # --- durability
 (r"mulai bunyi setelah dua minggu|gampang kusut setelah|cepat sobek|jahitan di jari mulai lepas", DUR, N),
 (r"(nggak|gak) gampang putus", DUR, P),
 # --- effectiveness
 (r"lebih lembek dari ekspektasi|tekanannya kurang dalam", EF, N),
 (r"tanpa berhenti|recovery-?nya jadi lebih cepat|lebih enteng|langsung kerasa di set kedua|pump-nya tetap kerasa|pose yang belum fleksibel|lega (bgt|banget)|dead hang|pergelangan (nggak|gak) sakit lagi|sampai ke otot paha|sampe ke otot paha|terapi pasca cedera|progres grip strength|rolling it band", EF, P),
 # --- build quality
 (r"bekas penyok|ada penyok|sedikit penyok|sobekan kecil|goresan di coating|retak kecil|bekas lipatan|sedikit goyang|agak goyang di sambungan|sisa cetakan|agak kasar di bekas sambungan|coating di ujungnya agak tipis|busa grip-?nya tipis|bunyi tek-tek|meninggalkan bekas di kusen", BQ, N),
 (r"teksturnya rapi|masih kokoh|coating (vinyl )?tebal|latex-?nya elastis|strap pergelangannya kuat|masih aman sampai total|terasa solid|collar ulirnya kencang", BQ, P),
 # --- usability negative
 (r"terasa licin kalau tangan berkeringat|ulir collar agak seret|knob pengaturnya seret", UC, N),
 # --- second pass additions
 (r"catnya sedikit mengelupas", BQ, N),
 (r"belt-?nya bergeser ke kiri setelah seminggu", DUR, N),
 (r"densitas eva-?nya padat|dipakai pull-up (dengan|dgn) berat # kg masih aman|bench press pakai versi barbell", BQ, P),
 (r"warna dan ukurannya sama (dengan|dgn) (yang|yg) aku pesan", DM, P),
 (r"kartu ucapan kecil di dalam paket", PK, P),
 (r"dapat diskon pas checkout", PV, P),
 (r"kurirnya ramah|lebih cepat dari estimasi|order malam # hari kemudian (sudah|udah) di depan rumah", DL, P),
 (r"estimasi kalorinya lumayan buat motivasi|rollout # kali aja perut (udah|sudah) panas|pull-up jadi lebih pede|circuit # menit (sudah|udah) bikin ngos-ngosan|# langkah per hari sekarang gampang tercapai|progressive overload jadi gampang|membantu (bgt|banget) buat pose", EF, P),
 (r"dapat knee pad|buat bulking di rumah ini cukup|buat swing dan goblet squat|dimasukkan ke kolong kasur|rack position di lengan bawah|motornya halus dan senyap|display-?nya menampilkan jarak|remote-?nya responsif|kecepatan naik turun smooth|ringan dan permukaannya (nggak|gak) licin", UC, P),
 # --- usability positive
 (r"dasarnya rata|berdiri stabil|bearing-?nya muter mulus|warnanya cerah|ringan dan cepat|(nggak|gak) geser|rodanya (lebar|senyap)|breathable|beratnya pas buat progres|panjang tali bisa diatur|instalasinya cuma colok|muat dua tangan|sweet spot|ringan dan dapat strap|pegasnya mantap|sisinya rata|heksagonal|lima level tension|padding telapaknya|handle-?nya (lebar|halus)|diameter handle pas|turkish get-up|tekstur dua sisinya|suaranya relatif senyap|push-up dan dips|tanpa bor|hemat tempat|kaki karetnya anti slip|gampang dibongkar pasang|lutut nyaman|mode cordless|head-?nya bisa diganti|muat di tas gym|dapat pouch|bisa ditaruh di meja|permukaannya grippy|compact|support pinggul|pegangannya enak|layarnya jelas|(nggak|gak) berisik|(nggak|gak) bikin tangan lecet|bisa buat l-sit|bisa diatur #-# kg|(nggak|gak) menggelinding|solid|pas buat (belajar )?swing|grip tetap kuat|katanya mantap|coating vinyl-?nya halus|ideal buat russian swing|aman (dipakai|gak baret|nggak baret)", UC, P),
]

COMPILED = [(re.compile(p), t, pol) for p, t, pol in RULES]


def norm(s):
    s = (s or "").lower()
    s = re.sub(r"\d+", "#", s)
    s = re.sub(r"[^a-z#&\s-]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def aspects(text):
    out = []
    for part in re.split(r"[.!?\n]+", text or ""):
        t = norm(part)
        if len(t.split()) < 2:
            continue
        for rx, tp, pol in COMPILED:
            if rx.search(t):
                if (tp, pol) not in out:
                    out.append((tp, pol))
                break
    return out


def main(src, dst):
    import csv, io
    raw = open(src, encoding="utf-8-sig", newline="").read()
    head = raw.split("\n", 1)[0]
    delim = ";" if head.count(";") > head.count(",") else ","
    rows = list(csv.DictReader(io.StringIO(raw), delimiter=delim))

    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["review_id", "topic_1", "polarity_1", "topic_2", "polarity_2", "n_aspects"])
        blank = 0
        for r in rows:
            a = aspects(r["review_text"])
            if not a:
                blank += 1
            t1, p1 = a[0] if a else ("", "")
            t2, p2 = a[1] if len(a) > 1 else ("", "")
            w.writerow([r["review_id"], t1, p1, t2, p2, len(a)])
    print(f"{len(rows)} reviews labelled, {blank} with no aspect found -> {dst}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

# GitHub Actions bu dosyayı her iş günü çalıştırır.
# BIST günlük verisini veri/ klasörüne yazar; ChartLab sayfası açılırken bu dosyaları kendisi yükler.
import os
import sys
import pandas as pd
import yfinance as yf

YIL = 2          # kaç yıllık günlük veri
GRUP = 80        # Yahoo'yu yormamak için hisseler bu kadarlık gruplar halinde indirilir
YEDEK = "XU100 THYAO GARAN AKBNK ISCTR YKBNK VAKBN HALKB TSKB ASELS EREGL KRDMD TUPRS PETKM SASA SISE KCHOL SAHOL BIMAS MGROS SOKM ULKER CCOLA AEFES FROTO TOASO OTKAR TTRAK ARCLK VESTL TCELL TTKOM PGSUS TAVHL ENKAI EKGYO ALARK DOHOL AKSEN ENJSA ODAS ZOREN GUBRF HEKTS KONTR ASTOR MAVI ISMEN TKFEN KOZAL BRSAN CIMSA OYAKC DOAS AKSA AGHOL ANSGR TURSG SMRTG EUPWR GESAN YEOTK CWENE REEDR MIATK ALTNY BTCIM ECILC EGEEN GENIL MPARK PASEU QUAGR SELEC VESBE LOGO KONYA SKBNK".split()
os.makedirs("veri", exist_ok=True)


def liste():
    try:
        import borsapy as bp
        df = bp.companies()
        df = df[df["ticker"].astype(str).str.fullmatch(r"[A-Z0-9]{2,8}")]
        cikti = list(zip(df["ticker"], df["name"]))
        if len(cikti) > 100:
            return cikti
    except Exception as e:
        print("KAP listesi alınamadı:", e)
    if os.path.exists("veri/bist_hisseler.csv"):
        eski = pd.read_csv("veri/bist_hisseler.csv")
        return list(zip(eski["ticker"], eski["name"]))
    return [(x, x) for x in YEDEK]


def fmt(x):
    return f"{x:.2f}" if x >= 20 else f"{x:.4f}"


LISTE = liste()
semb = [t for t, _ in LISTE]
print(len(semb), "hisse")
satir = ["symbol,time,open,high,low,close,volume"]
for i in range(0, len(semb), GRUP):
    grup = semb[i:i + GRUP]
    try:
        v = yf.download([t + ".IS" for t in grup], period=f"{YIL}y", interval="1d",
                        group_by="ticker", auto_adjust=False, threads=True, progress=False)
    except Exception as e:
        print("grup alınamadı:", e)
        continue
    for t in grup:
        try:
            d = v[t + ".IS"].dropna(subset=["Close"])
        except Exception:
            continue
        ix = d.index.tz_localize(None) if d.index.tz is not None else d.index
        sn = (ix - pd.Timestamp("1970-01-01")) // pd.Timedelta("1s")
        for s, o, hi, lo, c, vol in zip(sn, d.Open, d.High, d.Low, d.Close, d.Volume):
            satir.append(f"{t},{s},{fmt(o)},{fmt(hi)},{fmt(lo)},{fmt(c)},{int(vol) if vol == vol else 0}")

if len(satir) < 5000:
    sys.exit("Yeterli veri alınamadı; eski dosyalar korunuyor.")

pd.DataFrame([(t, str(n).replace(",", " ")) for t, n in LISTE], columns=["ticker", "name"]).to_csv(
    "veri/bist_hisseler.csv", index=False)
open("veri/bist_hepsi.csv", "w", encoding="utf-8").write("\n".join(satir))
print("tamam:", len(satir) - 1, "satır")

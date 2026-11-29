"""Nolasa oriģinālu, iztīra datus un saglabā tirs.csv. Palaiž pirms modeļa."""
from pathlib import Path
import json
import pandas as pd

MAPE = Path(__file__).resolve().parent


def main():
    dati = pd.read_csv(MAPE / "dati" / "StudentPerformanceFactors.csv")
    sakuma = len(dati)
    originalas_kolonnas = list(dati.columns)
    dati["Avota_rinda"] = range(2, len(dati) + 2)

    for kolonna in dati.select_dtypes(include=["object", "str"]).columns:
        dati[kolonna] = dati[kolonna].str.strip().replace("", pd.NA)
    trukst = {k: int(v) for k, v in dati.isna().sum().items() if v}

    pirms = len(dati)
    dati = dati.drop_duplicates(subset=originalas_kolonnas)
    dublikati = pirms - len(dati)

    pirms = len(dati)
    dati = dati.dropna(subset=originalas_kolonnas).copy()
    nepilnas = pirms - len(dati)

    dati["Performance_Level"] = pd.cut(
        dati["Exam_Score"], bins=[float("-inf"), 65, 75, float("inf")],
        labels=["Zems", "Videjs", "Augsts"], right=False,
    )
    virs_100 = int((dati["Exam_Score"] > 100).sum())
    dati.to_csv(MAPE / "tirs.csv", index=False, encoding="utf-8")
    statistika = {
        "sakuma": sakuma, "kolonnas": len(originalas_kolonnas), "trukst": trukst,
        "dublikati": dublikati, "nepilnas": nepilnas, "beigas": len(dati),
        "virs_100": virs_100,
    }
    (MAPE / "tirisanas_statistika.json").write_text(
        json.dumps(statistika, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Sākumā: {sakuma} rindas; beigās: {len(dati)} rindas.")
    print(f"Izņemti dublikāti: {dublikati}; nepilnas rindas: {nepilnas}.")
    print(f"Kopā izņemtas: {sakuma - len(dati)}. Citi iemesli: 0.")
    print(f"Trūkstošās šūnas pirms tīrīšanas: {trukst}")
    print(f"Saglabāti rezultāti virs 100: {virs_100}. Izveidots tirs.csv.")


if __name__ == "__main__":
    main()

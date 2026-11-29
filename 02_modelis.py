"""Apmāca vienu lēmumu koku, salīdzina ar bāzes līniju un raksta rezultati.md."""
from pathlib import Path
import json
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix

MAPE = Path(__file__).resolve().parent
KLASES = ["Zems", "Videjs", "Augsts"]


def main():
    dati = pd.read_csv(MAPE / "tirs.csv")
    statistika = json.loads((MAPE / "tirisanas_statistika.json").read_text(encoding="utf-8"))
    y = dati["Performance_Level"]
    # Exam_Score atklātu atbildi, bet Avota_rinda ir tikai identifikators; abus izslēdzu.
    X = dati.drop(columns=["Performance_Level", "Exam_Score", "Avota_rinda"])
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    kategorijas = list(X.select_dtypes(include=["object", "str"]).columns)
    skaitli = [k for k in X.columns if k not in kategorijas]
    parveide = ColumnTransformer([
        ("kat", OneHotEncoder(handle_unknown="ignore"), kategorijas),
        ("sk", "passthrough", skaitli),
    ])
    modelis = Pipeline([
        ("parveide", parveide),
        ("koks", DecisionTreeClassifier(max_depth=5, min_samples_leaf=20, random_state=42)),
    ])
    # Gan kodētājs, gan koks mācās tikai no treniņa datiem.
    modelis.fit(X_train, y_train)
    prognozes = modelis.predict(X_test)
    baze = DummyClassifier(strategy="most_frequent")
    baze.fit(X_train, y_train)
    bazes_prognozes = baze.predict(X_test)
    precizitate = accuracy_score(y_test, prognozes)
    bazes_precizitate = accuracy_score(y_test, bazes_prognozes)
    starpiba = (precizitate - bazes_precizitate) * 100
    lidzsvarota = balanced_accuracy_score(y_test, prognozes)

    # Katras sākotnējās teksta kolonnas 0/1 pazīmju svarīgumus saskaitu kopā.
    kodetajs = modelis.named_steps["parveide"].named_transformers_["kat"]
    avota_kolonnas = []
    for kolonna, vertibas in zip(kategorijas, kodetajs.categories_):
        avota_kolonnas.extend([kolonna] * len(vertibas))
    avota_kolonnas.extend(skaitli)
    svarigums = pd.Series(
        modelis.named_steps["koks"].feature_importances_, index=avota_kolonnas
    ).groupby(level=0).sum().sort_values(ascending=False)
    top2 = svarigums.head(2)
    matrica = confusion_matrix(y_test, prognozes, labels=KLASES)
    svariguma_teksts = "\n".join(f"- `{k}`: {v:.4f}" for k, v in top2.items())
    skaidrojumi = {
        "Attendance": "Attendance ir nodarbību apmeklējums. Tā nozīme šķiet loģiska, jo regulāra dalība nodarbībās var palīdzēt apgūt vielu.",
        "Hours_Studied": "Hours_Studied ir mācībām veltītās stundas. Arī šī saistība šķiet loģiska, jo gatavošanās var palīdzēt sasniegt labāku rezultātu.",
        "Previous_Scores": "Iepriekšējie rezultāti raksturo līdzšinējās zināšanas.",
    }
    skaidrojums = " ".join(skaidrojumi.get(k, f"{k} palīdz atšķirt klases šajā kokā.") for k in top2.index)
    kludas = y_test.index[y_test.to_numpy() != prognozes]
    if len(kludas):
        indekss = kludas[0]
        rinda = dati.loc[indekss]
        prognoze = prognozes[X_test.index.get_loc(indekss)]
        rinda_tabula = "\n".join(f"| {k} | {v} |" for k, v in rinda.items())
        koks = modelis.named_steps["koks"]
        trenina_lapas = koks.apply(modelis.named_steps["parveide"].transform(X_train))
        kludas_lapa = koks.apply(modelis.named_steps["parveide"].transform(X_test.loc[[indekss]]))[0]
        lapas_klases = y_train.loc[trenina_lapas == kludas_lapa].value_counts().to_dict()
        kludas_teksts = (
            f"Oriģinālā CSV rinda **{int(rinda['Avota_rinda'])}** (galvene ir 1. rinda). "
            f"Patiesā klase: **{rinda['Performance_Level']}**; prognoze: **{prognoze}**.\n\n"
            f"| Kolonna | Vērtība |\n|---|---|\n{rinda_tabula}\n\n"
            f"Koka gala lapā, kurā nonāca šis piemērs, bija {lapas_klases.get('Videjs', 0)} vidēja, {lapas_klases.get('Zems', 0)} zema un {lapas_klases.get('Augsts', 0)} augsta līmeņa treniņa piemēri. "
            "Koks izvēlējās vairākuma klasi. Manuprāt, kļūda saistīta ar to, ka šajā grupā "
            "augstu rezultātu piemēru bija maz un koka noteikumi tos pietiekami neatšķīra."
        )
    else:
        kludas_teksts = "Testa datos kļūdainu prognožu nav."
    secinajums = "Modelis pārspēj bāzes līniju." if starpiba > 0 else "Modelis nepārspēj bāzes līniju."
    atskaite = f"""# Rezultāti

## 1. Datu kopas apraksts

Izmantoju [Student Performance Factors](https://www.kaggle.com/datasets/lainguyn123/student-performance-factors)
datu kopu no Kaggle. Tajā ir {statistika['sakuma']} rindas un {statistika['kolonnas']} kolonnas par skolēnu mācību paradumiem, apmeklējumu, ģimenes apstākļiem un eksāmena rezultātiem. Publicētājs ir Lai Ng.; licence — CC0.
[Pētījumā](https://www.mdpi.com/2078-2489/16/9/763) dati raksturoti kā sintētiski.

Modelis prognozē rezultāta līmeni: Zems (<65), Videjs (65–74), Augsts (>=75).
Šīs robežas izvēlējos projektam; tās nav oficiālas atzīmes.

## 2. Datu problēmas un tīrīšana

Trūkstošās vērtības atradu trīs kolonnās:

| Kolonna | Trūkstošās vērtības |
|---|---:|
| Teacher_Quality | {statistika['trukst'].get('Teacher_Quality', 0)} |
| Parental_Education_Level | {statistika['trukst'].get('Parental_Education_Level', 0)} |
| Distance_from_Home | {statistika['trukst'].get('Distance_from_Home', 0)} |

Kopā trūka {sum(statistika['trukst'].values())} vērtību; dažās rindās trūka vairāk nekā vienas vērtības.

- Izņemti {statistika['dublikati']} dublikāti un {statistika['nepilnas']} nepilnas rindas; citu iemeslu dēļ — 0.
- No {statistika['sakuma']} rindām palika {statistika['beigas']}.

Teksta vērtībām noņēmu atstarpes malās un pārbaudīju dublikātus. Nepilnās rindas izņēmu, jo tās veido nelielu daļu no datiem; tomēr to izņemšana var mainīt izlases sastāvu.
Rezultātu virs 100 skaits: {statistika['virs_100']}. Vērtību 101 atstāju, jo skalas maksimums nav zināms.
Oriģinālo CSV nemainīju.

## 3. Modelis un precizitāte

Izmantoju lēmumu koku: max_depth=5, min_samples_leaf=20, random_state=42.
Treniņam atvēlēju 80% ({len(X_train)} rindas), testam 20% ({len(X_test)} rindas), saglabājot klašu proporcijas.
Exam_Score izslēdzu no ievades, jo tas atklātu pareizo atbildi. Modelis mācās tikai no treniņa datiem.

| Rādītājs | Rezultāts |
|---|---:|
| Testa precizitāte | {precizitate:.2%} |
| Bāzes līnija | {bazes_precizitate:.2%} |
| Starpība | {starpiba:+.2f} procentpunkti |
| Līdzsvarotā precizitāte | {lidzsvarota:.2%} |

Bāzes līnija vienmēr izvēlas treniņā biežāko klasi — {y_train.mode().iloc[0]}.
{secinajums} Pareizo atbilžu skaita starpība ir {int((prognozes == y_test.to_numpy()).sum()) - int((bazes_prognozes == y_test.to_numpy()).sum()):+d} no {len(y_test)}.
Tas ir pamanāms ieguvums šajā testā, bet ar vienu sadalījumu nepietiek, lai novērtētu stabilitāti.
Augsts klasē pareizi atpazīti tikai {int(matrica[2, 2])} no {int(matrica[2].sum())} piemēriem.
Līdzsvarotā precizitāte katrai klasei dod vienādu svaru un labāk parāda šo trūkumu.

## 4. Divas svarīgākās kolonnas

{svariguma_teksts}

{skaidrojums}
Svarīgums rāda kolonnas devumu koka lēmumos, nevis pierāda cēloņsakarību.
Katras sākotnējās kolonnas kodēto pazīmju svarīgumus saskaitīju.

## 5. Kļūdaina prognoze

{kludas_teksts}

## 6. Kam modelis neder

Ar šo modeli nedrīkst izlikt reālu skolēnu atzīmes: dati ir sintētiski,
modelis kļūdās un īpaši slikti atpazīst augstus rezultātus.
Tas nav pārbaudīts Latvijas skolās.

## 7. Pašvērtējums

Man izdevās sagatavot datus un iegūt modeli, kas pārspēj bāzes līniju.
Neizdevās pietiekami labi atpazīt augstus rezultātus: pareizi prognozēti tikai {int(matrica[2, 2])} no {int(matrica[2].sum())} testa piemēriem.
Nākamreiz salīdzinātu trūkstošo vērtību aizpildīšanu ar rindu izņemšanu un pārbaudītu vairākus datu sadalījumus.
"""
    (MAPE / "rezultati.md").write_text(atskaite, encoding="utf-8")
    print(f"Treniņš: {len(X_train)}; tests: {len(X_test)}")
    print(f"Modelis: {precizitate:.2%} | Bāzes līnija: {bazes_precizitate:.2%}")
    print(f"Starpība: {starpiba:+.2f} procentpunkti. {secinajums}")
    print("Divas svarīgākās sākotnējās kolonnas:\n" + svariguma_teksts)
    print(kludas_teksts)
    print("Pilnā atskaite saglabāta rezultati.md.")


if __name__ == "__main__":
    main()

# Rezultāti

## 1. Datu kopas apraksts

Izmantoju Student Performance Factors (https://www.kaggle.com/datasets/lainguyn123/student-performance-factors) datu kopu no Kaggle. Tajā ir 6607 rindas un 20 kolonnas par skolēnu mācību paradumiem, apmeklējumu, ģimenes apstākļiem un eksāmena rezultātiem.

Modelis prognozē rezultāta līmeni: Zems (<65), Videjs (65–74), Augsts (>=75).
Šīs robežas izvēlējos projektam, tās nav oficiālas atzīmes.

## 2. Datu problēmas un tīrīšana

Trūkstošās vērtības atradu trīs kolonnās:
- 78 Teacher_Quality
- 90 Parental_Education_Level
- 67 Distance_from_Home

Kopā trūka 235 vērtību, dažās rindās trūka vairāk nekā vienas vērtības.

Teksta vērtībām noņēmu atstarpes malās un pārbaudīju dublikātus. Nepilnās rindas izņēmu, jo tās veido nelielu daļu no datiem, tomēr to izņemšana var mainīt izlases sastāvu.
Rezultātu virs 100 skaits - 1. Vērtību 101 atstāju, jo skalas maksimums nav zināms.

## 3. Modelis un precizitāte

Izmantoju lēmumu koku: max_depth=5, min_samples_leaf=20, random_state=42.
Treniņam atvēlēju 80% (5102 rindas), testam 20% (1276 rindas), saglabājot klašu proporcijas.
Exam_Score izslēdzu no ievades, jo tas atklātu pareizo atbildi. Modelis mācās tikai no treniņa datiem.

| Rādītājs | Rezultāts |
|---|---:|
| Testa precizitāte | 87.07% |
| Bāzes līnija | 76.18% |
| Starpība | +10.89 procentpunkti |
| Līdzsvarotā precizitāte | 60.63% |

Bāzes līnija vienmēr izvēlas treniņā biežāko klasi - Videjs.
Modelis pārspēj bāzes līniju. Pareizo atbilžu skaita starpība ir +139 no 1276.
Tas ir pamanāms ieguvums šajā testā, bet ar vienu sadalījumu nepietiek, lai novērtētu stabilitāti.
Augsts klasē pareizi atpazīti tikai 6 no 25 piemēriem.
Līdzsvarotā precizitāte katrai klasei dod vienādu svaru un labāk parāda šo trūkumu.

## 4. Divas svarīgākās kolonnas

- `Attendance`: 0.5621
- `Hours_Studied`: 0.3279

Attendance ir nodarbību apmeklējums. Tā nozīme šķiet loģiska, jo regulāra dalība nodarbībās var palīdzēt apgūt vielu. Hours_Studied ir mācībām veltītās stundas. Arī šī saistība šķiet loģiska, jo gatavošanās var palīdzēt sasniegt labāku rezultātu.
Svarīgums rāda kolonnas devumu koka lēmumos, nevis pierāda cēloņsakarību.
Katras sākotnējās kolonnas kodēto pazīmju svarīgumus saskaitīju.

## 5. Kļūdaina prognoze

Oriģinālā CSV rinda **1101** (galvene ir 1. rinda). Patiesā klase: **Augsts**; prognoze: **Videjs**.

| Kolonna | Vērtība |
|---|---|
| Hours_Studied | 22 |
| Attendance | 75 |
| Parental_Involvement | Medium |
| Access_to_Resources | Low |
| Extracurricular_Activities | Yes |
| Sleep_Hours | 5 |
| Previous_Scores | 66 |
| Motivation_Level | Low |
| Internet_Access | Yes |
| Tutoring_Sessions | 2 |
| Family_Income | Low |
| Teacher_Quality | Medium |
| School_Type | Public |
| Peer_Influence | Positive |
| Physical_Activity | 2 |
| Learning_Disabilities | No |
| Parental_Education_Level | High School |
| Distance_from_Home | Far |
| Gender | Male |
| Exam_Score | 80 |
| Avota_rinda | 1101 |
| Performance_Level | Augsts |

Koka gala lapā, kurā nonāca šis piemērs, bija 101 vidēja, 15 zema un 2 augsta līmeņa treniņa piemēri. Koks izvēlējās vairākuma klasi. Manuprāt, kļūda saistīta ar to, ka šajā grupā augstu rezultātu piemēru bija maz un koka noteikumi tos pietiekami neatšķīra.

## 6. Kam modelis neder

Ar šo modeli nedrīkst izlikt reālu skolēnu atzīmes - dati ir sintētiski, modelis kļūdās un īpaši slikti atpazīst augstus rezultātus.

## 7. Pašvērtējums

Man izdevās sagatavot datus un iegūt modeli, kas pārspēj bāzes līniju.
Neizdevās pietiekami labi atpazīt augstus rezultātus: pareizi prognozēti tikai 6 no 25 testa piemēriem.
Nākamreiz salīdzinātu trūkstošo vērtību aizpildīšanu ar rindu izņemšanu un pārbaudītu vairākus datu sadalījumus.

# Student Performance

Projektā prognozēju skolēna eksāmena rezultāta līmeni, izmantojot Student Performance Factors datu kopu un lēmumu koku.
Vispirms iztīru datus, pēc tam apmācu modeli un salīdzinu tā precizitāti ar bāzes līniju.

## Nepieciešamais

- Python 3.13
- Bibliotēkas `pandas` 3.1.1 un `scikit-learn` 1.9.1. Instalēšanas komandā iekļautas arī pārbaudītās atkarību versijas.

## Palaišana

PowerShell terminālī izpildu šīs komandas:

```powershell
cd D:\Student-Performance
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install pandas==3.1.1 scikit-learn==1.9.1
.\.venv\Scripts\python.exe -X utf8 01_tirisana.py
.\.venv\Scripts\python.exe -X utf8 02_modelis.py
```

Pirmais skripts saglabā tīros datus failā `tirs.csv`. Otrais apmāca modeli un saglabā rezultātus failā `rezultati.md`.

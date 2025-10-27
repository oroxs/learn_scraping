"""
DEMO 1: Web Scraping Sederhana
Target: https://finint-sample.pages.dev/
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import json
from fuzzywuzzy import fuzz, process

# ========================================== 
# STEP 1: SCRAPE DATA
# ==========================================
print("🌐 Mengambil data dari website...")

url = "https://finint-sample.pages.dev/"

# Request ke website
response = requests.get(url)
print(f"Status: {response.status_code}")

# Parse HTML
soup = BeautifulSoup(response.content, 'html.parser')

# ==========================================
# STEP 2: EXTRACT DATA DARI TABLE
# ==========================================
print("\n📊 Mengekstrak data dari tabel...")

# Cari table
table = soup.find('table', class_='bank-list')

# Extract data dari setiap row
banks = []
rows = table.find_all('tr')[1:]  # Skip header row

for row in rows:
    cols = row.find_all('td')
    
    if len(cols) >= 7:
        bank = {
            'nama': cols[0].text.strip(),
            'jenis': cols[1].text.strip(),
            'izin': cols[2].text.strip(),
            'tanggal_izin': cols[3].text.strip(),
            'npl': cols[4].text.strip(),
            'car': cols[5].text.strip(),
            'alamat': cols[6].text.strip(),
        }
        banks.append(bank)

print(f"Berhasil extract {len(banks)} bank")

# ==========================================
# STEP 3: CONVERT KE DATAFRAME
# ==========================================
df = pd.DataFrame(banks)

print("\n📋 Preview data:")
print(df.head())

print(f"\nTotal data: {len(df)} rows")

# ==========================================
# STEP 3.5: DATA CLEANING
# ==========================================
print("\n🧹 Melakukan data cleaning...")

# 1. Hapus duplikat berdasarkan nama bank
df = df.drop_duplicates(subset=['nama'], keep='first')
print(f"  ✓ Duplikat dihapus")

# 2. Hapus baris dengan missing values di kolom penting
df = df.dropna(subset=['nama', 'jenis', 'izin'])
print(f"  ✓ Baris dengan data kosong dihapus")

# 3. Clean whitespace dan karakter aneh
for col in df.columns:
    if df[col].dtype == 'object':
        df[col] = df[col].str.strip()
        df[col] = df[col].str.replace(r'\s+', ' ', regex=True)
print(f"  ✓ Whitespace dibersihkan")

# 4. Standardisasi format persentase (NPL dan CAR)
def clean_percentage(value):
    if pd.isna(value):
        return None
    value = str(value).replace('%', '').replace(',', '.').strip()
    try:
        return float(value)
    except:
        return None

df['npl_cleaned'] = df['npl'].apply(clean_percentage)
df['car_cleaned'] = df['car'].apply(clean_percentage)
print(f"  ✓ Format persentase distandarisasi")

# 5. Standardisasi jenis bank dengan fuzzy matching
jenis_standard = ['Bank Umum', 'BPR', 'Bank Syariah', 'Bank Asing']
def standardize_jenis(jenis):
    if pd.isna(jenis):
        return jenis
    match, score = process.extractOne(jenis, jenis_standard, scorer=fuzz.ratio)
    if score >= 70:  # threshold similarity 70%
        return match
    return jenis

df['jenis_standardized'] = df['jenis'].apply(standardize_jenis)
print(f"  ✓ Jenis bank distandarisasi dengan fuzzy matching")

# 6. Deteksi potential duplicates dengan fuzzy matching
print("\n🔍 Mendeteksi potential duplicate dengan fuzzy matching...")
potential_duplicates = []
nama_list = df['nama'].tolist()

for idx, nama in enumerate(nama_list):
    matches = process.extract(nama, nama_list, scorer=fuzz.token_sort_ratio, limit=5)
    for match, score in matches:
        if match != nama and score >= 85:  # threshold 85% untuk similarity
            potential_duplicates.append({
                'nama_1': nama,
                'nama_2': match,
                'similarity_score': score
            })

if potential_duplicates:
    print(f"  ⚠ Ditemukan {len(potential_duplicates)} potential duplicate")
else:
    print(f"  ✓ Tidak ada potential duplicate")

print(f"\n✅ Data cleaning selesai! Total data: {len(df)} rows")

# ==========================================
# STEP 4: SAVE KE CSV
# ==========================================
filename = f"bank_data.csv"
df.to_csv(filename, index=False, encoding='utf-8-sig')

print(f"\n💾 Data disimpan ke: {filename}")

# ==========================================
# STEP 5: SIMPLE LOGGING (JSON FILE)
# ==========================================
log = {
    'url': url,
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'total_data': len(banks),
    'file_saved': filename
}

# Simpan ke file JSON
log_filename = 'scraping_log.json'
with open(log_filename, 'w', encoding='utf-8') as f:
    json.dump(log, f, indent=2, ensure_ascii=False)

print("\n📝 Log:")
for key, value in log.items():
    print(f"  {key}: {value}")

print(f"\n💾 Log disimpan ke: {log_filename}")

print("\n✅ Udah!")
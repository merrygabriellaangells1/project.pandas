import pandas as pd

df = pd.read_csv("jabar.csv")
df.head()
df_2019 = df[df['tahun'] == 2019]
df_2019
df[df['jumlah_penderita_dm'] > 100000]
df.sort_values('jumlah_penderita_dm', ascending=False)
df.sort_values(['tahun', 'jumlah_penderita_dm'], ascending=[True, False])
df_2019.nlargest(10, 'jumlah_penderita_dm')
df[df['nama_kabupaten_kota'].str.upper() == "KABUPATEN BOGOR"]
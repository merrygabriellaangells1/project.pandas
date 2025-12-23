from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
import os
import io

app = Flask(__name__)
app.secret_key = "kunci123"

DB_NAME = "jabar_dm.db"

# =========================
# DATABASE
# =========================
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    df = pd.read_csv("jabar.csv")
    df.to_sql("penderita_dm", conn, if_exists="replace", index=False)
    conn.close()

def load_df():
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM penderita_dm", conn)
    conn.close()
    return df

def get_all_data():
    conn = get_db()
    data = conn.execute(
        "SELECT rowid, * FROM penderita_dm ORDER BY tahun DESC"
    ).fetchall()
    conn.close()
    return data

if not os.path.exists(DB_NAME):
    init_db()

# =========================
# HOME
# =========================
@app.route("/")
def index():
    return render_template("index.html")

# =========================
# CRUD MASTER
# =========================
@app.route("/data")
def data_list():
    return render_template("data_list.html", data=get_all_data())

@app.route("/data/tambah", methods=["GET", "POST"])
def data_tambah_page():
    if request.method == "POST":
        kab = request.form["kabupaten"]
        jml = int(request.form["jumlah"])
        thn = int(request.form["tahun"])

        conn = get_db()
        conn.execute("""
            INSERT INTO penderita_dm
            (nama_kabupaten_kota, jumlah_penderita_dm, tahun)
            VALUES (?, ?, ?)
        """, (kab, jml, thn))
        conn.commit()
        conn.close()

        flash("Data berhasil ditambahkan")
        return redirect(url_for("data_list"))

    return render_template("data_tambah.html")

@app.route("/data/edit/<int:id>", methods=["GET", "POST"])
def data_edit(id):
    conn = get_db()

    if request.method == "POST":
        kab = request.form["kabupaten"]
        jml = int(request.form["jumlah"])
        thn = int(request.form["tahun"])

        conn.execute("""
            UPDATE penderita_dm
            SET nama_kabupaten_kota = ?,
                jumlah_penderita_dm = ?,
                tahun = ?
            WHERE id = ?
        """, (kab, jml, thn, id))

        conn.commit()
        conn.close()

        flash("Data berhasil diperbarui")
        return redirect(url_for("data_list"))

    # GET → ambil data lama
    data = conn.execute(
        "SELECT * FROM penderita_dm WHERE id = ?",
        (id,)
    ).fetchone()

    conn.close()
    return render_template("data_edit.html", data=data)


@app.route("/data/hapus/<int:id>")
def data_hapus(id):
    conn = get_db()
    conn.execute("DELETE FROM penderita_dm WHERE rowid=?", (id,))
    conn.commit()
    conn.close()
    flash("Data berhasil dihapus")
    return redirect(url_for("data_list"))

# =========================
# SOAL A
# =========================
@app.route("/no1")
def no1():
    df = load_df()

    buffer = io.StringIO()
    df.info(buf=buffer)

    return render_template(
        "no1.html",
        data=get_all_data(),
        head=df.head().to_html(index=False),
        tail=df.tail().to_html(index=False),
        info=buffer.getvalue(),
        describe=df.describe().to_html()
    )

# =========================
# SOAL B
# =========================
@app.route("/no2")
def no2():
    df = load_df()

    df_2019 = df[df["tahun"] == 2019]
    lebih_100k = df[df["jumlah_penderita_dm"] > 100000]
    top10 = df_2019.nlargest(10, "jumlah_penderita_dm")

    return render_template(
        "no2.html",
        data=get_all_data(),
        df_2019=df_2019.to_html(index=False),
        lebih_100k=lebih_100k.to_html(index=False),
        top10=top10.to_html(index=False)
    )

# =========================
# SOAL C
# =========================
@app.route("/no3")
def no3():
    df = load_df()

    total_per_tahun = df.groupby("tahun")["jumlah_penderita_dm"].sum().reset_index()
    rata_per_kab = df.groupby("nama_kabupaten_kota")["jumlah_penderita_dm"].mean().reset_index()

    def kategori(x):
        if x < 50000:
            return "Rendah"
        elif x < 100000:
            return "Sedang"
        return "Tinggi"

    df["kategori_dm"] = df["jumlah_penderita_dm"].apply(kategori)

    return render_template(
        "no3.html",
        data=get_all_data(),
        total_per_tahun=total_per_tahun.to_html(index=False),
        rata_per_kab=rata_per_kab.head(10).to_html(index=False),
        kategori=df.head(10).to_html(index=False)
    )

# =========================
# SOAL D (GRAFIK)
# =========================
@app.route("/no4")
def no4():
    df = load_df()
    os.makedirs("static/grafik", exist_ok=True)

    # Bar 2019
    df_2019 = df[df["tahun"] == 2019]
    plt.figure(figsize=(10,5))
    plt.bar(df_2019["nama_kabupaten_kota"], df_2019["jumlah_penderita_dm"])
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig("static/grafik/bar2019.png")
    plt.close()

    # Line total per tahun
    total = df.groupby("tahun")["jumlah_penderita_dm"].sum().reset_index()
    plt.figure()
    plt.plot(total["tahun"], total["jumlah_penderita_dm"], marker="o")
    plt.grid()
    plt.savefig("static/grafik/line.png")
    plt.close()

    return render_template("no4.html", data=get_all_data())

# =========================
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

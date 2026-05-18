from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import func

app = Flask(__name__)

# konfigurasi database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventaris.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# tabel barang
class Barang(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    nomor = db.Column(db.String(100))

    unit = db.Column(db.String(100))

    nama = db.Column(db.String(100))

    kategori = db.Column(db.String(100))

    ruangan = db.Column(db.String(100))

    status = db.Column(db.String(50))

    jumlah = db.Column(db.Integer)

    tanggal = db.Column(db.DateTime, default=datetime.utcnow)

# membuat database otomatis
with app.app_context():
    db.create_all()

# membuat nomor inventaris otomatis
def generate_nomor(nama_barang, unit):
    now = datetime.now()

    tahun = now.year
    bulan = now.strftime("%m")

    # kode barang
    kode_barang = nama_barang[:3].upper()

    # kode unit
    if unit.upper() == "BANGDIS":
        kode_unit = "BGDS"
    else:
        kode_unit = unit[:3].upper()

    data_terakhir = Barang.query.order_by(
        Barang.id.desc()
    ).first()

    if data_terakhir:

        nomor_lama = int(
            data_terakhir.nomor.split('-')[-1]
        )

        nomor_baru = nomor_lama + 1

    else:

        nomor_baru = 1

    return f"{kode_unit}-{kode_barang}-{bulan}-{tahun}-{nomor_baru:04d}"
    tahun = datetime.now().year

    # mengambil 3 huruf awal nama barang
    kode = nama_barang[:3].upper()

    data_terakhir = Barang.query.order_by(Barang.id.desc()).first()

    if data_terakhir:

        nomor_lama = int(data_terakhir.nomor.split('-')[-1])

        nomor_baru = nomor_lama + 1

    else:

        nomor_baru = 1

    return f"{kode}-{tahun}-{nomor_baru:04d}"

# halaman utama
@app.route('/')
def index():

    keyword = request.args.get('keyword')

    if keyword:
        data = Barang.query.filter(
            Barang.nama.like(f'%{keyword}%')
        ).all()
    else:
        data = Barang.query.all()

    total_barang = Barang.query.count()

    total_jumlah = db.session.query(
        func.sum(Barang.jumlah)
    ).scalar()

    if total_jumlah is None:
        total_jumlah = 0

    return render_template(
        'index.html',
        data=data,
        total_barang=total_barang,
        total_jumlah=total_jumlah
    )

# tambah barang
@app.route('/tambah', methods=['GET', 'POST'])
def tambah():
    if request.method == 'POST':

        barang = Barang(
            nomor=generate_nomor(
                 request.form['nama'],
                 request.form['unit']
            ),

            unit=request.form['unit'],

            nama=request.form['nama'],

            kategori=request.form['kategori'],

            ruangan=request.form['ruangan'],

            status=request.form['status'],

            jumlah=request.form['jumlah']
            )

        db.session.add(barang)
        db.session.commit()

        return redirect('/')

    return render_template('tambah.html')

# edit barang
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    barang = Barang.query.get_or_404(id)

    if request.method == 'POST':
        barang.nama = request.form['nama']
        barang.jumlah = request.form['jumlah']

        db.session.commit()

        return redirect('/')

    return render_template('edit.html', barang=barang)

# hapus barang
@app.route('/hapus/<int:id>')
def hapus(id):

    barang = Barang.query.get_or_404(id)

    db.session.delete(barang)
    db.session.commit()

    return redirect('/')

# menjalankan server
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
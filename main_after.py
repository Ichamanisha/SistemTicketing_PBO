from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
import sqlite3

console = Console()

# DATABASE
def setup_database():
    with sqlite3.connect("pemesanan_tiket.db") as con:
        cur = con.cursor()

        # TABLE KONSER
        cur.execute("""
        CREATE TABLE IF NOT EXISTS konser (
            id_konser TEXT PRIMARY KEY,
            nama_acara TEXT,
            tanggal TEXT,
            lokasi TEXT,
            kuota_reguler INTEGER,
            kuota_vip INTEGER
        )
        """)

        # TABLE PELANGGAN
        cur.execute("""
        CREATE TABLE IF NOT EXISTS pelanggan (
            id_pelanggan TEXT PRIMARY KEY,
            nama TEXT,
            email TEXT
        )
        """)

        # TABLE PESANAN
        cur.execute("""
        CREATE TABLE IF NOT EXISTS pesanan (
            id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pelanggan TEXT,
            id_konser TEXT,
            jenis_tiket TEXT,
            harga INTEGER,
            FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id_pelanggan),
            FOREIGN KEY (id_konser) REFERENCES konser(id_konser)
        )
        """)

setup_database()

# ENCAPSULATION & INHERITANCE
class Tiket:
    def __init__(self, id_tiket, harga, deskripsi="Tiket Umum"):
        self._id_tiket = id_tiket 
        self._harga = harga       
        self.deskripsi = deskripsi
    
    def get_harga(self):
        return self._harga

    def tampilkan_info(self):
        return f"ID: {self._id_tiket}, Harga: Rp{self._harga:,}, Jenis: {self.deskripsi}"

class TiketReguler(Tiket):
    def __init__(self, id_tiket):
        super().__init__(id_tiket, harga=500000, deskripsi="REGULER (Area Umum)")
    
    # POLYMORPHISM
    def tampilkan_info(self):
        info = super().tampilkan_info()
        return f"{info} | Akses: Normal"

class TiketVIP(Tiket):
    def __init__(self, id_tiket):
        super().__init__(id_tiket, harga=1800000, deskripsi="VIP (Area Eksklusif)")
        self.fasilitas = "Akses Lounge & Jalur Cepat"

    # POLYMORPHISM
    def tampilkan_info(self):
        info = super().tampilkan_info()
        return f"{info} | Fasilitas: {self.fasilitas}"

# CLASS PELANGGAN
class Pelanggan:
    def __init__(self, id_pelanggan, nama, email):
        self.id_pelanggan = id_pelanggan
        self.nama = nama
        self.email = email

# CLASS KONSER
class Konser:
    def __init__(self, id_konser, nama, tanggal, lokasi, reguler, vip):
        self.id_konser = id_konser
        self.nama = nama
        self.tanggal = tanggal
        self.lokasi = lokasi
        self.reguler = reguler
        self.vip = vip

# SISTEM CRUD
class SistemPemesanan:
    def __init__(self):
        self.transaksi_id = 10001

    # CRUD KONSER
    def tambah_konser(self):
        id_konser = Prompt.ask("ID Konser            ")
        nama = Prompt.ask("Nama Acara           ")
        tanggal = Prompt.ask("Tanggal (YYYY-MM-DD) ")
        lokasi = Prompt.ask("Lokasi               ")
        reguler = int(Prompt.ask("Kuota Reguler        "))
        vip = int(Prompt.ask("Kuota VIP            "))
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute("INSERT INTO konser VALUES (?, ?, ?, ?, ?, ?)", 
                        (id_konser, nama, tanggal, lokasi, reguler, vip))
            con.commit()
        console.print("[bold green]✅ Konser berhasil ditambahkan![/bold green]")

    def tampil_konser(self):
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM konser")
            data = cur.fetchall()

        table = Table(title="Daftar Konser", header_style="bold white on green")
        for h in ["ID", "Nama Acara", "Tanggal", "Lokasi", "Reguler", "VIP"]:
            table.add_column(h, justify="center")
        for row in data:
            table.add_row(*map(str, row))
        console.print(table)

    def update_konser(self):
        self.tampil_konser()
        id_konser = Prompt.ask("Masukkan ID konser yang ingin diupdate")
        kolom = Prompt.ask("Kolom yang ingin diubah (nama acara/tanggal/lokasi/kuota reguler/kuota vip)")
        nilai = Prompt.ask("Nilai baru")
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute(f"UPDATE konser SET {kolom} = ? WHERE id_konser = ?", (nilai, id_konser))
            con.commit()
        console.print("[bold yellow]✏️  Data konser berhasil diupdate![/bold yellow]")

    def hapus_konser(self):
        self.tampil_konser()
        id_konser = Prompt.ask("Masukkan ID konser yang akan dihapus")
        if Confirm.ask("Yakin ingin menghapus konser ini?"):
            with sqlite3.connect("pemesanan_tiket.db") as con:
                cur = con.cursor()
                cur.execute("DELETE FROM konser WHERE id_konser = ?", (id_konser,))
                con.commit()
            console.print("[bold red]🗑️  Konser dihapus![/bold red]")

    # CRUD PELANGGAN
    def tambah_pelanggan(self):
        id_p = Prompt.ask("ID Pelanggan   ")
        nama = Prompt.ask("Nama Pelanggan ")
        email = Prompt.ask("Email          ")
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute("INSERT INTO pelanggan VALUES (?, ?, ?)", (id_p, nama, email))
            con.commit()
        console.print("[bold green]✅ Pelanggan berhasil ditambahkan![/bold green]")

    def tampil_pelanggan(self):
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM pelanggan")
            data = cur.fetchall()

        table = Table(title="Daftar Pelanggan", header_style="bold white on green")
        for h in ["ID", "Nama", "Email"]:
            table.add_column(h)
        for row in data:
            table.add_row(*map(str, row))
        console.print(table)
    
    def update_pelanggan(self):
        self.tampil_pelanggan()
        id_p = Prompt.ask("Masukkan ID pelanggan yang ingin diupdate")
        kolom = Prompt.ask("Kolom yang ingin diubah (nama/email)")
        nilai = Prompt.ask("Nilai baru")
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute(f"UPDATE pelanggan SET {kolom} = ? WHERE id_pelanggan = ?", (nilai, id_p))
            con.commit()
        console.print("[bold yellow]✏️  Data pelanggan berhasil diupdate![/bold yellow]")

    def hapus_pelanggan(self):
        self.tampil_pelanggan()
        id_p = Prompt.ask("Masukkan ID pelanggan yang ingin dihapus")
        if Confirm.ask("Yakin ingin dihapus?"):
            with sqlite3.connect("pemesanan_tiket.db") as con:
                cur = con.cursor()
                cur.execute("DELETE FROM pelanggan WHERE id_pelanggan = ?", (id_p,))
                con.commit()
            console.print("[bold red]🗑️  Pelanggan dihapus![/bold red]")

    # PEMESANAN POLYMORPHISM
    def pesan_tiket(self):
        self.tampil_konser()
        id_p = Prompt.ask("Masukkan ID Pelanggan     ")
        id_k = Prompt.ask("Masukkan ID Konser        ")
        jenis = Prompt.ask("Jenis Tiket (REGULER/VIP) ").upper()

        if jenis == "REGULER":
            tiket = TiketReguler(self.transaksi_id)
        elif jenis == "VIP":
            tiket = TiketVIP(self.transaksi_id)
        else:
            console.print("[bold red]Jenis tiket tidak valid![/bold red]")
            return
        
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute("""
                INSERT INTO pesanan (id_pelanggan, id_konser, jenis_tiket, harga)
                VALUES (?, ?, ?, ?)
            """, (id_p, id_k, jenis, tiket.get_harga()))
            con.commit()

        console.print(Panel.fit(
            f"[bold green]✅ PEMESANAN BERHASIL![/bold green]\n"
            f"{tiket.tampilkan_info()}",
            title="Tiket Dipesan",
            border_style="green"
        ))
        self.transaksi_id += 1
    
    def tampil_pesanan(self):
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute("""
                SELECT p.id_transaksi, pl.nama, k.nama_acara, p.jenis_tiket, p.harga
                FROM pesanan p
                JOIN pelanggan pl ON p.id_pelanggan = pl.id_pelanggan
                JOIN konser k ON p.id_konser = k.id_konser
            """)
            data = cur.fetchall()

        table = Table(title="Daftar Pesanan", header_style="bold white on green")
        for h in ["ID Transaksi", "Pelanggan", "Konser", "Jenis Tiket", "Harga"]:
            table.add_column(h)
        for row in data:
            table.add_row(*map(str, row))
        console.print(table)

    def update_pesanan(self):
        self.tampil_pesanan()
        id_trans = Prompt.ask("Masukkan ID Transaksi yang ingin diupdate")
        kolom = Prompt.ask("Kolom yang ingin diubah (jenis_tiket/harga)")
        nilai = Prompt.ask("Nilai baru")
        with sqlite3.connect("pemesanan_tiket.db") as con:
            cur = con.cursor()
            cur.execute(f"UPDATE pesanan SET {kolom} = ? WHERE id_transaksi = ?", (nilai, id_trans))
            con.commit()
        console.print("[bold yellow]✏️  Pesanan berhasil diupdate![/bold yellow]")
    
    def hapus_pesanan(self):
        self.tampil_pesanan()
        id_trans = Prompt.ask("Masukkan ID Transaksi yang akan dihapus")
        if Confirm.ask("Yakin ingin menghapus pesanan ini?"):
            with sqlite3.connect("pemesanan_tiket.db") as con:
                cur = con.cursor()
                cur.execute("DELETE FROM pesanan WHERE id_transaksi = ?", (id_trans,))
                con.commit()
            console.print("[bold red]🗑️  Pesanan berhasil dihapus![/bold red]")

# MENU
def main():
    sistem = SistemPemesanan()
    while True:
        console.print("\n")
        console.rule("[bold green]SISTEM PEMESANAN TIKET KONSER[/bold green]")
        console.print(
            "[bold cyan]1.[/bold cyan] Kelola Konser\n"
            "[bold cyan]2.[/bold cyan] Kelola Pelanggan\n"
            "[bold cyan]3.[/bold cyan] Kelola Pesanan\n"
            "[bold cyan]4.[/bold cyan] Keluar"
        )

        pilih = Prompt.ask("Pilih menu utama")

        # MENU KONSER
        if pilih == "1":
            while True:
                console.rule("\n[bold green]MENU KONSER[/bold green]")
                console.print(
                    "1. Tambah Konser\n"
                    "2. Tampil Konser\n"
                    "3. Update Konser\n"
                    "4. Hapus Konser\n"
                    "5. Kembali"
                )
                sub = Prompt.ask("Pilih opsi konser")
                if sub == "1":
                    sistem.tambah_konser()
                elif sub == "2":
                    sistem.tampil_konser()
                elif sub == "3":
                    sistem.update_konser()
                elif sub == "4":
                    sistem.hapus_konser()
                elif sub == "5":
                    break
                else:
                    console.print("[red]Pilihan tidak valid![/red]")

        # MENU PELANGGAN
        elif pilih == "2":
            while True:
                console.rule("\n[bold green]MENU PELANGGAN[/bold green]")
                console.print(
                    "1. Tambah Pelanggan\n"
                    "2. Tampil Pelanggan\n"
                    "3. Update Pelanggan\n"
                    "4. Hapus Pelanggan\n"
                    "5. Kembali"
                )
                sub = Prompt.ask("Pilih opsi pelanggan")
                if sub == "1":
                    sistem.tambah_pelanggan()
                elif sub == "2":
                    sistem.tampil_pelanggan()
                elif sub == "3":
                    sistem.update_pelanggan()
                elif sub == "4":
                    sistem.hapus_pelanggan()
                elif sub == "5":
                    break
                else:
                    console.print("[red]Pilihan tidak valid![/red]")

        # MENU PESANAN
        elif pilih == "3":
            while True:
                console.rule("\n[bold green]MENU PESANAN[/bold green]")
                console.print(
                    "1. Pesan Tiket\n"
                    "2. Tampil Pesanan\n"
                    "3. Hapus Pesanan\n"
                    "4. Kembali"
                )
                sub = Prompt.ask("Pilih opsi pesanan")
                if sub == "1":
                    sistem.pesan_tiket()
                elif sub == "2":
                    sistem.tampil_pesanan()
                elif sub == "3":
                    sistem.hapus_pesanan()
                elif sub == "4":
                    break
                else:
                    console.print("[red]Pilihan tidak valid![/red]")

        # KELUAR SISTEM
        elif pilih == "4":
            console.print("[bold red]Keluar dari sistem...[/bold red]")
            break
        else:
            console.print("[red]Pilihan tidak valid![/red]")

if __name__ == "__main__":
    main()

console.rule("[bold green]SELESAI[/bold green]")
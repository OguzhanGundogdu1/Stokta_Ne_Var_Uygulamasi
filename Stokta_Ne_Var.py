import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date, timedelta
import calendar 
try:
    from tkcalendar import DateEntry
except ImportError:
    messagebox.showerror("Eksik Kütüphane", 
                         "Lütfen 'tkcalendar' kütüphanesini kurun.\n"
                         "Komut satırına 'pip install tkcalendar' yazın.")
    exit()

class ListboxHoverManager:
    """Listbox öğeleri için bir hover efekti yöneticisi."""
    def __init__(self, listbox):
        self.listbox = listbox
        self.last_hovered_index = -1
        try:
            self.default_bg = self.listbox.cget('background')
        except:
            self.default_bg = "white"
        self.hover_bg = "#e0f0ff" 

        self.listbox.bind("<Motion>", self.on_hover)
        self.listbox.bind("<Leave>", self.on_leave)

    def on_hover(self, event):
        try:
            if self.last_hovered_index != -1:
                self.listbox.itemconfig(self.last_hovered_index, bg=self.default_bg)
            current_index = self.listbox.nearest(event.y)
            if current_index != -1 and self.listbox.get(current_index): 
                self.listbox.itemconfig(current_index, bg=self.hover_bg)
                self.last_hovered_index = current_index
            else:
                self.last_hovered_index = -1
        except tk.TclError:
            self.last_hovered_index = -1 

    def on_leave(self, event):
        try:
            if self.last_hovered_index != -1:
                self.listbox.itemconfig(self.last_hovered_index, bg=self.default_bg)
            self.last_hovered_index = -1
        except tk.TclError:
            pass

class DepoUygulamasi:
    def __init__(self, master):
        self.master = master
        master.title("Toptancı Depo Yönetim Sistemi")
        master.state('zoomed') 

        self.conn = sqlite3.connect('depo.db')
        self.cursor = self.conn.cursor()
        self.veritabani_kur()

        self.ana_cerceve = ttk.Frame(master, padding="10")
        self.ana_cerceve.pack(fill='both', expand=True)
        
        ttk.Label(self.ana_cerceve, text="Depo İşlemleri").pack(pady=20) 

        ttk.Button(self.ana_cerceve, text="Ürün Ekle / Stok Girişi", command=self.stok_ekle_arayuzu, width=30).pack(pady=10)
        ttk.Button(self.ana_cerceve, text="Ürün Listele / Ara", command=self.urun_listele_arayuzu, width=30).pack(pady=10)
        ttk.Button(self.ana_cerceve, text="Ürün Eksilt", command=self.urun_eksilt_arayuzu, width=30).pack(pady=10)
        ttk.Button(self.ana_cerceve, text="Bildirimler", command=self.bildirimleri_goster, width=30).pack(pady=10)
        ttk.Button(self.ana_cerceve, text="Çıkış", command=master.quit, width=30).pack(pady=40)

    def center_window(self, window, width, height):
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')

    def veritabani_kur(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS urunler (
                id INTEGER PRIMARY KEY,
                barkod TEXT NOT NULL, 
                isim TEXT NOT NULL,
                alis_fiyati REAL,
                stt TEXT,
                depo_konumu TEXT,
                adet INTEGER NOT NULL
            )
        """)
        self.conn.commit()
    
    def __del__(self):
        try: self.conn.close()
        except: pass
        
    def set_focus_to_search_liste(self):
        self.arama_giris_liste.focus_set()

    def set_focus_to_search_eksilt(self):
        self.arama_giris_eksilt.focus_set()

    def stok_ekle_arayuzu(self):
        try: self.ekle_pencere.destroy()
        except: pass
        self.ekle_pencere = tk.Toplevel(self.master)
        self.ekle_pencere.title("Ürün Ekle / Stok Girişi")
        self.center_window(self.ekle_pencere, 600, 450)
        frame = ttk.Frame(self.ekle_pencere, padding="10")
        frame.pack(fill='both', expand=True)
        row_num = 0
        
        ttk.Label(frame, text="Barkod:").grid(row=row_num, column=0, sticky="w", pady=5)
        self.barkod_giris = ttk.Entry(frame, width=30)
        self.barkod_giris.grid(row=row_num, column=1, pady=5)
        self.barkod_giris.bind("<Return>", self.barkod_girildi_stok_ekle)
        row_num += 1
        
        ttk.Label(frame, text="Ürün Adı:").grid(row=row_num, column=0, sticky="w", pady=5)
        self.isim_giris = ttk.Entry(frame, width=30)
        self.isim_giris.grid(row=row_num, column=1, pady=5)
        self.isim_giris.config(state="disabled") 
        self.isim_giris.bind("<Return>", lambda e: self.adet_giris.focus())
        row_num += 1
        
        ttk.Label(frame, text="Eklenecek Adet (Zorunlu):").grid(row=row_num, column=0, sticky="w", pady=5)
        self.adet_giris = ttk.Entry(frame, width=30)
        self.adet_giris.insert(0, "1")
        self.adet_giris.grid(row=row_num, column=1, pady=5)
        self.adet_giris.bind("<Return>", lambda e: self.fiyat_giris.focus())
        row_num += 1
        
        ttk.Label(frame, text="Birim Alış Fiyatı (Opsiyonel):").grid(row=row_num, column=0, sticky="w", pady=5)
        self.fiyat_giris = ttk.Entry(frame, width=30)
        self.fiyat_giris.grid(row=row_num, column=1, pady=5)
        self.fiyat_giris.bind("<Return>", lambda e: self.konum_giris.focus())
        row_num += 1
        
        ttk.Label(frame, text="STT (Opsiyonel):").grid(row=row_num, column=0, sticky="w", pady=5)
        stt_frame = ttk.Frame(frame)
        stt_frame.grid(row=row_num, column=1, sticky="w")
        self.stt_giris = DateEntry(stt_frame, width=12, date_pattern='dd-mm-yyyy',
                                   selectmode='day', locale='tr_TR')
        self.stt_giris.pack(side='left')
        
        self.stt_tarihsiz_var = tk.BooleanVar()
        self.stt_tarihsiz_check = ttk.Checkbutton(stt_frame, text="Tarihsiz",
                                                  variable=self.stt_tarihsiz_var,
                                                  command=self.toggle_stt_giris)
        self.stt_tarihsiz_check.pack(side='left', padx=5)
        row_num += 1
        
        ttk.Label(frame, text="Depo Konumu (Opsiyonel):").grid(row=row_num, column=0, sticky="w", pady=5)
        self.konum_giris = ttk.Entry(frame, width=30)
        self.konum_giris.grid(row=row_num, column=1, pady=5)
        self.konum_giris.bind("<Return>", self.stok_kaydet)
        row_num += 1
        
        ttk.Button(frame, text="Stoğa Ekle/Kaydet", command=self.stok_kaydet).grid(row=row_num, column=0, columnspan=2, pady=20)
        self.barkod_giris.focus()

    def toggle_stt_giris(self):
        if self.stt_tarihsiz_var.get():
            self.stt_giris.config(state="disabled")
        else:
            self.stt_giris.config(state="normal")

    def barkod_girildi_stok_ekle(self, event=None):
        barkod = self.barkod_giris.get().strip()
        if not barkod: return
        try:
            self.cursor.execute("SELECT isim FROM urunler WHERE barkod = ? LIMIT 1", (barkod,))
            sonuc = self.cursor.fetchone()
            
            self.isim_giris.config(state="normal")
            self.isim_giris.delete(0, tk.END)
            
            if sonuc:
                self.isim_giris.insert(0, sonuc[0])
                self.isim_giris.config(state="disabled")
                self.adet_giris.focus()
                self.adet_giris.select_range(0, 'end')
            else:
                messagebox.showinfo("Yeni Ürün", "Barkod veritabanında bulunamadı.\nLütfen bu YENİ ürünün adını girin.", parent=self.ekle_pencere)
                self.isim_giris.config(state="normal")
                self.isim_giris.focus()
        except Exception as e:
            messagebox.showerror("Veritabanı Hatası", f"Barkod aranırken hata: {e}", parent=self.ekle_pencere)

    def stok_kaydet(self, event=None):
        barkod = self.barkod_giris.get().strip()
        isim = self.isim_giris.get().strip() 
        adet_str = self.adet_giris.get().strip()
        fiyat_str = self.fiyat_giris.get().strip()
        konum = self.konum_giris.get().strip()
        
        if not barkod or not isim:
            messagebox.showerror("Hata", "Barkod ve İsim alanları zorunludur.", parent=self.ekle_pencere)
            return
        if not adet_str.isdigit() or int(adet_str) <= 0:
            messagebox.showerror("Hata", "Lütfen geçerli bir **Eklenecek Adet** girin.", parent=self.ekle_pencere)
            return
        eklenecek_adet = int(adet_str)
        
        alis_fiyati_db = None
        if fiyat_str:
            try:
                alis_fiyati_db = float(fiyat_str)
            except ValueError:
                messagebox.showerror("Hata", "Alış fiyatı için geçerli bir sayısal değer girin.", parent=self.ekle_pencere)
                return
        
        if self.stt_tarihsiz_var.get():
            stt_db = "TARİHSİZ"
        else:
            try:
                secilen_tarih_obj = self.stt_giris.get_date()
                yarin = date.today() + timedelta(days=1)
                if secilen_tarih_obj < yarin:
                    messagebox.showerror("Hata", "STT **yalnızca yarından itibaren** seçilebilir.", parent=self.ekle_pencere)
                    return
                stt_db = secilen_tarih_obj.isoformat()
            except Exception as e:
                messagebox.showerror("Hata", "Geçerli bir tarih girilmedi.\nLütfen takvimi kullanın veya GG-AA-YYYY formatında girin.", parent=self.ekle_pencere)
                return
        
        konum_db = konum if konum else "-"
        
        try:
            if alis_fiyati_db is None:
                query_fiyat = "alis_fiyati IS NULL"
                params_fiyat = ()
            else:
                query_fiyat = "alis_fiyati = ?"
                params_fiyat = (alis_fiyati_db,)

            query = f"SELECT id, adet FROM urunler WHERE barkod = ? AND stt = ? AND depo_konumu = ? AND {query_fiyat}"
            params = (barkod, stt_db, konum_db) + params_fiyat
            
            self.cursor.execute(query, params)
            mevcut_parti = self.cursor.fetchone()

            if mevcut_parti:
                parti_id, mevcut_adet = mevcut_parti
                yeni_toplam_adet = mevcut_adet + eklenecek_adet
                
                self.cursor.execute("UPDATE urunler SET adet = ? WHERE id = ?", (yeni_toplam_adet, parti_id))
            else:
                self.cursor.execute("""
                    INSERT INTO urunler (barkod, isim, adet, alis_fiyati, stt, depo_konumu)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (barkod, isim, eklenecek_adet, alis_fiyati_db, stt_db, konum_db))

            self.conn.commit()
            
            self.cursor.execute("SELECT SUM(adet) FROM urunler WHERE barkod = ?", (barkod,))
            total_stock_result = self.cursor.fetchone()
            total_stock = total_stock_result[0] if total_stock_result and total_stock_result[0] is not None else 0
            
            messagebox.showinfo("Başarılı", 
                                f"Stok güncellendi.\n\n"
                                f"Ürün: {isim}\n"
                                f"Toplam Miktar = {total_stock}", 
                                parent=self.ekle_pencere)

            self.ekle_pencere.destroy()
            
        except Exception as e:
            messagebox.showerror("Veritabanı Hatası", f"Stok güncellenemedi: {e}", parent=self.ekle_pencere)

    def urun_listele_arayuzu(self):
        try: self.liste_pencere.destroy()
        except: pass
        self.liste_pencere = tk.Toplevel(self.master)
        self.liste_pencere.title("Ürün Listesi ve Arama")
        self.center_window(self.liste_pencere, 900, 600)

        arama_frame = ttk.Frame(self.liste_pencere, padding="10")
        arama_frame.pack(fill='x')
        
        self.arama_tipi_liste = tk.StringVar(value="barkod")
        ttk.Radiobutton(arama_frame, text="Ürün Adı ile Ara", variable=self.arama_tipi_liste, value="isim", command=self.set_focus_to_search_liste).pack(side='left', padx=5)
        ttk.Radiobutton(arama_frame, text="Barkod ile Ara", variable=self.arama_tipi_liste, value="barkod", command=self.set_focus_to_search_liste).pack(side='left', padx=5)
        
        self.arama_giris_liste = ttk.Entry(arama_frame, width=40)
        self.arama_giris_liste.pack(side='left', padx=10, fill='x', expand=True)
        
        ttk.Button(arama_frame, text="Ara", command=lambda: self.urunleri_ara(tumunu_goster=False)).pack(side='left', padx=5)
        
        self.suggestion_list_liste = tk.Listbox(self.liste_pencere, height=4)
        self.hover_manager_liste = ListboxHoverManager(self.suggestion_list_liste)
        
        self.current_suggestion_index_liste = -1
        self.arama_giris_liste.bind("<Return>", self.arama_handler_liste) 
        self.arama_giris_liste.bind("<KeyRelease>", self.guncelle_oneriler_liste)
        self.arama_giris_liste.bind("<Down>", self.move_suggestion_selection_liste)
        self.arama_giris_liste.bind("<Up>", self.move_suggestion_selection_liste)
        self.arama_giris_liste.bind("<Escape>", self.onerileri_gizle_liste)
        
        self.suggestion_list_liste.bind("<Button-1>", self.oneriyi_sec_liste)
        self.liste_pencere.bind("<Button-1>", self.check_focus_out_liste, add="+")
        
        liste_frame = ttk.Frame(self.liste_pencere, padding="10")
        liste_frame.pack(fill='both', expand=True)
        
        cols = ("Barkod", "Ürün Adı", "Adet", "Alış Fiyatı", "Depo Konumu", "Kalan Gün")
        self.tree = ttk.Treeview(liste_frame, columns=cols, show='headings')
        for col in cols:
            self.tree.heading(col, text=col)
        
        self.tree.column("Barkod", width=150, anchor='w')
        self.tree.column("Ürün Adı", width=250, anchor='w')
        self.tree.column("Adet", width=80, anchor='center')
        self.tree.column("Alış Fiyatı", width=100, anchor='center') 
        self.tree.column("Depo Konumu", width=150, anchor='center')
        self.tree.column("Kalan Gün", width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(liste_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.toplam_adet_label = ttk.Label(liste_frame, text="Listelenen Toplam Adet: 0")
        self.toplam_adet_label.pack(side='bottom', fill='x', pady=5)
        scrollbar.pack(side='right', fill='y')
        self.tree.pack(side='left', fill='both', expand=True)
        self.tree.bind("<Double-1>", self.urun_detay_goster)
        
        self.urunleri_ara(tumunu_goster=True) 
        self.arama_giris_liste.focus_set()

    def arama_handler_liste(self, event=None):
        selection = self.suggestion_list_liste.curselection()
        if selection:
            self.oneriyi_sec_liste(event, from_keyboard=True)
        else:
            self.urunleri_ara(tumunu_goster=False)
        self.onerileri_gizle_liste()

    def guncelle_oneriler_liste(self, event=None):
        if event and event.keysym in ("Up", "Down", "Return", "Escape"):
            return
            
        self.current_suggestion_index_liste = -1
        
        arama_kolonu = self.arama_tipi_liste.get() 
        terim = self.arama_giris_liste.get().strip()
        if len(terim) < 1: 
            self.onerileri_gizle_liste()
            return
        self.suggestion_list_liste.delete(0, tk.END)
        sorgu = f"SELECT DISTINCT {arama_kolonu} FROM urunler WHERE {arama_kolonu} LIKE ? AND adet > 0 LIMIT 4"
        self.cursor.execute(sorgu, (f"{terim}%",))
        sonuclar = self.cursor.fetchall()
        if sonuclar:
            for item in sonuclar:
                self.suggestion_list_liste.insert(tk.END, item[0])
            
            x = self.arama_giris_liste.winfo_rootx() - self.liste_pencere.winfo_rootx()
            y = self.arama_giris_liste.winfo_rooty() - self.liste_pencere.winfo_rooty() + self.arama_giris_liste.winfo_height()
            width = self.arama_giris_liste.winfo_width()
            
            self.suggestion_list_liste.place(x=x, y=y, width=width, height=75)
            self.suggestion_list_liste.lift()
        else:
            self.onerileri_gizle_liste()
        
    def oneriyi_sec_liste(self, event, from_keyboard=False):
        try:
            if not self.suggestion_list_liste.winfo_ismapped(): return
            
            if from_keyboard:
                selection = self.suggestion_list_liste.curselection()
                if not selection: return
                index = selection[0]
            else:
                widget = event.widget
                index = widget.nearest(event.y) 
                if index < 0: return 
            
            secilen_deger = self.suggestion_list_liste.get(index)
            self.arama_giris_liste.delete(0, tk.END)
            self.arama_giris_liste.insert(0, secilen_deger)
            self.onerileri_gizle_liste()
            self.urunleri_ara(tumunu_goster=False) 
        except Exception as e:
            pass 

    def onerileri_gizle_liste(self, event=None):
        self.suggestion_list_liste.place_forget()
        self.current_suggestion_index_liste = -1
        
    def check_focus_out_liste(self, event=None):
        try:
            widget = event.widget
            if widget != self.arama_giris_liste and widget != self.suggestion_list_liste:
                self.onerileri_gizle_liste()
        except Exception as e:
            pass
            
    def move_suggestion_selection_liste(self, event):
        if not self.suggestion_list_liste.winfo_ismapped():
            return "break"
            
        count = self.suggestion_list_liste.size()
        if count == 0:
            return "break"

        if event.keysym == "Down":
            self.current_suggestion_index_liste += 1
            if self.current_suggestion_index_liste >= count:
                self.current_suggestion_index_liste = 0
        elif event.keysym == "Up":
            self.current_suggestion_index_liste -= 1
            if self.current_suggestion_index_liste < 0:
                self.current_suggestion_index_liste = count - 1
                
        self.suggestion_list_liste.selection_clear(0, tk.END)
        self.suggestion_list_liste.selection_set(self.current_suggestion_index_liste)
        self.suggestion_list_liste.see(self.current_suggestion_index_liste)
        
        return "break"

    def urunleri_ara(self, tumunu_goster=False):
        arama_kriteri = self.arama_tipi_liste.get()
        arama_terimi = self.arama_giris_liste.get().strip()
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        sorgu_temeli = "SELECT id, barkod, isim, adet, alis_fiyati, depo_konumu, stt FROM urunler WHERE adet > 0 "
        parametreler = ()
        
        if not arama_terimi or tumunu_goster:
            sorgu = sorgu_temeli + "ORDER BY CASE WHEN stt = 'TARİHSİZ' THEN 1 ELSE 0 END, stt ASC"
        else:
            sorgu = sorgu_temeli + "AND {} = ? ORDER BY CASE WHEN stt = 'TARİHSİZ' THEN 1 ELSE 0 END, stt ASC".format(arama_kriteri)
            parametreler = (arama_terimi,)
        self.cursor.execute(sorgu, parametreler)
        sonuclar = self.cursor.fetchall()
        
        if not tumunu_goster:
            self.arama_giris_liste.delete(0, tk.END) 
            self.arama_giris_liste.focus_set() 
            
        if not sonuclar:
            messagebox.showinfo("Bilgi", "Listelenecek (stokta olan) ürün bulunamadı.", parent=self.liste_pencere)
            self.toplam_adet_label.config(text="Listelenen Toplam Adet: 0")
            self.arama_giris_liste.focus_set() 
            return
            
        bugun = date.today()
        toplam_adet = 0
        for urun in sonuclar:
            id, barkod, isim, adet, alis_fiyati, depo_konumu, stt = urun
            toplam_adet += adet
            kalan_gun_str = "-"
            if stt != "TARİHSİZ":
                try:
                    kalan_gun = (date.fromisoformat(stt) - bugun).days
                    if kalan_gun < 0:
                        kalan_gun_str = "TARİHİ GEÇTİ"
                    else:
                        kalan_gun_str = str(kalan_gun)
                except: kalan_gun_str = "Hatalı Tarih"
            
            barkod_goster = barkod if barkod else "-"
            isim_goster = isim if isim else "-"
            fiyat_goster = f"{alis_fiyati:.2f} TL" if alis_fiyati is not None else "-"
            
            self.tree.insert("", "end", iid=id, values=(barkod_goster, isim_goster, adet, fiyat_goster, depo_konumu, kalan_gun_str))
            
        self.toplam_adet_label.config(text=f"Listelenen Toplam Adet: {toplam_adet}")

    def urun_detay_goster(self, event):
        selected_item_iid = self.tree.selection()
        if not selected_item_iid: return
        db_id = selected_item_iid[0]
        try:
            self.cursor.execute("SELECT * FROM urunler WHERE id = ?", (db_id,))
            parti_detaylari = self.cursor.fetchone()
            if not parti_detaylari:
                messagebox.showerror("Hata", "Parti detayı bulunamadı.", parent=self.liste_pencere)
                return
            
            id, barkod, isim, alis_fiyati, stt, depo_konumu, adet = parti_detaylari
            
            try: self.detay_pencere.destroy()
            except: pass
            self.detay_pencere = tk.Toplevel(self.liste_pencere)
            self.detay_pencere.title("Parti Detayı ve Transfer")
            self.center_window(self.detay_pencere, 400, 450) 

            frame = ttk.Frame(self.detay_pencere, padding="15")
            frame.pack(fill='both', expand=True)

            ttk.Label(frame, text="Parti Bilgileri").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))
            labels = ["Ürün Adı:", "Barkod:", "Parti Adedi:", "Alış Fiyatı:", "STT:"]
            fiyat_str = f"{alis_fiyati:.2f} TL" if alis_fiyati is not None else "-"
            values = [isim if isim else "-", barkod if barkod else "-", adet, fiyat_str, stt]
            row_num = 1
            for label, value in zip(labels, values):
                ttk.Label(frame, text=label).grid(row=row_num, column=0, sticky="w", pady=2)
                ttk.Label(frame, text=value).grid(row=row_num, column=1, sticky="w", pady=2)
                row_num += 1
            ttk.Separator(frame, orient='horizontal').grid(row=row_num, column=0, columnspan=2, sticky='ew', pady=15)
            row_num += 1

            ttk.Label(frame, text="Konum Transferi").grid(row=row_num, column=0, columnspan=2, sticky="w", pady=(0, 10))
            row_num += 1
            
            ttk.Label(frame, text="Mevcut Konum:").grid(row=row_num, column=0, sticky="w", pady=2)
            mevcut_konum_str = depo_konumu if depo_konumu else "-"
            ttk.Label(frame, text=mevcut_konum_str).grid(row=row_num, column=1, sticky="w", pady=2)
            row_num += 1
            
            ttk.Label(frame, text="Hedef Konum:").grid(row=row_num, column=0, sticky="w", pady=5)
            hedef_konum_entry = ttk.Entry(frame)
            hedef_konum_entry.grid(row=row_num, column=1, sticky="w", pady=5)
            row_num += 1

            ttk.Label(frame, text="Taşınacak Adet:").grid(row=row_num, column=0, sticky="w", pady=5)
            tasinacak_adet_entry = ttk.Entry(frame)
            tasinacak_adet_entry.grid(row=row_num, column=1, sticky="w", pady=5)
            tasinacak_adet_entry.insert(0, str(adet))
            row_num += 1
            
            transfer_button = ttk.Button(frame, text="Transfer Et", 
                                         command=lambda: self.konum_transferi_yap(
                                             parti_detaylari, 
                                             tasinacak_adet_entry, 
                                             hedef_konum_entry
                                         ))
            transfer_button.grid(row=row_num, column=1, sticky="e", pady=10)
            
            hedef_konum_entry.focus()
            hedef_konum_entry.bind("<Return>", lambda e: tasinacak_adet_entry.focus())
            tasinacak_adet_entry.bind("<Return>", lambda e: transfer_button.invoke())

        except Exception as e:
            messagebox.showerror("Hata", f"Detaylar alınırken hata oluştu: {e}", parent=self.liste_pencere)

    def konum_transferi_yap(self, kaynak_parti_detaylari, tasinacak_adet_widget, hedef_konum_widget):
        
        hedef_konum = hedef_konum_widget.get().strip()
        hedef_konum_db = hedef_konum if hedef_konum else "-"
        
        try:
            tasinacak_adet = int(tasinacak_adet_widget.get().strip())
        except ValueError:
            messagebox.showerror("Hata", "Lütfen geçerli bir taşınacak adet girin.", parent=self.detay_pencere)
            return

        kaynak_id, barkod, isim, kaynak_fiyat, kaynak_stt, kaynak_konum, kaynak_adet = kaynak_parti_detaylari
        
        if tasinacak_adet <= 0 or tasinacak_adet > kaynak_adet:
            messagebox.showerror("Hata", f"Taşınacak adet 0'dan büyük ve {kaynak_adet} adetten az veya eşit olmalı.", parent=self.detay_pencere)
            return
        
        if kaynak_konum == hedef_konum_db:
            messagebox.showwarning("Uyarı", "Hedef konum, mevcut konum ile aynı olamaz.", parent=self.detay_pencere)
            return

        onay = messagebox.askyesno("İşlem Onayı",
                                   f"{tasinacak_adet} adet ürün\n"
                                   f"'{kaynak_konum}' konumundan\n"
                                   f"'{hedef_konum_db}' konumuna taşınacak.\n\n"
                                   "Emin misiniz?",
                                   parent=self.detay_pencere)
        if not onay:
            return

        try:
            if kaynak_fiyat is None:
                query_fiyat = "alis_fiyati IS NULL"
                params_fiyat = ()
            else:
                query_fiyat = "alis_fiyati = ?"
                params_fiyat = (kaynak_fiyat,)

            query = f"SELECT id, adet FROM urunler WHERE barkod = ? AND stt = ? AND depo_konumu = ? AND {query_fiyat}"
            params = (barkod, kaynak_stt, hedef_konum_db) + params_fiyat
            
            self.cursor.execute(query, params)
            hedef_parti = self.cursor.fetchone()

            yeni_kaynak_adet = kaynak_adet - tasinacak_adet
            if yeni_kaynak_adet > 0:
                self.cursor.execute("UPDATE urunler SET adet = ? WHERE id = ?", (yeni_kaynak_adet, kaynak_id))
            else:
                self.cursor.execute("DELETE FROM urunler WHERE id = ?", (kaynak_id,))

            if hedef_parti:
                hedef_id, hedef_adet = hedef_parti
                yeni_hedef_adet = hedef_adet + tasinacak_adet
                self.cursor.execute("UPDATE urunler SET adet = ? WHERE id = ?", (yeni_hedef_adet, hedef_id))
            else:
                self.cursor.execute("""
                    INSERT INTO urunler (barkod, isim, adet, alis_fiyati, stt, depo_konumu)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (barkod, isim, tasinacak_adet, kaynak_fiyat, kaynak_stt, hedef_konum_db))

            self.conn.commit()
            messagebox.showinfo("Başarılı", "Transfer tamamlandı.", parent=self.detay_pencere)
            self.detay_pencere.destroy()
            self.urunleri_ara(tumunu_goster=True) 
            
        except Exception as e:
            messagebox.showerror("Veritabanı Hatası", f"Transfer işlemi başarısız: {e}", parent=self.detay_pencere)

    def urun_eksilt_arayuzu(self):
        try: self.eksilt_pencere.destroy()
        except: pass
        self.eksilt_pencere = tk.Toplevel(self.master)
        self.eksilt_pencere.title("Ürün Eksilt")
        self.center_window(self.eksilt_pencere, 900, 600)

        arama_frame = ttk.Frame(self.eksilt_pencere, padding="10")
        arama_frame.pack(fill='x')
        
        self.arama_tipi_eksilt = tk.StringVar(value="barkod")
        ttk.Radiobutton(arama_frame, text="Ürün Adı ile Ara", variable=self.arama_tipi_eksilt, value="isim", command=self.set_focus_to_search_eksilt).pack(side='left', padx=5)
        ttk.Radiobutton(arama_frame, text="Barkod ile Ara", variable=self.arama_tipi_eksilt, value="barkod", command=self.set_focus_to_search_eksilt).pack(side='left', padx=5)
        
        self.arama_giris_eksilt = ttk.Entry(arama_frame, width=40)
        self.arama_giris_eksilt.pack(side='left', padx=10, fill='x', expand=True)
        
        ttk.Button(arama_frame, text="Ara", command=lambda: self.urunleri_ara_eksiltme(tumunu_goster=False)).pack(side='left', padx=5)
        
        self.suggestion_list_eksilt = tk.Listbox(self.eksilt_pencere, height=4)
        self.hover_manager_eksilt = ListboxHoverManager(self.suggestion_list_eksilt)
        
        self.current_suggestion_index_eksilt = -1
        self.arama_giris_eksilt.bind("<Return>", self.arama_handler_eksilt)
        self.arama_giris_eksilt.bind("<KeyRelease>", self.guncelle_oneriler_eksilt)
        self.arama_giris_eksilt.bind("<Down>", self.move_suggestion_selection_eksilt)
        self.arama_giris_eksilt.bind("<Up>", self.move_suggestion_selection_eksilt)
        self.arama_giris_eksilt.bind("<Escape>", self.onerileri_gizle_eksilt)
        
        self.suggestion_list_eksilt.bind("<Button-1>", self.oneriyi_sec_eksilt)
        self.eksilt_pencere.bind("<Button-1>", self.check_focus_out_eksilt, add="+")

        liste_frame = ttk.Frame(self.eksilt_pencere, padding="10")
        liste_frame.pack(fill='both', expand=True)
        
        cols = ("Barkod", "Ürün Adı", "Mevcut Adet", "Alış Fiyatı", "Kalan Gün", "Depo Konumu")
        self.tree_eksilt = ttk.Treeview(liste_frame, columns=cols, show='headings', height=10)
        for col in cols:
            self.tree_eksilt.heading(col, text=col)
            
        self.tree_eksilt.column("Barkod", width=150, anchor='w')
        self.tree_eksilt.column("Ürün Adı", width=250, anchor='w')
        self.tree_eksilt.column("Mevcut Adet", width=100, anchor='center')
        self.tree_eksilt.column("Alış Fiyatı", width=100, anchor='center')
        self.tree_eksilt.column("Kalan Gün", width=100, anchor='center')
        self.tree_eksilt.column("Depo Konumu", width=150, anchor='center')
        
        scrollbar = ttk.Scrollbar(liste_frame, orient="vertical", command=self.tree_eksilt.yview)
        self.tree_eksilt.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        self.tree_eksilt.pack(side='left', fill='both', expand=True)
        islem_frame = ttk.Frame(self.eksilt_pencere, padding="10")
        islem_frame.pack(fill='x')
        ttk.Label(islem_frame, text="Eksiltilecek Adet:").pack(side='left', padx=5)
        self.eksilt_adet_giris = ttk.Entry(islem_frame, width=10)
        self.eksilt_adet_giris.pack(side='left', padx=5)
        self.eksilt_adet_giris.bind("<Return>", self.stoktan_dus)
        ttk.Button(islem_frame, text="Stoktan Düş", command=self.stoktan_dus).pack(side='left', padx=10)
        
        self.urunleri_ara_eksiltme(tumunu_goster=True)
        self.arama_giris_eksilt.focus_set()

    def arama_handler_eksilt(self, event=None):
        selection = self.suggestion_list_eksilt.curselection()
        if selection:
            self.oneriyi_sec_eksilt(event, from_keyboard=True)
        else:
            self.urunleri_ara_eksiltme(tumunu_goster=False)
        self.onerileri_gizle_eksilt()

    def guncelle_oneriler_eksilt(self, event=None):
        if event and event.keysym in ("Up", "Down", "Return", "Escape"):
            return
            
        self.current_suggestion_index_eksilt = -1
        
        arama_kolonu = self.arama_tipi_eksilt.get()
        terim = self.arama_giris_eksilt.get().strip()
        if len(terim) < 1:
            self.onerileri_gizle_eksilt()
            return
        self.suggestion_list_eksilt.delete(0, tk.END)
        sorgu = f"SELECT DISTINCT {arama_kolonu} FROM urunler WHERE {arama_kolonu} LIKE ? AND adet > 0 LIMIT 4"
        self.cursor.execute(sorgu, (f"{terim}%",))
        sonuclar = self.cursor.fetchall()
        if sonuclar:
            for item in sonuclar:
                self.suggestion_list_eksilt.insert(tk.END, item[0])
            
            x = self.arama_giris_eksilt.winfo_rootx() - self.eksilt_pencere.winfo_rootx()
            y = self.arama_giris_eksilt.winfo_rooty() - self.eksilt_pencere.winfo_rooty() + self.arama_giris_eksilt.winfo_height()
            width = self.arama_giris_eksilt.winfo_width()
            
            self.suggestion_list_eksilt.place(x=x, y=y, width=width, height=75)
            self.suggestion_list_eksilt.lift()
        else:
            self.onerileri_gizle_eksilt()
            
    def oneriyi_sec_eksilt(self, event, from_keyboard=False):
        try:
            if not self.suggestion_list_eksilt.winfo_ismapped(): return
            
            if from_keyboard:
                selection = self.suggestion_list_eksilt.curselection()
                if not selection: return
                index = selection[0]
            else:
                widget = event.widget
                index = widget.nearest(event.y)
                if index < 0: return

            secilen_deger = self.suggestion_list_eksilt.get(index)
            
            self.arama_giris_eksilt.delete(0, tk.END)
            self.arama_giris_eksilt.insert(0, secilen_deger)
            self.onerileri_gizle_eksilt()
            self.urunleri_ara_eksiltme(tumunu_goster=False)
        except Exception as e:
            pass

    def onerileri_gizle_eksilt(self, event=None):
        self.suggestion_list_eksilt.place_forget()
        self.current_suggestion_index_eksilt = -1
        
    def check_focus_out_eksilt(self, event=None):
        try:
            widget = event.widget
            if widget != self.arama_giris_eksilt and widget != self.suggestion_list_eksilt:
                self.onerileri_gizle_eksilt()
        except Exception as e:
            pass
            
    def move_suggestion_selection_eksilt(self, event):
        if not self.suggestion_list_eksilt.winfo_ismapped():
            return "break"
            
        count = self.suggestion_list_eksilt.size()
        if count == 0:
            return "break"

        if event.keysym == "Down":
            self.current_suggestion_index_eksilt += 1
            if self.current_suggestion_index_eksilt >= count:
                self.current_suggestion_index_eksilt = 0
        elif event.keysym == "Up":
            self.current_suggestion_index_eksilt -= 1
            if self.current_suggestion_index_eksilt < 0:
                self.current_suggestion_index_eksilt = count - 1
                
        self.suggestion_list_eksilt.selection_clear(0, tk.END)
        self.suggestion_list_eksilt.selection_set(self.current_suggestion_index_eksilt)
        self.suggestion_list_eksilt.see(self.current_suggestion_index_eksilt)
        
        return "break"

    def urunleri_ara_eksiltme(self, tumunu_goster=False):
        arama_kriteri = self.arama_tipi_eksilt.get()
        arama_terimi = self.arama_giris_eksilt.get().strip()
        for i in self.tree_eksilt.get_children():
            self.tree_eksilt.delete(i)
        
        sorgu_temeli = "SELECT id, barkod, isim, adet, alis_fiyati, stt, depo_konumu FROM urunler WHERE adet > 0 "
        parametreler = ()
        
        if not arama_terimi or tumunu_goster:
            sorgu = sorgu_temeli + "ORDER BY CASE WHEN stt = 'TARİHSİZ' THEN 1 ELSE 0 END, stt ASC"
        else:
            sorgu = sorgu_temeli + "AND {} = ? ORDER BY CASE WHEN stt = 'TARİHSİZ' THEN 1 ELSE 0 END, stt ASC".format(arama_kriteri)
            parametreler = (arama_terimi,)
            
        self.cursor.execute(sorgu, parametreler)
        sonuclar = self.cursor.fetchall()
        
        if not tumunu_goster:
            self.arama_giris_eksilt.delete(0, tk.END)
            self.arama_giris_eksilt.focus_set() 
            
        if not sonuclar:
            messagebox.showinfo("Bilgi", "Arama kriterine uyan, stokta ürün bulunamadı.", parent=self.eksilt_pencere)
            self.arama_giris_eksilt.focus_set() 
            return
            
        bugun = date.today()
        for urun in sonuclar:
            id, barkod, isim, adet, alis_fiyati, stt, depo_konumu = urun
            barkod_goster = barkod if barkod else "-"
            isim_goster = isim if isim else "-"
            depo_konumu_goster = depo_konumu if depo_konumu else "-"
            fiyat_goster = f"{alis_fiyati:.2f} TL" if alis_fiyati is not None else "-"
            
            kalan_gun_str = "-"
            if stt != "TARİHSİZ":
                try:
                    kalan_gun = (date.fromisoformat(stt) - bugun).days
                    if kalan_gun < 0:
                        kalan_gun_str = "TARİHİ GEÇTİ"
                    else:
                        kalan_gun_str = str(kalan_gun)
                except: kalan_gun_str = "Hatalı Tarih"
            
            self.tree_eksilt.insert("", "end", iid=id, values=(barkod_goster, isim_goster, adet, fiyat_goster, kalan_gun_str, depo_konumu_goster))

    def stoktan_dus(self, event=None): 
        selected_item_iid = self.tree_eksilt.selection()
        if not selected_item_iid:
            messagebox.showerror("Hata", "Lütfen listeden eksiltme yapılacak bir parti seçin.", parent=self.eksilt_pencere)
            return
        
        db_parti_id = selected_item_iid[0]
        
        eksilt_adet_str = self.eksilt_adet_giris.get().strip()
        if not eksilt_adet_str.isdigit() or int(eksilt_adet_str) <= 0:
            messagebox.showerror("Hata", "Lütfen geçerli bir eksiltme adedi girin (pozitif tam sayı).", parent=self.eksilt_pencere)
            return
        eksilt_adet = int(eksilt_adet_str)
        try:
            self.cursor.execute("SELECT adet, isim, barkod FROM urunler WHERE id = ?", (db_parti_id,))
            sonuc = self.cursor.fetchone()
            if not sonuc:
                messagebox.showerror("Hata", "Parti veritabanında bulunamadı.", parent=self.eksilt_pencere)
                return
            
            mevcut_adet, isim, barkod = sonuc
            
            if eksilt_adet > mevcut_adet:
                messagebox.showerror("Hata", f"Bu partide yeterli ürün yok!\nMevcut Stok: {mevcut_adet}\nEksiltilmek İstenen: {eksilt_adet}", parent=self.eksilt_pencere)
                return
                
            isim_goster = isim if isim else "-"
            barkod_goster = barkod if barkod else "-"
            onay = messagebox.askyesno("İşlem Onayı", 
                                       f"Ürün Adı: {isim_goster}\n"
                                       f"Barkod: {barkod_goster}\n\n"
                                       f"Partideki Mevcut Stok: {mevcut_adet}\n"
                                       f"Eksiltilecek Adet: {eksilt_adet}\n"
                                       f"Partide Kalan Stok: {mevcut_adet - eksilt_adet}\n\n"
                                       "İşlemi onaylıyor musunuz?",
                                       parent=self.eksilt_pencere)
            if not onay: return
            
            yeni_adet = mevcut_adet - eksilt_adet
            
            if yeni_adet > 0:
                self.cursor.execute("UPDATE urunler SET adet = ? WHERE id = ?", (yeni_adet, db_parti_id))
            else:
                self.cursor.execute("DELETE FROM urunler WHERE id = ?", (db_parti_id,))

            self.conn.commit()
            messagebox.showinfo("Başarılı", "Stok başarıyla güncellendi.", parent=self.eksilt_pencere)
            self.eksilt_adet_giris.delete(0, tk.END)
            self.urunleri_ara_eksiltme(tumunu_goster=True)
            
        except Exception as e:
            messagebox.showerror("Veritabanı Hatası", f"Stok güncellenemedi: {e}", parent=self.eksilt_pencere)

    def bildirimleri_goster(self):
        try: self.bildirim_pencere.destroy()
        except: pass
        self.bildirim_pencere = tk.Toplevel(self.master)
        self.bildirim_pencere.title("STT Bildirimleri")
        self.center_window(self.bildirim_pencere, 800, 500)
        kontrol_frame = ttk.Frame(self.bildirim_pencere, padding="10")
        kontrol_frame.pack(fill='x')
        ttk.Label(kontrol_frame, text="STT'sine kaç gün ve daha az kalan ürünler listelensin?").pack(side='left', padx=5)
        self.bildirim_gun_giris = ttk.Entry(kontrol_frame, width=5)
        self.bildirim_gun_giris.insert(0, "90")
        self.bildirim_gun_giris.pack(side='left', padx=5)
        self.bildirim_gun_giris.bind("<Return>", self.bildirim_kontrol_et)
        ttk.Button(kontrol_frame, text="Kontrol Et", command=self.bildirim_kontrol_et).pack(side='left', padx=5)
        liste_frame = ttk.Frame(self.bildirim_pencere, padding="10")
        liste_frame.pack(fill='both', expand=True)
        cols = ("Barkod", "Ürün Adı", "Adet", "STT", "Kalan Gün")
        self.tree_bildirim = ttk.Treeview(liste_frame, columns=cols, show='headings')
        for col in cols:
            self.tree_bildirim.heading(col, text=col)
        
        self.tree_bildirim.column("Barkod", width=150, anchor='w')
        self.tree_bildirim.column("Ürün Adı", width=250, anchor='w')
        self.tree_bildirim.column("Adet", width=80, anchor='center')
        self.tree_bildirim.column("STT", width=100, anchor='center')
        self.tree_bildirim.column("Kalan Gün", width=80, anchor='center')
        
        scrollbar = ttk.Scrollbar(liste_frame, orient="vertical", command=self.tree_bildirim.yview)
        self.tree_bildirim.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        self.tree_bildirim.pack(side='left', fill='both', expand=True)
        self.bildirim_kontrol_et()

    def bildirim_kontrol_et(self, event=None): 
        gun_str = self.bildirim_gun_giris.get().strip()
        if not gun_str.isdigit() or int(gun_str) < 0:
            messagebox.showerror("Hata", "Lütfen geçerli bir gün sayısı girin.", parent=self.bildirim_pencere)
            return
        gun_sayisi = int(gun_str)
        for i in self.tree_bildirim.get_children():
            self.tree_bildirim.delete(i)
        bugun = date.today()
        hedef_tarih = bugun + timedelta(days=gun_sayisi)
        sorgu = "SELECT barkod, isim, adet, stt FROM urunler WHERE stt != 'TARİHSİZ' AND stt <= ? AND stt >= ? AND adet > 0 ORDER BY stt ASC"
        parametreler = (str(hedef_tarih), str(bugun))
        self.cursor.execute(sorgu, parametreler)
        sonuclar = self.cursor.fetchall()
        if not sonuclar:
            messagebox.showinfo("Bilgi", f"STT'sine {gun_sayisi} gün veya daha az kalan stokta ürün bulunamadı.", parent=self.bildirim_pencere)
            return
        for urun in sonuclar:
            barkod, isim, adet, stt = urun
            try:
                kalan_gun = (date.fromisoformat(stt) - bugun).days
                if kalan_gun < 0:
                    kalan_gun_str = "TARİHİ GEÇTİ"
                else:
                    kalan_gun_str = str(kalan_gun)
            except: kalan_gun_str = "Hatalı Tarih"
            barkod_goster = barkod if barkod else "-"
            isim_goster = isim if isim else "-"
            self.tree_bildirim.insert("", "end", values=(barkod_goster, isim_goster, adet, stt, kalan_gun_str))

if __name__ == "__main__":
    root = tk.Tk()
    app = DepoUygulamasi(root) 
    root.mainloop()
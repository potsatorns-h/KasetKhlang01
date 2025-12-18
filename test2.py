from tkinter import *
import tkinter as tk
from tkinter import messagebox,filedialog,ttk
import base64
import random
import PIL
from PIL import Image, ImageTk
from datetime import datetime
import io
from io import BytesIO
import calendar
import re


root=Tk()
root.title('โปรแกรมขายสินค้าผลผลิคทางการเกษตร เกษตรคลัง')
screen_width = root.winfo_screenwidth() #ดึงขนาดพิกเซลขนาดหน้าจอเครื่องมา
screen_height = root.winfo_screenheight()
root.geometry(f"{screen_width}x{screen_height}")  # กำหนดให้เต็มหน้าจอ
root.resizable(True,True)

#สร้างตารางเก็บข้อมูล sqlite
import sqlite3
conn = sqlite3.connect("pj.db")
c = conn.cursor()
c.execute('''
    CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mail TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    tel TEXT UNIQUE,
    details TEXT,
    img1 BLOB,
    img2 BLOB,
    img3 BLOB
)
''')
c.execute('''
          CREATE TABLE IF NOT EXISTS product (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL UNIQUE,
          price REAL NOT NULL,
          number INTEGER,
          unit TEXT,
          details TEXT,
          img1 BLOB,
          img2 BLOB,
          img3 BLOB,
          img4 BLOB,
          category TEXT
          )
          ''')
c.execute('''
        CREATE TABLE IF NOT EXISTS orders (
        id  INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        product TEXT NOT NULL,
        address TEXT NOT NULL,
        tel INTEGER,       
        date TEXT,
        state TEXT,
        text TEXT,
        img BLOB
        )
        ''')
conn.commit()
conn.close()


#---------------------------------------------------------
def menu_signin():
    global menusignin
    try:
        menusignin.destroy()
    except:
        pass
    menusignin = Toplevel(root)
    menusignin.geometry(f'{int(screen_width/2)}x{screen_height}+0+0')
    signinframe = Frame(menusignin,bg=COLORS['background'],padx=100,pady=100)
    signinframe.place(relx=0.5,rely=0.4,anchor='center')
    def toggle_password2():
        if entry_password2.cget('show') == "*":
            # แสดงรหัสผ่าน
            entry_password2.config(show="")
            entry_password22.config(show="")
            btn_showpassword.config(text="🙈ซ่อนรหัสผ่าน")
        else:
            # ซ่อนรหัสผ่าน
            entry_password2.config(show="*")
            entry_password22.config(show="*")
            btn_showpassword.config(text="👁️แสดงรหัสผ่าน")
    def checksigninbutton():
        if agree1.get() == 1:
            signinbt.config(state=NORMAL,bg=COLORS['accent'])

        else:
            signinbt.config(state=DISABLED,bg=COLORS['border'])

    def validate_email(email):
        """
        ตรวจสอบความถูกต้องของอีเมลตามเงื่อนไข:
        - มีเฉพาะ A-Z, a-z, 0-9, จุด(.), ขีดล่าง(_), ขีดกลาง(-)
        - จุดต้องไม่อยู่ต้น/ท้าย และไม่ซ้ำติดกัน
        - ต้องมี @ และ domain
        """
        # Regex pattern สำหรับตรวจสอบอีเมล
        pattern = r'^[a-zA-Z0-9_-]+(\.[a-zA-Z0-9_-]+)*@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)+$'
        
        if not re.match(pattern, email):
            return False
        
        # ตรวจสอบเพิ่มเติม: จุดไม่ซ้ำติดกัน
        if '..' in email:
            return False
        
        # ตรวจสอบว่าจุดไม่อยู่ต้นหรือท้าย local part (ก่อน @)
        local_part = email.split('@')[0]
        if local_part.startswith('.') or local_part.endswith('.'):
            return False
        
        return True
    def adduser(signinframe, mailadd, passwordadd1, passwordadd2, nameadd, addressadd, teladd):
        # ตรวจสอบรหัสผ่านตรงกันหรือไม่
        if passwordadd1 != passwordadd2:
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='ยืนยันรหัสผ่านไม่ถูกต้อง !', 
                                fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinbt.after(3000, showwhatcanadd.destroy)
            return
        
        # ตรวจสอบความยาวข้อมูล
        elif len(nameadd) > 25 or len(nameadd) < 5 or len(mailadd) > 35 or len(passwordadd1) > 15 or len(passwordadd1) < 8:
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='ชื่อ,เมลล์,รหัสผ่านสั้นหรือยาวเกินไป เบอร์10ตัว !', 
                                fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinbt.after(3000, showwhatcanadd.destroy)
            return
        
        #ตรวจสอบเบอร์
        elif not (teladd.isdigit() and len(teladd) == 10):
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='เบอร์ต้องเป็นตัวเลข 10 หลัก !', 
                                fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinbt.after(3000, showwhatcanadd.destroy)
            return
        
        # ตรวจสอบรูปแบบอีเมล (ถ้ามีฟังก์ชัน validate_email)
        elif not validate_email(mailadd):
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='รูปแบบอีเมลไม่ถูกต้อง !', 
                                fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinbt.after(3000, showwhatcanadd.destroy)
            return
        
        try:  
            # ⭐ เชื่อมต่อฐานข้อมูลและตรวจสอบข้อมูลซ้ำ
            conn = sqlite3.connect('pj.db')
            c = conn.cursor()
            
            # ตรวจสอบอีเมลซ้ำ
            c.execute('SELECT mail FROM users WHERE mail = ?', (mailadd,))
            if c.fetchone() is not None:
                showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                    text='อีเมลนี้ถูกใช้งานแล้ว กรุณาใช้อีเมลอื่น !', 
                                    fg=COLORS['danger'])
                showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
                signinbt.after(3000, showwhatcanadd.destroy)
                conn.close()
                return
            
            # ตรวจสอบเบอร์โทรซ้ำ
            c.execute('SELECT tel FROM users WHERE tel = ?', (teladd,))
            if c.fetchone() is not None:
                showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                    text='เบอร์โทรนี้ถูกใช้งานแล้ว กรุณาใช้เบอร์อื่น !', 
                                    fg=COLORS['danger'])
                showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
                signinbt.after(3000, showwhatcanadd.destroy)
                conn.close()
                return
            
            # ⭐ ถ้าไม่ซ้ำ ให้บันทึกข้อมูล
            c.execute('INSERT INTO users (mail, password, name, address, tel) VALUES (?,?,?,?,?)',
                    (mailadd, passwordadd1, nameadd, addressadd, teladd))
            conn.commit()
            conn.close()
            
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='ลงชื่อเข้าใช้สำเร็จ😀', 
                                fg=COLORS['success'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinframe.after(3000, menusignin.destroy)
            
        except ValueError:
            # กรณีเบอร์โทรไม่ใช่ตัวเลข
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='เบอร์โทรต้องเป็นตัวเลขเท่านั้น !', 
                                fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinbt.after(3000, showwhatcanadd.destroy)
            
        except sqlite3.IntegrityError as e:
            # กรณี constraint อื่นๆ ที่ไม่ได้ตรวจสอบ
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='เกิดข้อผิดพลาด: ข้อมูลซ้ำในระบบ !', 
                                fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinbt.after(3000, showwhatcanadd.destroy)
            print(f"IntegrityError: {e}")  # Debug
            
        except Exception as e:
            # ข้อผิดพลาดอื่นๆ
            showwhatcanadd = Label(signinframe, font=('Arial',14), 
                                text='เกิดข้อผิดพลาดในการลงทะเบียน !', 
                                fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
            signinbt.after(3000, showwhatcanadd.destroy)
            print(f"Error: {e}")  # Debug

    name1=StringVar()
    password1=StringVar()
    password2=StringVar()
    mail1=StringVar()
    tel1=StringVar()
    Label(signinframe,font=('sarabun',35),text='🌿สมัครสมาชิก', fg=COLORS['secondary'],bg=COLORS['background']).grid(row=0,column=0,columnspan=2,pady=40)

    Label(signinframe,font=('sarabun',12),text='ชื่อ', bg=COLORS['background']).grid(row=1,column=0)
    ttk.Entry(signinframe,font=('sarabun',18),textvariable=name1, width=48).grid(row=1,column=1,pady=(0,15))

    Label(signinframe,font=('sarabun',12),text='เมลล์', bg=COLORS['background']).grid(row=2,column=0)
    ttk.Entry(signinframe,font=('sarabun',18),textvariable=mail1, width=48).grid(row=2,column=1,pady=(0,15))

    Label(signinframe,font=('sarabun',12),text='รหัสผ่าน', bg=COLORS['background']).grid(row=3,column=0)
    entry_password2 = ttk.Entry(signinframe,font=('sarabun',18),textvariable=password1, show='*',width=48)
    entry_password2.grid(row=3,column=1,pady=(0,15))

    Label(signinframe,font=('sarabun',12),text='ยืนยันรหัสผ่าน', bg=COLORS['background']).grid(row=4,column=0)
    entry_password22 = ttk.Entry(signinframe,font=('sarabun',18),textvariable=password2, show='*',width=48)
    entry_password22.grid(row=4,column=1,pady=(0,15))

    Label(signinframe,font=('sarabun',12),text='เบอร์', bg=COLORS['background']).grid(row=5,column=0)
    ttk.Entry(signinframe,font=('sarabun',18),textvariable=tel1, width=48).grid(row=5,column=1,pady=(0,15))

    Label(signinframe,font=('sarabun',12),text='ที่อยู่', bg=COLORS['background']).grid(row=6,column=0,sticky='n')
    address_box = tk.Text(signinframe, width=52, height=5, font=('Sarabun', 16))
    address_box.grid(row=6,column=1,pady=(0,15)) #ดึงข้อความมาใช้ address_box.get("1.0", "end-1c")

    signinbt = Button(signinframe,font=('sarabun',20),text='สมัครสมาชิก', command=lambda:adduser(signinframe,mail1.get(),password1.get(),password2.get(),name1.get(),address_box.get('1.0','end-1c'),tel1.get()), state=DISABLED,bg=COLORS['border'],fg='white',bd=1)
    signinbt.grid(row=7,column=1,sticky='e')
    btn_showpassword = Button(signinframe,font=('sarabun',14),text='👁️แสดงรหัสผ่าน',command=toggle_password2, width=15,bd=0,bg=COLORS['background'])
    btn_showpassword.grid(row=7,column=1,sticky='w')

    agree1 = IntVar()
    checkbutt1 = Checkbutton(signinframe,font=('sarabun',10),text="ข้าพเจ้ายินยอมให้โปรแกรมเกษตรคลัง เก็บและใช้ข้อมูลส่วนบุคคลของข้าพเจ้า\n "
            "เพื่อวัตถุประสงค์ในการสมัครสมาชิกและให้บริการภายในระบบ\n ตามนโยบายคุ้มครองข้อมูลส่วนบุคคล", variable=agree1,command=checksigninbutton, bg=COLORS['background'])
    checkbutt1.grid(row=8,column=0,pady=40,columnspan=2)
#----------------------------------------------------------


#-------------------------------------------------------------------
def main_window(mail,password):

    mailcheck = mail.get() if hasattr(mail, "get") else mail
    passwordcheck = password.get() if hasattr(password, "get") else password #รับค่าเมลล์และรหัสผ่าน
    try:
        conn = sqlite3.connect('pj.db')
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE mail=? AND password=?',(mailcheck,passwordcheck))
        datauser = c.fetchone()
        conn.close()
        if(not datauser):
            error1 = Label(root,text='ผิดพลาดชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง !',font=('sarabun',14,),fg=COLORS['danger'])
            error1.place(relx=0.5,rely=0.8,anchor='center')
            root.after(2000,error1.destroy)
            return
    except:return
    global usernow,passwordnow
    usernow = mailcheck
    passwordnow = passwordcheck
    try:
        mail.set('')
        password.set('')
    except: pass  # ถ้าเป็น string จะข้ามส่วนนี้ไป
    root.withdraw()

    global payment_receipt, receipt_filename
    payment_receipt=None
    receipt_filename=None
    mainwindow = Toplevel(root)
    mainwindow.title('โปรแกรมเกษตรคลัง')
    mainwindow.geometry(f'{int(screen_width)}x{screen_height}')
    global cart
    cart = []
    payment_receipt_path = None
    receipt_photo = None

    #*****************************
    def productin_cart():
        global windowcart
        try:windowcart.destroy()
        except:pass
        windowcart = Toplevel(mainwindow)
        windowcart.title("ตะกร้าสินค้า 🛒")
        windowcart.geometry(f'{int(screen_width/3)}x{int(screen_height-100)}+{int(screen_width/2)}+0')

        # ===== Scrollbar + Canvas =====
        barr = Scrollbar(windowcart, width=20, orient=VERTICAL)
        barr.pack(side='right', fill='y')

        canvass = Canvas(windowcart, bg=COLORS['background'], yscrollcommand=barr.set)
        canvass.pack(side='left', fill='both', expand=True)
        barr.config(command=canvass.yview)

        # ===== Frame ภายใน Canvas =====
        cartframe = Frame(canvass, bg=COLORS['background'])
        canvass.create_window((0, 0), window=cartframe, anchor="nw")

        def on_frame_configure(event):
            canvass.configure(scrollregion=canvass.bbox("all"))
        cartframe.bind("<Configure>", on_frame_configure)

        def _on_mousewheel(event):
            try:
                if canvass.winfo_exists():
                    canvass.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except:
                pass

        canvass.bind("<Enter>", lambda e: canvass.bind_all("<MouseWheel>", _on_mousewheel))
        canvass.bind("<Leave>", lambda e: canvass.unbind_all("<MouseWheel>"))

        # ===== ปุ่มย้อนกลับ =====
        Button(canvass, font=('sarabun', 12), text='🔙 ย้อนกลับ',
            fg=COLORS['danger'], bg=COLORS['background'], relief='sunken',
            command=windowcart.destroy).pack(anchor='nw')

        # ===== หัวข้อ =====
        Label(cartframe, font=('sarabun', 25, 'bold'),
            text='🛒 สินค้าในตะกร้า 📦',
            fg=COLORS['secondary'], bg=COLORS['background']).pack(fill='x', pady=20)

        # ===== ฟังก์ชันย่อยในหน้าต่างนี้ =====
        def remove_item(item_id):
            confirm = messagebox.askyesno("ยืนยันการลบ",
                                        "คุณต้องการลบสินค้านี้ออกจากตะกร้าใช่หรือไม่?",
                                        parent=windowcart)
            if confirm:
                global cart
                cart = [item for item in cart if item['id'] != item_id]
                windowcart.destroy()
                productin_cart()  # รีเฟรชหน้าต่างใหม่

        # ===== แสดงรายการสินค้า =====
        if not cart:
            Label(cartframe, font=('sarabun', 16),
                text='🛒 ตะกร้าว่าง ไม่มีสินค้า',
                fg='gray', bg=COLORS['background']).pack(pady=50)
        else:
            for item in cart:
                pdcartframe = Frame(cartframe, bg=COLORS['background'])
                pdcartframe.pack(pady=5, padx=10, fill='x')

                sumprice = float(item['price'] * item['number'])
                Label(pdcartframe, font=('sarabun', 14),
                    text=f"{item['name']} × {item['number']:,} {item['unit']} — {sumprice:,.2f} บาท",
                    wraplength=400, justify='left', bg=COLORS['background']).pack(side='left', padx=5)

                Button(pdcartframe, font=('sarabun', 12), text='🗑️ ลบ',
                    command=lambda i=item['id']: remove_item(i),
                    bg=COLORS['danger'], fg='white', padx=10).pack(side='right')

        # ===== ราคารวม =====
        firstprice = sum(item['price'] * item['number'] for item in cart)
        vat = 0.07 * firstprice
        total = sum(item['price'] * item['number'] for item in cart)
        Label(cartframe, font=('sarabun', 14, 'bold'),
            text=f'💸 ราคารวมปกติ = {total:,.2f} บาท',
            fg=COLORS['warning'], bg=COLORS['background'],justify='left').pack(fill='x', pady=(15,0))
        
        Label(cartframe, font=('sarabun', 14, 'bold'),
            text=f'💸 ภาษีมูลค่าเพิ่ม7% = {vat:,.2f} บาท',
            fg=COLORS['warning'], bg=COLORS['background'],justify='left').pack(fill='x', pady=(5,0))
        
        Label(cartframe, font=('sarabun', 22, 'bold'),
            text=f'💰 ราคารวมภาษี {total+vat:,.2f} บาท',
            fg=COLORS['secondary'], bg=COLORS['background']).pack(fill='x', pady=(5,15))

        # ===== ส่วนหลักฐานการชำระเงิน =====
        Frame(cartframe, height=2, bg='gray').pack(fill='x', padx=20, pady=10)
        Label(cartframe, font=('sarabun', 16, 'bold'),
            text='📎 หลักฐานการชำระเงิน',
            fg=COLORS['secondary'], bg=COLORS['background']).pack(pady=5)

        # พื้นที่แสดงสถานะและภาพ
        windowcart.receipt_status_label = Label(cartframe, font=('sarabun', 11),
                                                text="⚠️ ยังไม่ได้แนบหลักฐาน",
                                                fg='orange', bg=COLORS['background'])
        windowcart.receipt_status_label.pack()

        windowcart.receipt_image_label = Label(cartframe, bg="white", relief='solid', bd=2)
        windowcart.receipt_image_label.pack(pady=10, padx=20)

        # แสดงภาพหลักฐานที่มีอยู่ (ถ้ามี)
        try:
            if payment_receipt:
                from io import BytesIO
                import base64
                img_bytes = base64.b64decode(payment_receipt)
                img = Image.open(BytesIO(img_bytes))
                max_size = 350
                img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                windowcart.receipt_photo = ImageTk.PhotoImage(img)
                windowcart.receipt_image_label.config(image=windowcart.receipt_photo)
                windowcart.receipt_status_label.config(
                    text=f"✅ แนบแล้ว: {receipt_filename or 'ไฟล์ภาพ'}", fg='green')
        except:
            windowcart.receipt_status_label.config(text="⚠️ ยังไม่ได้แนบหลักฐาน", fg='orange')

        # ปุ่มแนบหลักฐาน
        Button(cartframe, font=('sarabun', 12), text='📷 เลือกหลักฐานการจ่าย',
            command=lambda: add_payment_receipt(windowcart),
            bg=COLORS['warning'], fg='white', padx=20, pady=8).pack(pady=10)
        
         # ===== ⭐ แสดง QR Code สำหรับชำระเงิน =====
        Frame(cartframe, height=2, bg='gray').pack(fill='x', padx=20, pady=10)
        Label(cartframe, font=('sarabun', 16, 'bold'),
            text='💳 สแกน QR Code เพื่อชำระเงิน',
            fg=COLORS['secondary'], bg=COLORS['background']).pack(pady=10)
        try:
            qr_image = Image.open('qrcode.jpg')
            max_qr_size = 300
            qr_image.thumbnail((max_qr_size, max_qr_size), Image.Resampling.LANCZOS)
            windowcart.qr_photo = ImageTk.PhotoImage(qr_image)
            
            qr_label = Label(cartframe, image=windowcart.qr_photo, 
                           bg='white', relief='solid', bd=2)
            qr_label.pack(pady=10, padx=20)
                   
        except FileNotFoundError:
            Label(cartframe, font=('sarabun', 12),
                text='⚠️ ไม่พบไฟล์ qrcode.png กรุณาเพิ่มไฟล์ในโฟลเดอร์เดียวกับ pj.py',
                fg='red', bg=COLORS['background']).pack(pady=10)
        except Exception as e:
            Label(cartframe, font=('sarabun', 12),
                text=f'⚠️ ข้อผิดพลาด: {str(e)}',
                fg='red', bg=COLORS['background']).pack(pady=10)


        # ===== ปุ่มยืนยันสั่งซื้อ =====
        if cart:
            Frame(cartframe, height=2, bg='gray').pack(fill='x', padx=20, pady=10)
            Button(cartframe, font=('sarabun', 18, 'bold'),
                command=lambda: checkout_cart(windowcart),
                text='✅ ยืนยันการสั่งซื้อ',
                bg=COLORS['primary'], fg='white', padx=40, pady=12).pack(pady=20)

        mainwindow.update_idletasks()
        
    global addproductto_cart
    def addproductto_cart(idpd, numberpd, parentshow=None):
        try:
            numberpd = int(numberpd)
        except ValueError:
            messagebox.showwarning("⚠️", "กรุณาใส่จำนวนเป็นตัวเลขเท่านั้น", parent=parentshow)
            return
        
        conn = sqlite3.connect('pj.db')
        c = conn.cursor()
        c.execute('SELECT * FROM product WHERE id=?', (idpd,))
        datapdadd = c.fetchone()
        
        if datapdadd is None:
            messagebox.showerror("❌", "ไม่พบสินค้าที่เลือก", parent=parentshow)
            conn.close()
            return
        
        idpd0, namepd0, pricepd0, numberpd0, unitpd0, detailspd0, img1, img2, img3, img4, categorypd0  = datapdadd
        
        # ตรวจสอบว่ามีสินค้าในตะกร้าแล้วหรือไม่
        existing_item = None
        for item in cart:
            if item['id'] == idpd:
                existing_item = item
                break
        
        # คำนวณจำนวนรวม
        if existing_item:
            total_number = existing_item['number'] + numberpd
        else:
            total_number = numberpd
        
        # ตรวจสอบสต็อก
        if total_number > numberpd0:
            messagebox.showwarning("⚠️", f"มีสินค้าในสต็อกเพียง {numberpd0} {unitpd0}\n(ในตะกร้ามี {existing_item['number']} {unitpd0} อยู่แล้ว)" if existing_item else f"มีสินค้าในสต็อกเพียง {numberpd0} {unitpd0}", parent=parentshow)
            conn.close()
            return
        
        conn.close()
        
        # เพิ่มหรืออัพเดทสินค้าในตะกร้า
        if existing_item:
            existing_item['number'] = total_number
            messagebox.showinfo("✅", f"อัพเดทจำนวน {namepd0} เป็น {total_number} {unitpd0} ในตะกร้าเรียบร้อยแล้ว", parent=parentshow)
        else:
            cart.append({
                'id': idpd,
                'name': namepd0,
                'price': pricepd0,
                'number': numberpd,
                'unit': unitpd0
            })
            messagebox.showinfo("✅", f"เพิ่ม {namepd0} x{numberpd} {unitpd0} ลงในตะกร้าเรียบร้อยแล้ว", parent=parentshow)
        
        global windowcart
        try:
            windowcart.destroy()
        except:
            pass

    def checkout_cart(parentshow=None):
        global payment_receipt 
        if not cart:
            messagebox.showwarning("⚠️", "ตะกร้าว่าง ไม่มีสินค้าให้ซื้อ", parent=parentshow)
            return

        conn = sqlite3.connect('pj.db')
        c = conn.cursor()

        # ตรวจสอบจำนวนสินค้าและอัปเดต
        for buy in cart:
            c.execute('SELECT number FROM product WHERE id=?', (buy['id'],))
            number0 = c.fetchone()[0]
            if number0 - buy['number'] < 0:
                messagebox.showwarning("⚠️", "สินค้ามีไม่เพียงพอ", parent=parentshow)
                conn.close()
                return
            numbernow = number0 - buy['number']
            c.execute('UPDATE product SET number=? WHERE id=?', (numbernow, buy['id']))
            conn.commit()

        # ดึงข้อมูลผู้ใช้
        c.execute('SELECT address, tel FROM users WHERE mail=?', (usernow,))
        datauser0 = c.fetchone()
        addressuser, teluser = datauser0

        # รวมราคาสินค้า
        total_price = sum(item['price'] * item['number'] for item in cart)
        vat_price= total_price*0.07
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # สร้างข้อความคำสั่งซื้อ
        textorder = ""
        for item in cart:
            textorder += f"[สินค้า {item['name']} จำนวน {item['number']} {item['unit']} ราคารวม {item['price']*item['number']} บาท]\n"
        textorder += f"\nราคารวม: {total_price} บาท"
        textorder += f"\nภาษีมูลค่าเพิ่ม7%: {vat_price} บาท"
        textorder += f"\nราคารวมภาษี: {total_price + vat_price} บาท-."

        # บันทึกคำสั่งซื้อ
        if not payment_receipt:payment_receipt='NULL'
        c.execute(
            'INSERT INTO orders (customer, product, address, tel, date, text, img) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (usernow, ', '.join([item['name'] for item in cart]), addressuser, teluser, current_time, textorder, payment_receipt)
        )
        conn.commit()
        conn.close()

        messagebox.showinfo("📦", "สั่งซื้อสินค้าแล้ว", parent=parentshow)
        cart.clear()
        try: mainwindow.destroy()
        except:pass
        main_window(usernow,passwordnow)

    def add_payment_receipt(parentshow=None):
        global payment_receipt, receipt_filename

        file_path = filedialog.askopenfilename(
            title="เลือกหลักฐานการจ่ายเงิน",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif")],
            parent=parentshow
        )
        if not file_path:
            return

        try:
            import base64, os
            from io import BytesIO

            with open(file_path, 'rb') as f:
                file_bytes = f.read()
            payment_receipt = base64.b64encode(file_bytes).decode('utf-8')
            receipt_filename = os.path.basename(file_path)

            img = Image.open(BytesIO(file_bytes))
            img.thumbnail((350, 350), Image.Resampling.LANCZOS)
            parentshow.receipt_photo = ImageTk.PhotoImage(img)

            parentshow.receipt_status_label.config(text=f"✅ แนบแล้ว: {receipt_filename}", fg='green')
            parentshow.receipt_image_label.config(image=parentshow.receipt_photo)

        except Exception as e:
            messagebox.showerror("❌", f"ไม่สามารถโหลดรูปได้\n{str(e)}", parent=parentshow)
            payment_receipt = None
            parentshow.receipt_status_label.config(text="⚠️ ยังไม่ได้แนบหลักฐาน", fg='orange')
            parentshow.receipt_image_label.config(image='')

      

            
    #*************************************
    mainbtnframe = Frame(mainwindow,bg=COLORS['primary'],pady=4)
    mainbtnframe.pack(fill='x')
    Button(mainbtnframe,font=('sarabun',16),text=f' 👤 {datauser[3]} ', command=lambda:showdetailsuser_foruser(mainwindow), bd=0,justify='left',width=50,fg='white',bg=COLORS['primary_dark']).pack(side='left')
    Button(mainbtnframe,font=('sarabun',16),text=' 🛒 ตะกร้า ', command=productin_cart, bd=1,width=15,fg='white',bg=COLORS['danger']).pack(side='right')
    Button(mainbtnframe,font=('sarabun',16),text='🔎', command=lambda:searchproduct_formainwindow(mainpdframe,mainwindow, boxhavecategory.get(),entryforsearch.get()), bd=1,width=5,fg='white',bg=COLORS['secondary']).pack(side='right',padx=(0,20))
    boxhavecategory = ttk.Combobox(mainbtnframe,font=('sarabun',20), values=["","ผัก", "ผลไม้", "เมล็ด", "ดอกไม้", "ผลิตภัณฑ์จากสัตว์", "ข้าว", "พืชไร่", "อื่นๆ"], width=10,state='readonly')
    boxhavecategory.pack(side='right')
    Label(mainbtnframe,font=('sarabun',16),text="หมวดหมู่",bg=COLORS['primary']).pack(side='right')
    entryforsearch = Entry(mainbtnframe,font=('sarabun',20),width=20)
    entryforsearch.pack(side='right')
    Label(mainbtnframe,font=('sarabun',16),text="ชื่อ",bg=COLORS['primary']).pack(side='right')


    

        # ===== Scrollbar + Canvas =====
    mainbar = Scrollbar(mainwindow, width=20, orient=VERTICAL)
    mainbar.pack(side='right', fill='y')

    maincanvas = Canvas(mainwindow, bg=COLORS['background'], yscrollcommand=mainbar.set)
    maincanvas.pack(side='left', fill='both', expand=True)
    mainbar.config(command=maincanvas.yview)

    # ===== Frame ภายใน Canvas =====
    mainpdframe = Frame(maincanvas, bg="#FEFFE7")
    maincanvas.create_window((0, 0), window=mainpdframe, anchor="nw")

    # ===== ปรับ scrollregion เมื่อขนาด frame เปลี่ยน =====
    def on_frame_configure(event):
        maincanvas.configure(scrollregion=maincanvas.bbox("all"))
    mainpdframe.bind("<Configure>", on_frame_configure)

    # ===== ฟังก์ชันเลื่อนเมาส์ =====
    def _on_mousewheel(event):
        maincanvas.yview_scroll(int(-1*(event.delta/120)), "units")  
    maincanvas.bind("<Enter>", lambda e: maincanvas.bind_all("<MouseWheel>", _on_mousewheel))
    maincanvas.bind("<Leave>", lambda e: maincanvas.unbind_all("<MouseWheel>"))  # Bind เฉพาะเมื่อ mouse อยู่บน canvas

    # ===== สินค้า ===== #*********************************************************
    conn = sqlite3.connect('pj.db')
    c = conn.cursor()
    c.execute('SELECT * FROM product')
    datapd0 = c.fetchall()
    c.close()

    global width_productslot
    width_productslot = int((screen_width-100) // 4)
    def validate_number(value):
        if value == "":  # อนุญาตให้ลบได้ (ช่องว่าง)
            return True
        if value.isdigit():  # ถ้าพิมพ์เป็นตัวเลข
            num = int(value)
            return 1 <= num <= 1000  # ตรวจว่าตัวเลขอยู่ในช่วง 1-1000
        return False  # ถ้าไม่ใช่ตัวเลขจะไม่ให้พิมพ์
    vcmd = (root.register(validate_number), '%P')

    for i,datapd01 in enumerate(datapd0): 
        idpd0,namepd0,pricepd0,numberpd0,unitpd0,detailspd0,img1,img2,img3,img4,categorypd0 = datapd01
        row = i // 4
        col = i % 4 
        secondpdframe = Frame(mainpdframe, width=width_productslot,height=620,bg=COLORS['background'],bd=1,relief='solid')
        secondpdframe.grid(row=row,column=col,padx=10,pady=10)

        #-----***
        try:
            # แปลง base64 -> byte -> ภาพ
            img_bytes = base64.b64decode(img1)
            imgpd = Image.open(BytesIO(img_bytes))
            # ✅ กำหนดขนาดเอง
            imgpd = imgpd.resize((width_productslot-30, width_productslot-30), Image.Resampling.LANCZOS)
            # แปลงให้ Tkinter ใช้ได้
            photo = ImageTk.PhotoImage(imgpd) 
            # แสดงภาพใน Label
            imagepdlable = Label(secondpdframe, image=photo, bg='white',bd=1,relief='solid')
            imagepdlable.place(x=15,y=15,width=width_productslot-30,height=width_productslot-30)
            imagepdlable.image = photo  # ต้องเก็บ reference ไว้ไม่งั้นภาพจะหาย
            imagepdlable.propagate(False)

        except: 
            Label(secondpdframe,font=('sarabun',20),text='🪴',bg='white',bd=1,relief='solid').place(x=15,y=15,width=width_productslot-30,height=width_productslot-30)
        #-----***

        #จัดเรียงข้อความ
        lines1 = [namepd0[i:i+25] for i in range(0, len(namepd0),25)]
        lines2 = [detailspd0[i:i+45] for i in range(0, len(detailspd0),45)]
        if not lines2: lines2 = ['ไม่มีลายละเอียด...🍃']
        try:
            lines3 = lines2[1]
            lines3 = lines3[:-3]+'..'
        except: lines3 = ''
        lines2[0] = lines2[0].replace("\n", "")
        lines3 = lines3.replace('\n','')
        detailspdframe = Frame(secondpdframe,bg=COLORS['background'])
        detailspdframe.place(x=15,y=width_productslot-10)
        Label(detailspdframe,font=('sarabun',18,'bold'),text=f'{lines1[0]}',justify='left',fg=COLORS['text_dark'],bg=COLORS['background']).pack(anchor='w')
        Label(detailspdframe,font=('sarabun',12),text=f'{lines2[0]}\n{lines3}',fg=COLORS['text_light'],justify='left',bg=COLORS['background']).pack(anchor='w',pady=(10,0))

        pricebuynumberpdframe = Frame(secondpdframe,bg=COLORS['background'])
        pricebuynumberpdframe.place(x=15,y=width_productslot+100)
        Label(pricebuynumberpdframe,font=('sarabun',22,'bold'),text=f'฿{pricepd0:,.2f}',fg=COLORS['danger'],bg=COLORS['background']).pack(anchor='w')
        Label(pricebuynumberpdframe,font=('sarabun',12),text=f'📦คงเหลือ {numberpd0:,} {unitpd0}',fg=COLORS['accent'],bg=COLORS['background']).pack(anchor='w')

        # Entry จำนวน + ปุ่ม
        numberwant = IntVar(value=1)  # เริ่มต้น 1
        btnforshoppdframe = Frame(secondpdframe,bg=COLORS['background'])
        btnforshoppdframe.place(x=15, y=width_productslot+180)
        Button(btnforshoppdframe, font=('sarabun',14), text='-', bd=1, relief='solid',
            command=lambda nw=numberwant: nw.set(max(1, nw.get()-1))).pack(side='left')
        Entry(btnforshoppdframe, font=('sarabun',22), textvariable=numberwant, width=4, validate='key', validatecommand=vcmd).pack(side='left')
        Button(btnforshoppdframe, font=('sarabun',14), text='+', bd=1, relief='solid',
            command=lambda nw=numberwant: nw.set(min(1000, nw.get()+1))).pack(side='left', padx=(0, width_productslot-300))
        Button(btnforshoppdframe, font=('sarabun',20),
            command=lambda idpdsent=idpd0, nw=numberwant: addproductto_cart(idpdsent, nw.get(), mainwindow),
            text='🛒เพิ่ม', bg=COLORS['secondary'], fg='white', bd=0, relief='solid').pack(side='right')
        Button(btnforshoppdframe, font=('sarabun',20), command=lambda datasent=datapd01:mordetailsproduct_window(datasent,mainwindow), text='▼', bg=COLORS['secondary'], fg='white', bd=1, relief='groove').pack(side='right')

                
#------------------------------------------------------------------------------------------------------------
#---------------------------------------------------------------------------------------------------------
def searchproduct_formainwindow(mainpdframe,mainwindow, categorysearch,textsearch):
    for widget in mainpdframe.winfo_children():
        widget.destroy()

    categorysearch = categorysearch if categorysearch else ""
    textsearch = textsearch if textsearch else ""

    query = "SELECT * FROM product WHERE 1=1"
    params = []

    # ถ้ามีเลือกหมวดหมู่
    if categorysearch.strip() != "":
        query += " AND category = ?"
        params.append(categorysearch)

    # ถ้ามีกรอกคำค้นหา
    if textsearch.strip() != "":
        query += " AND name LIKE ?"
        params.append(f"%{textsearch}%")

    # Query database
    conn = sqlite3.connect("pj.db")
    c = conn.cursor()

    try:
        c.execute(query, params)
        datapd0 = c.fetchall()
    except Exception as e:
        print("Error:", e)
        datapd0 = []
    finally:
        conn.close()

    #*******************
    global width_productslot
    width_productslot = int((screen_width-100) // 4)
    def validate_number(value):
        if value == "":  # อนุญาตให้ลบได้ (ช่องว่าง)
            return True
        if value.isdigit():  # ถ้าพิมพ์เป็นตัวเลข
            num = int(value)
            return 1 <= num <= 1000  # ตรวจว่าตัวเลขอยู่ในช่วง 1-1000
        return False  # ถ้าไม่ใช่ตัวเลขจะไม่ให้พิมพ์
    vcmd = (root.register(validate_number), '%P')

    for i,datapd01 in enumerate(datapd0): 
        idpd0,namepd0,pricepd0,numberpd0,unitpd0,detailspd0,img1,img2,img3,img4,categorypd0 = datapd01
        row = i // 4
        col = i % 4 
        secondpdframe = Frame(mainpdframe, width=width_productslot,height=620,bg=COLORS['background'],bd=1,relief='solid')
        secondpdframe.grid(row=row,column=col,padx=10,pady=10)

        #-----***
        try:
            # แปลง base64 -> byte -> ภาพ
            img_bytes = base64.b64decode(img1)
            imgpd = Image.open(BytesIO(img_bytes))
            # ✅ กำหนดขนาดเอง
            imgpd = imgpd.resize((width_productslot-30, width_productslot-30), Image.Resampling.LANCZOS)
            # แปลงให้ Tkinter ใช้ได้
            photo = ImageTk.PhotoImage(imgpd) 
            # แสดงภาพใน Label
            imagepdlable = Label(secondpdframe, image=photo, bg='white',bd=1,relief='solid')
            imagepdlable.place(x=15,y=15,width=width_productslot-30,height=width_productslot-30)
            imagepdlable.image = photo  # ต้องเก็บ reference ไว้ไม่งั้นภาพจะหาย
            imagepdlable.propagate(False)

        except: 
            Label(secondpdframe,font=('sarabun',20),text='🪴',bg='white',bd=1,relief='solid').place(x=15,y=15,width=width_productslot-30,height=width_productslot-30)
        #-----***

        #จัดเรียงข้อความ
        lines1 = [namepd0[i:i+25] for i in range(0, len(namepd0),25)]
        lines2 = [detailspd0[i:i+45] for i in range(0, len(detailspd0),45)]
        if not lines2: lines2 = ['ไม่มีลายละเอียด...🍃']
        try:
            lines3 = lines2[1]
            lines3 = lines3[:-3]+'..'
        except: lines3 = ''
        lines2[0] = lines2[0].replace("\n", "")
        lines3 = lines3.replace('\n','')
        detailspdframe = Frame(secondpdframe,bg=COLORS['background'])
        detailspdframe.place(x=15,y=width_productslot-10)
        Label(detailspdframe,font=('sarabun',18,'bold'),text=f'{lines1[0]}',justify='left',fg=COLORS['text_dark'],bg=COLORS['background']).pack(anchor='w')
        Label(detailspdframe,font=('sarabun',12),text=f'{lines2[0]}\n{lines3}',fg=COLORS['text_light'],justify='left',bg=COLORS['background']).pack(anchor='w',pady=(10,0))

        pricebuynumberpdframe = Frame(secondpdframe,bg=COLORS['background'])
        pricebuynumberpdframe.place(x=15,y=width_productslot+100)
        Label(pricebuynumberpdframe,font=('sarabun',22,'bold'),text=f'฿{pricepd0:,.2f}',fg=COLORS['danger'],bg=COLORS['background']).pack(anchor='w')
        Label(pricebuynumberpdframe,font=('sarabun',12),text=f'📦คงเหลือ {numberpd0:,} {unitpd0}',fg=COLORS['accent'],bg=COLORS['background']).pack(anchor='w')

        # Entry จำนวน + ปุ่ม
        numberwant = IntVar(value=1)  # เริ่มต้น 1
        btnforshoppdframe = Frame(secondpdframe,bg=COLORS['background'])
        btnforshoppdframe.place(x=15, y=width_productslot+180)
        Button(btnforshoppdframe, font=('sarabun',14), text='-', bd=1, relief='solid',
            command=lambda nw=numberwant: nw.set(max(1, nw.get()-1))).pack(side='left')
        Entry(btnforshoppdframe, font=('sarabun',22), textvariable=numberwant, width=4, validate='key', validatecommand=vcmd).pack(side='left')
        Button(btnforshoppdframe, font=('sarabun',14), text='+', bd=1, relief='solid',
            command=lambda nw=numberwant: nw.set(min(1000, nw.get()+1))).pack(side='left', padx=(0, width_productslot-300))
        Button(btnforshoppdframe, font=('sarabun',20),
            command=lambda idpdsent=idpd0, nw=numberwant: addproductto_cart(idpdsent, nw.get(), mainwindow),
            text='🛒เพิ่ม', bg=COLORS['secondary'], fg='white', bd=0, relief='solid').pack(side='right')
        Button(btnforshoppdframe, font=('sarabun',20), text='▼', command=lambda datasent=datapd01:mordetailsproduct_window(datasent,mainwindow), bg=COLORS['secondary'], fg='white', bd=1, relief='groove').pack(side='right')

#--------------------------------------------------------------------------------------------------
def mordetailsproduct_window(datapd0,mainwindow):
    global moredtpdwindow
    try: moredtpdwindow.destroy()
    except: pass
    idpd0,namepd0,pricepd0,numberpd0,unitpd0,detailspd0,img1,img2,img3,img4,categorypd0 = datapd0

    moredtpdwindow = Toplevel(mainwindow)
    width_x = int(screen_width/1.5)
    height_y = int(screen_height/1.5)
    win_spornc = int((screen_width-width_x) / 2)
    moredtpdwindow.geometry(f"{width_x}x{height_y}+{win_spornc}+5")
    moredtpdwindow.title(f'ลายละเอียด {namepd0}')

        # Frame หลัก*************
    main_frame = Frame(moredtpdwindow, bg=COLORS['background'])
    main_frame.pack(fill='both', expand=True, padx=30, pady=30)

    # ========== ส่วนซ้าย: รูปภาพ ==========
    left_frame = Frame(main_frame, bg=COLORS['background'])
    left_frame.pack(side='left', padx=(0,30))

    # รูปภาพหลัก 350x350
    main_img_label = Label(left_frame, bg='white', bd=2, relief='solid')
    main_img_label.pack(pady=(0,15))

    try:
        if img1:
            img_bytes = base64.b64decode(img1)
            img = Image.open(BytesIO(img_bytes))
            img = img.resize((350, 350), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            main_img_label.config(image=photo, width=350, height=350)
            main_img_label.image = photo
        else:
            main_img_label.config(text='🪴', font=('sarabun',35), width=14, height=7)
    except:
        main_img_label.config(text='❌', font=('sarabun',35), width=14, height=7)

    # รูปภาพรอง 80x80
    thumb_frame = Frame(left_frame, bg=COLORS['background'])
    thumb_frame.pack()

    images = [img1, img2, img3, img4]
    for i, img_data in enumerate(images):
        thumb_label = Label(thumb_frame, bg='white', bd=1, relief='solid')
        thumb_label.grid(row=0, column=i, padx=4)
        
        try:
            if img_data:
                img_bytes = base64.b64decode(img_data)
                img = Image.open(BytesIO(img_bytes))
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                thumb_label.config(image=photo, width=80, height=80)
                thumb_label.image = photo
            else:
                thumb_label.config(text='🪴', font=('sarabun',14), width=6, height=3)
        except:
            thumb_label.config(text='❌', font=('sarabun',14), width=6, height=3)

    # ========== ส่วนขวา: ข้อมูล ==========
    right_frame = Frame(main_frame, bg=COLORS['background'])
    right_frame.pack(side='left', fill='both', expand=True)

    # ชื่อสินค้า
    Label(right_frame, text=namepd0, font=('sarabun',28,'bold'), 
        bg=COLORS['background'], anchor='w').pack(fill='x', pady=(0,8))

    # หมวดหมู่
    Label(right_frame, text=f'📂 {categorypd0}', font=('sarabun',18), 
        bg=COLORS['background'], anchor='w').pack(fill='x', pady=3)

    # ราคา
    Label(right_frame, text=f'💰 ฿{pricepd0:,.2f}', font=('sarabun',26,'bold'), 
        fg=COLORS['danger'], bg=COLORS['background'], anchor='w').pack(fill='x', pady=5)

    # จำนวน
    Label(right_frame, text=f'📦 คงเหลือ {int(numberpd0):,} {unitpd0}', 
        font=('sarabun',18), bg=COLORS['background'], anchor='w').pack(fill='x', pady=3)

    # เส้นแบ่ง
    Frame(right_frame, height=2, bg='#ddd').pack(fill='x', pady=15)

    # รายละเอียด
    Label(right_frame, text='📝 รายละเอียด:', font=('sarabun',20,'bold'), 
        bg=COLORS['background'], anchor='w').pack(fill='x', pady=(0,8))

    # Frame สำหรับ Text + Scrollbar
    detail_frame = Frame(right_frame, bg=COLORS['background'])
    detail_frame.pack(fill='both', expand=True, pady=(0,15))

    # Scrollbar
    scrollbar = Scrollbar(detail_frame)
    scrollbar.pack(side='right', fill='y')

    # Text widget
    text_box = Text(detail_frame, font=('sarabun', 16), bg='white', 
                    wrap='word', bd=2, relief='solid',
                    yscrollcommand=scrollbar.set, padx=12, pady=12)
    text_box.pack(side='left', fill='both', expand=True)

    scrollbar.config(command=text_box.yview)

    text_box.insert('1.0', detailspd0 if detailspd0 else 'ไม่มีรายละเอียด')
    text_box.config(state='disabled')

    # ปุ่ม
    btn_frame = Frame(right_frame, bg=COLORS['background'])
    btn_frame.pack(fill='x', pady=(10,0))

    Button(btn_frame, text='❌ ปิด', font=('sarabun',16), 
        bg=COLORS['danger'], fg='white', padx=25, pady=12,
        command=moredtpdwindow.destroy).pack(side='left')
            

#-----------------------------------------------------------------------------------------------
def admin_windowcheck(): #ทางเข้าหลักหน้าต่างแอทมิน
    global adminwindow
    try:
        adminwindow.destroy()
    except:
        pass
    adminwindow = Toplevel(root)
    adminwindow.geometry(f'{int(screen_width/2)}x{screen_height}+0+0')
    adminwindow.title("หน้าจัดการ Admin")


    #************************************************
    def admin_window(codecheck1, codecheck2):
        if not (codecheck1 == 'kku' and codecheck2 == 'ok'):
            showcannotacccess = Label(admincheckframe,font=('sarabun',14),text='รหัสไม่ถูกต้อง',fg=COLORS['danger'])
            showcannotacccess.place(relx=0.5,rely=0.8,anchor='center')
            admincheckframe.after(3000,showcannotacccess.destroy)
            return
        adminwindow.geometry(f'{screen_width}x{screen_height}+0+0') #*********************************
        root.withdraw()
        #**********************************
        global mainaddproduct_menu
        def mainaddproduct_menu():
            for widgut in admincheckframe.winfo_children():
                widgut.destroy()   
            admincheckframe.pack(side='right',expand=False,fill='y')
            #admin window gui   
            Label(admincheckframe,font=('sarabun',22),text='⚙️ เพิ่มสินค้าในร้าน', fg=COLORS['text_light'],bg=COLORS['background']).grid(row=0,column=0,columnspan=2,pady=30)

            namepd=StringVar() 
            Label(admincheckframe,font=('sarabun',18),text='ชื่อ', bg=COLORS['background']).grid(row=1,column=0,pady=(0,20))
            ttk.Entry(admincheckframe,font=('sarabun',18), textvariable=namepd, width=30).grid(row=1,column=1,pady=(0,20))

            pricepd=StringVar()
            Label(admincheckframe,font=('sarabun',18),text='ราคา', bg=COLORS['background']).grid(row=2,column=0,pady=(0,20))
            ttk.Entry(admincheckframe,font=('sarabun',18), textvariable=pricepd, width=30).grid(row=2,column=1,pady=(0,20))

            numberpd=StringVar()
            Label(admincheckframe,font=('sarabun',18),text='ปริมาณ', bg=COLORS['background']).grid(row=3,column=0,pady=(0,20))
            ttk.Entry(admincheckframe,font=('sarabun',18), textvariable=numberpd, width=30).grid(row=3,column=1,pady=(0,20))

            unitselect = ['กิโลกรัม', 'ตัน', 'ขีด', 'ลิตร', 'มิลลิลิตร', 'ถุง', 'แพ็ค', 'ชิ้น', 'กล่อง', 'ต้น', 'ชุด']
            Label(admincheckframe,font=('sarabun',18),text='หน่วย', bg=COLORS['background']).grid(row=4,column=0,pady=(0,20))
            unitbox = ttk.Combobox(admincheckframe,font=('sarabun',14),values=unitselect, state='readonly', width=30)
            unitbox.grid(row=4,column=1, pady=(0,20),sticky='w')

            Label(admincheckframe,font=('sarabun',18),text='เพิ่มเติม', bg=COLORS['background']).grid(row=5,column=0,sticky='n')
            detailspd = Text(admincheckframe,font=('sarabun',14),width=35,height=10)
            detailspd.grid(row=5,column=1, pady=(0,20),sticky='w')

            addpdbtn = Button(admincheckframe,font=('sarabun',20),text='+ เพิ่มสินค้า', command=lambda:addproduct(admincheckframe,pdframe,namepd.get(),pricepd.get(),numberpd.get(),unitbox.get(),detailspd.get("1.0","end-1c")), bg=COLORS['secondary'],fg='white')
            addpdbtn.grid(row=7,column=1,sticky='e')
        mainaddproduct_menu()


        #ส่วนแสดงสินค้า****************
        menumainadminpdframe = Frame(adminwindow,bg=COLORS['primary'])
        menumainadminpdframe.pack(side='top',fill='x')
        Button(menumainadminpdframe,font=('sarabun',12),text=' 🔙ออก ', command=lambda:gotoroot_window(adminwindow), fg=COLORS['danger'],width=15).grid(row=0,column=0)
        Button(menumainadminpdframe,font=('sarabun',12),text=' 📦สินค้าในร้าน ',  command=lambda:showproduct_foradmin(pdframe), fg=COLORS['primary_dark'], width=15).grid(row=0,column=1)
        Button(menumainadminpdframe,font=('sarabun',12),text=' 📃หน้ารายการสั่งซื้อ ', command=lambda:showorder_foradmin(pdframe), fg=COLORS['warning'],width=15).grid(row=0,column=2)
        Button(menumainadminpdframe,font=('sarabun',12),text=' 🌱หน้าต่างเพิ่มสินค้า ', command=mainaddproduct_menu, fg=COLORS['secondary'],width=15).grid(row=0,column=3)
        Button(menumainadminpdframe,font=('sarabun',12),text=' ➖ลดหน้าต่าง ', command=admincheckframe.pack_forget, fg=COLORS['text_dark'],width=15).grid(row=0,column=4)
                
            # ===== Scrollbar + Canvas =====
        adminbar = Scrollbar(adminwindow, width=10, orient=VERTICAL)
        adminbar.pack(side='right', fill='y')
        adminpdcanvas = Canvas(adminwindow, bg=COLORS['card_bg'], yscrollcommand=adminbar.set, highlightthickness=0)
        adminpdcanvas.pack(side='left', fill='both', expand=True)
        adminbar.config(command=adminpdcanvas.yview)
            # ===== Frame ภายใน Canvas =====
        global pdframe
        pdframe = Frame(adminpdcanvas, bg=COLORS['card_bg'])
        adminpdcanvas.create_window((0, 0), window=pdframe, anchor="nw")
            # ===== ปรับ scrollregion เมื่อขนาด frame เปลี่ยน =====
        def on_frame_configure(event):
            adminpdcanvas.configure(scrollregion=adminpdcanvas.bbox("all"))
        pdframe.bind("<Configure>", on_frame_configure)
            # ===== ฟังก์ชันเลื่อนเมาส์ =====
        def _on_mousewheel(event):
            adminpdcanvas.yview_scroll(int(-1*(event.delta/120)), "units")
        adminpdcanvas.bind_all("<MouseWheel>", _on_mousewheel)      
            # ✅ ให้ scroll เฉพาะเวลาชี้บน canvas (จะไม่เลื่อนทุกที่ใน window)   
        adminpdcanvas.bind("<Enter>", lambda e: adminpdcanvas.bind_all("<MouseWheel>", _on_mousewheel))
        adminpdcanvas.bind("<Leave>", lambda e: adminpdcanvas.unbind_all("<MouseWheel>"))

        showproduct_foradmin(pdframe)



    global admincheckframe
    #check admin window gui
    admincheckframe = Frame(adminwindow, bg=COLORS['background'], padx=20, pady=20)
    admincheckframe.pack(expand=True)

    codecheck1=StringVar()
    codecheck2=StringVar()
    Label(admincheckframe,font=('sarabun',22),text='🔒รหัสการเข้าใช้งาน', bg=COLORS['background'],fg=COLORS['accent']).pack()
    ttk.Entry(admincheckframe,font=('Arial',22),textvariable=codecheck1, width=25).pack(pady=10)
    ttk.Entry(admincheckframe,font=('Arial',22),textvariable=codecheck2, width=25,  show='*').pack(pady=10)

    btn1 = Button(admincheckframe, text="ตกลง",font=('sarabun', 14), command=lambda:admin_window(codecheck1.get(), codecheck2.get()))
    btn1.pack(pady=10)

#----------------------------------------------------------------------------------------

#-----------------------------------------------
def addimageuser_foruser(windoworframe,imageuser):
    filepath = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.gif")],
        parent=windoworframe
    )
    if not filepath:
        return
    
        # อ่านไฟล์ภาพในโหมดไบต์
    with open(filepath, "rb") as file:
        img_data = file.read()

     # เข้ารหัส base64 เพื่อเก็บใน sqlite
    img_base64 = base64.b64encode(img_data)

     # บันทึกลงฐานข้อมูล
    conn = sqlite3.connect('pj.db')
    c = conn.cursor()
    c.execute("UPDATE users SET img1=? WHERE mail=?", (img_base64, usernow))
    conn.commit()
    conn.close()

      # อัปเดตรูปใน label ทันที
    image = Image.open(filepath)
    image = image.resize((int(screen_width/12), int(screen_width/12)))
    img_tk = ImageTk.PhotoImage(image)
    imageuser.config(image=img_tk)
    imageuser.img_ref = img_tk
#-----------------------------------------------------       
def addproduct(admincheckframe,pdframe,name,price,number,unit,details):
    try:
        price = float(price)     # แปลงราคาเป็นทศนิยม
        number = int(number)     # แปลงจำนวนเป็นจำนวนเต็ม
    except ValueError:
        showwhatcanadd = Label(admincheckframe,font=('sarabun',14),text='❌กรุณากรอกข้อมูลตัวเลขให้ถูกต้อง', fg=COLORS['warning'])
        showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
        admincheckframe.after(3000,showwhatcanadd.destroy)
        return
    if len(name)>33 or price>999999999999 or price<0 or number>999999999999 or number<1:
                showwhatcanadd = Label(admincheckframe,font=('sarabun',14),
                    text=f'⚠️ชื่อและราคาหรือจำนวนยาวเกินไป', fg=COLORS['warning'])
                showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
                admincheckframe.after(3000, showwhatcanadd.destroy)
                return
    conn = sqlite3.connect('pj.db')
    c = conn.cursor()
    # ✅ ตรวจสอบก่อนว่ามีชื่อซ้ำไหม
    c.execute('SELECT * FROM product WHERE name=?', (name,))
    if c.fetchone():
        showwhatcanadd = Label(admincheckframe,font=('sarabun',14),
            text=f'⚠️มีสินค้า "{name}" อยู่แล้ว', fg=COLORS['warning'])
        showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
        admincheckframe.after(3000, showwhatcanadd.destroy)
        conn.close()       
        return
    try: #เพิ่มสินค้า **************
        conn = sqlite3.connect('pj.db')
        c = conn.cursor()
        c.execute('INSERT INTO product (name, price, number, unit, details) VALUES (?, ?, ?, ?, ?)',(name,price,number,unit,details))
        conn.commit()
        conn.close()
        showwhatcanadd = Label(admincheckframe,font=('sarabun',14),text=f'➕เพิ่มสินค้า "{name}" แล้ว', fg=COLORS['success'])
        showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
        admincheckframe.after(3000,showwhatcanadd.destroy)
        showproduct_foradmin(pdframe)
    except sqlite3.Error as e:
        showwhatcanadd = Label(admincheckframe,font=('sarabun',14),text=f'!เพิ่มไม่สำเร็จ {e}', fg=COLORS['danger'])
        showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
        admincheckframe.after(3000,showwhatcanadd.destroy)
#----------------------------------------------------------------------------------
def showproduct_foradmin(framepdadd, categorysearch="", textsearch=""):
    # ล้าง widget เดิมทั้งหมด
    for widget in framepdadd.winfo_children():
        widget.destroy()
    
    # ========== ส่วนค้นหา (บนสุด) ==========
    search_frame = Frame(framepdadd, bg=COLORS['background'], height=60)
    search_frame.pack(fill='x', padx=10, pady=(10,20))
    
    # ตัวแปรสำหรับเก็บค่าค้นหา
    category_var = StringVar(value=categorysearch if categorysearch else "")
    search_var = StringVar(value=textsearch)
    
    # ฟังก์ชันค้นหา
    def perform_search():
        cat = category_var.get()
        txt = search_var.get()
        showproduct_foradmin(framepdadd, categorysearch=cat, textsearch=txt)
    
    # ฟังก์ชันรีเซ็ต
    def reset_search():
        showproduct_foradmin(framepdadd)
    
    # สร้าง UI ค้นหา
    Label(search_frame, text='หมวดหมู่:', font=('sarabun',14), 
          bg=COLORS['background']).pack(side='left', padx=(0,5))
    
    # Combobox หมวดหมู่ (ใช้ค่าที่กำหนดไว้)
    category_combo = ttk.Combobox(search_frame, textvariable=category_var, 
                                   font=('sarabun',14), width=20, state='readonly')
    category_combo['values'] = ["", "ผัก", "ผลไม้", "เมล็ด", "ดอกไม้", 
                                 "ผลิตภัณฑ์จากสัตว์", "ข้าว", "พืชไร่", "อื่นๆ"]
    category_combo.pack(side='left', padx=(0,20))
    
    Label(search_frame, text='ค้นหาชื่อสินค้า:', font=('sarabun',14), 
          bg=COLORS['background']).pack(side='left', padx=(0,5))
    
    search_entry = Entry(search_frame, textvariable=search_var, 
                         font=('sarabun',14), width=25)
    search_entry.pack(side='left', padx=(0,10))
    search_entry.bind('<Return>', lambda e: perform_search())
    
    Button(search_frame, text='🔍 ค้นหา', font=('sarabun',14,'bold'), 
           bg=COLORS['primary'], fg='white', width=10, 
           command=perform_search).pack(side='left', padx=(0,5))
    
    Button(search_frame, text='🔄 รีเซ็ต', font=('sarabun',14), 
           bg=COLORS['secondary'], fg='white', width=10, 
           command=reset_search).pack(side='left')
    
    # ========== Query ฐานข้อมูล ==========
    conn = sqlite3.connect('pj.db')
    c = conn.cursor()
    
    query = "SELECT * FROM product WHERE 1=1"
    params = []
    
    # ถ้ามีเลือกหมวดหมู่
    if categorysearch.strip() != "":
        query += " AND category = ?"
        params.append(categorysearch)
    
    # ถ้ามีกรอกคำค้นหา
    if textsearch.strip() != "":
        query += " AND name LIKE ?"
        params.append(f"%{textsearch}%")
    
    # Query database
    try:
        c.execute(query, params)
        datapd0 = c.fetchall()
    except Exception as e:
        print("Error:", e)
        datapd0 = []
    finally:
        conn.close()
    
    # ========== Frame สำหรับแสดงตาราง ==========
    table_frame = Frame(framepdadd, bg=COLORS['background'])
    table_frame.pack(fill='both', expand=True, padx=10)
    
    # แสดงหัวตาราง
    Label(table_frame, font=('sarabun',18,'bold'), text='----- ชื่อสินค้า -----', 
          width=44, bg=COLORS['primary']).grid(row=0, column=1, padx=(5,5), pady=(10,30))
    Label(table_frame, font=('sarabun',18,'bold'), text='จำนวน', 
          width=14, bg=COLORS['primary']).grid(row=0, column=2, pady=(10,30))
    
    # แสดงข้อมูลสินค้า
    if not datapd0:
        Label(table_frame, font=('sarabun',16), text='❌ ไม่พบสินค้า', 
              fg='red', bg=COLORS['background']).grid(row=1, column=1, columnspan=4, pady=20)
    else:
        for i, datapd01 in enumerate(datapd0):
            idpd0, namepd0, pricepd0, numberpd0, unitpd0, detailspd0, img1, img2, img3, img4, categorypd0 = datapd01
            
            Label(table_frame, font=('sarabun',18), text=f'{namepd0}', 
                  anchor='w', width=47, bg=COLORS['background']).grid(row=i+1, column=1, padx=(5,5), pady=(0,30))
            
            number_str = f"{int(numberpd0):,}" 
            Label(table_frame, font=('sarabun',18,'bold'), text=number_str, 
                  anchor='e', width=14, bg=COLORS['background']).grid(row=i+1, column=2, pady=(0,30))
            
            Button(table_frame, font=('sarabun',12), text='🪶แก้ไข', 
                   command=lambda datapd01=datapd01: edit_product_munu(admincheckframe, datapd01), 
                   anchor='center', bg=COLORS['primary'], fg='white', 
                   width=5).grid(row=i+1, column=3, pady=(0,30))
            
            Label(table_frame, font=('sarabun',18), text=f'{i+1:,}', 
                  anchor='w', width=7, bg=COLORS['background']).grid(row=i+1, column=4, padx=1, pady=(0,30))
#---------------------------------------------------------------------------------------
def showorder_foradmin(frameorderadd):
    # ใช้ dictionary เพื่อเก็บ state
    state = {
        'dataorder': []
    }

    conn = sqlite3.connect('pj.db')
    c = conn.cursor()
    c.execute('SELECT * FROM orders')
    state['dataorder'] = c.fetchall()
    conn.close()

    months = ["มกราคม","กุมภาพันธ์","มีนาคม","เมษายน","พฤษภาคม","มิถุนายน",
            "กรกฎาคม","สิงหาคม","กันยายน","ตุลาคม","พฤศจิกายน","ธันวาคม"]
    years = ['2024','2025','2026','2027','2028','2029']
    days = [str(i) for i in range(1, 32)]

    # เพิ่ม list สำหรับ state
    ORDER_STATES = [
        "ยังไม่ยืนยัน",
        "ตกลงขาย",
        "ไม่ขาย",
        "กำลังจัดส่ง",
        "เกิดข้อผิดพลาด",
        "ได้รับแล้ว",
        "ยกเลิกการสั่งซื้อ",
        "ไม่ได้รับ",
        "ขอร้องเรียนมีปัญหา"
    ]

    #**************** ฟังก์ชันตรวจสอบวันที่ ****************
    def validate_date(year, month_name, day, state_filter):
        """ตรวจสอบวันที่และสถานะ"""
        
        # ถ้าไม่มีทั้งปีและ state = ต้องเลือกอย่างน้อย 1 อย่าง
        if not year and not state_filter:
            return False, "กรุณาเลือกปี หรือ สถานะ"
        
        # ถ้าเลือกเฉพาะ state (ไม่ต้องมีปี)
        if state_filter and not year:
            return True, None
        
        # ถ้าไม่เลือกเดือนและวัน = ค้นหาทั้งปี (OK)
        if not month_name and not day:
            return True, None
        
        # ถ้าเลือกวันแต่ไม่เลือกเดือน
        if day and not month_name:
            return False, "กรุณาเลือกเดือนก่อนเลือกวัน"
        
        # ถ้าเลือกเดือน
        if month_name:
            try:
                month = months.index(month_name) + 1
            except ValueError:
                return False, "เดือนไม่ถูกต้อง"
            
            # ถ้าไม่เลือกวัน = ค้นหาทั้งเดือน (OK)
            if not day:
                return True, None
            
            # ถ้าเลือกวัน ต้องตรวจสอบว่าวันนั้นมีในเดือนนั้นหรือไม่
            try:
                day_int = int(day)
                year_int = int(year)
                
                # หาจำนวนวันในเดือนนั้น
                max_day = calendar.monthrange(year_int, month)[1]
                
                if day_int < 1 or day_int > max_day:
                    return False, f"{month_name} {year} มีแค่ {max_day} วัน"
                
                return True, None
                
            except ValueError:
                return False, "วันที่ไม่ถูกต้อง"
        
        return True, None

    #**************** ฟังก์ชันค้นหา ****************
    def get_orders_by_date(year, month_name, day, state_filter=None):
        """ค้นหาคำสั่งซื้อตามวันที่และสถานะ"""
        
        # ดึงค่า state จาก combobox ถ้าไม่ได้ส่งมา
        if state_filter is None:
            state_filter = statesl_order.get()
        
        # ตรวจสอบความถูกต้อง
        is_valid, error_msg = validate_date(year, month_name, day, state_filter)
        
        if not is_valid:
            showlableorrer = Label(pdframe, font=('sarabun',18), 
                                text=f'⚠️ข้อมูลไม่ถูกต้อง {error_msg}',
                                fg=COLORS['danger'])
            showlableorrer.place(relx=0.5,rely=0.3)
            pdframe.after(3000,showlableorrer.destroy)
            return
        
        try:
            # สร้าง query แบบไดนามิก
            query = 'SELECT * FROM orders WHERE 1=1'
            params = []
            search_parts = []
            
            # ส่วนของวันที่
            if year:
                if not month_name and not day:
                    # ค้นหาทั้งปี
                    query += ' AND date LIKE ?'
                    params.append(f"{year}-%")
                    search_parts.append(f"ปี {year}")
                
                elif month_name and not day:
                    # ค้นหาทั้งเดือน
                    month = months.index(month_name) + 1
                    query += ' AND date LIKE ?'
                    params.append(f"{year}-{month:02d}-%")
                    search_parts.append(f"{month_name} {year}")
                
                elif month_name and day:
                    # ค้นหาวันที่เฉพาะ
                    month = months.index(month_name) + 1
                    day_int = int(day)
                    query += ' AND date LIKE ?'
                    params.append(f"{year}-{month:02d}-{day_int:02d}%")
                    search_parts.append(f"{day_int} {month_name} {year}")
            
            # ส่วนของ state
            if state_filter:
                if state_filter == "ไม่มี state":
                    # ค้นหาแบบไม่มี state (NULL หรือ empty)
                    query += ' AND (state IS NULL OR state = "")'
                    search_parts.append("ไม่มีสถานะ")
                else:
                    # ค้นหาตาม state ที่เลือก
                    query += ' AND state = ?'
                    params.append(state_filter)
                    search_parts.append(f"สถานะ: {state_filter}")
            
            # เรียงตามวันที่ล่าสุด
            query += ' ORDER BY date DESC'
            
            # สร้างข้อความค้นหา
            search_text = " | ".join(search_parts) if search_parts else "ทั้งหมด"
            
            # Query ข้อมูล
            conn = sqlite3.connect('pj.db')
            c = conn.cursor()
            c.execute(query, params)
            results = c.fetchall()
            conn.close()
            
            # Debug (สามารถเปิดใช้เพื่อตรวจสอบ)
            # print(f"Query: {query}")
            # print(f"Params: {params}")
            # print(f"ค้นหา: {search_text} -> พบ {len(results)} รายการ")
            
            # อัพเดท state
            state['dataorder'] = results
            state['search_text'] = search_text
            
            # รีเฟรชการแสดงผล
            refresh_order_display()
            
        except Exception as e:
            showlableorrer = Label(pdframe, font=('sarabun',18), 
                                text=f'⚠️เกิดข้อผิดพลาดในการค้นหา: {str(e)}',
                                fg=COLORS['danger'])
            showlableorrer.place(relx=0.5,rely=0.3)
            pdframe.after(3000,showlableorrer.destroy)
            
            # แสดงหน้าว่าง
            state['dataorder'] = []
            state['search_text'] = 'เกิดข้อผิดพลาด'
            refresh_order_display()

    def refresh_order_display():
        """รีเฟรชการแสดงผลคำสั่งซื้อ"""
        # ลบ widget เก่าที่เป็นข้อมูล (เก็บ header และ search bar)
        for widget in frameorderadd.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 1:  # ลบแถวที่ 2 เป็นต้นไป
                widget.destroy()
        
        # ใช้ข้อมูลจาก state
        current_data = state['dataorder']
        search_text = state.get('search_text', 'ทั้งหมด')
        
        # แสดงข้อมูลใหม่
        if not current_data:
            Label(frameorderadd, font=('sarabun', 14), 
                text=f'❌ ไม่พบคำสั่งซื้อ: {search_text}', 
                fg='red', pady=30).grid(row=2, column=0, columnspan=6, pady=20)
            
            Label(frameorderadd, font=('sarabun', 11), 
                text='กรุณาเลือกเงื่อนไขการค้นหาใหม่ หรือกดปุ่ม "📋 ทั้งหมด"', 
                fg='gray').grid(row=3, column=0, columnspan=6)
            return
        
        # กำหนดสีสำหรับแต่ละ state
        state_colors = {
            "ยังไม่ยืนยัน": "#FFA500",
            "ตกลงขาย": "#28A745",
            "ไม่ขาย": "#DC3545",
            "กำลังจัดส่ง": "#007BFF",
            "เกิดข้อผิดพลาด": "#DC3545",
            "ได้รับแล้ว": "#28A745",
            "ยกเลิกการสั่งซื้อ": "#6C757D",
            "ไม่ได้รับ": "#DC3545",
            "ขอร้องเรียนมีปัญหา": "#FFC107"
        }
        
        for i, dtod in enumerate(current_data):
            try:
                idorder, customerorder, pdorder, addressorder, telorder, dateorder, stateorder, textorder, imgorder = dtod
                
                # จัดการกับ state ที่เป็น None หรือ empty
                display_state = stateorder if stateorder else "ไม่ระบุ"
                state_color = state_colors.get(stateorder, "#666666")
                
                # แสดงข้อมูล
                Label(frameorderadd, font=('sarabun', 12), 
                    text=f'{customerorder}', width=25, anchor='w',
                    relief='solid', borderwidth=1, padx=5
                    ).grid(row=i+2, column=0, padx=2, pady=2, sticky='ew')
                
                Label(frameorderadd, font=('sarabun', 12), 
                    text=f'{pdorder}', width=30, anchor='w',
                    relief='solid', borderwidth=1, padx=5
                    ).grid(row=i+2, column=1, padx=2, pady=2, sticky='ew')
                
                # แสดงวันที่
                Label(frameorderadd, font=('sarabun', 11), 
                    text=f'{dateorder}', width=15, anchor='center',
                    relief='solid', borderwidth=1
                    ).grid(row=i+2, column=2, padx=2, pady=2, sticky='ew')
                
                # แสดงสถานะ (คอลัมน์ใหม่)
                labelshowstateorder_inadminorder = Label(frameorderadd, font=('sarabun', 11, 'bold'), 
                    text=f'{display_state}', width=15, anchor='center',
                    relief='solid', borderwidth=1, fg=state_color
                    )
                labelshowstateorder_inadminorder.grid(row=i+2, column=3, padx=2, pady=2, sticky='ew')
                
                # ปุ่มจัดการ
                Button(frameorderadd, font=('sarabun', 10), 
                    text='จัดการ', 
                    command=lambda idorderhave=idorder, numb=i+2, tateorder_adminorder1=labelshowstateorder_inadminorder: edit_order_munu(admincheckframe, idorderhave, numb, tateorder_adminorder1), 
                    bg=COLORS['warning'], fg='white', width=8
                    ).grid(row=i+2, column=4, padx=2, pady=2)
                
                # ลำดับ
                Label(frameorderadd, font=('sarabun', 12), 
                    text=f'{i+1}', width=5, anchor='center',
                    relief='solid', borderwidth=1
                    ).grid(row=i+2, column=5, padx=2, pady=2)
                
            except Exception as e:
                showlableorrer = Label(pdframe, font=('sarabun',18), text=f'⚠️ข้อผิดพลาดแถว {i}: {e}')
                showlableorrer.place(relx=0.5,rely=0.3)
                pdframe.after(3000,showlableorrer.destroy)
                continue
        
        # แสดงสถิติ
        Label(frameorderadd, font=('sarabun', 11, 'bold'), 
            text=f'✅ แสดง {len(current_data)} รายการ | {search_text}', 
            fg='green').grid(row=len(current_data)+2, column=0, columnspan=6, pady=10)

    def load_all_orders():
        """โหลดคำสั่งซื้อทั้งหมด"""
        try:
            conn = sqlite3.connect('pj.db')
            c = conn.cursor()
            c.execute('SELECT * FROM orders ORDER BY date DESC')
            state['dataorder'] = c.fetchall()
            state['search_text'] = 'ทั้งหมด'
            conn.close()
            
            # ล้างค่า combobox ทั้งหมด
            yearsl_order.set('')
            monthssl_order.set('')
            daysl_order.set('')
            statesl_order.set('')  # เพิ่มบรรทัดนี้
            
            refresh_order_display()
            
        except Exception as e:
            showlableorrer = Label(pdframe, font=('sarabun',18), 
                                text=f'⚠️เกิดข้อผิดพลาด: {e}',
                                fg=COLORS['danger'])
            showlableorrer.place(relx=0.5,rely=0.3)
            pdframe.after(3000,showlableorrer.destroy)

    #************************* สร้าง GUI *************************
    for widget in frameorderadd.winfo_children():
        widget.destroy()

    # Search bar
    dateorderframe = Frame(frameorderadd)
    dateorderframe.grid(row=0, column=0, columnspan=6, padx=5, pady=(5,10))

    # ปี
    Label(dateorderframe, font=('sarabun', 11), text='ปี').grid(row=0, column=0, padx=(5,2))
    yearsl_order = ttk.Combobox(dateorderframe, font=('sarabun', 11), 
                                state='readonly', values=[''] + years, width=6)
    yearsl_order.grid(row=0, column=1, padx=2)
    yearsl_order.set('')

    # เดือน
    Label(dateorderframe, font=('sarabun', 11), text='เดือน').grid(row=0, column=2, padx=2)
    monthssl_order = ttk.Combobox(dateorderframe, font=('sarabun', 11), 
                                values=[''] + months, width=10)
    monthssl_order.grid(row=0, column=3, padx=2)
    monthssl_order.set('')

    # วัน
    Label(dateorderframe, font=('sarabun', 11), text='วัน').grid(row=0, column=4, padx=2)
    daysl_order = ttk.Combobox(dateorderframe, font=('sarabun', 11), 
                            values=[''] + days, width=5)
    daysl_order.grid(row=0, column=5, padx=2)
    daysl_order.set('')

    # สถานะ (เพิ่มตรงนี้)
    Label(dateorderframe, font=('sarabun', 11), text='สถานะ').grid(row=0, column=6, padx=2)
    statesl_order = ttk.Combobox(dateorderframe, font=('sarabun', 11), 
                                values=[''] + ORDER_STATES + ['ไม่มี state'], 
                                width=15)
    statesl_order.grid(row=0, column=7, padx=2)
    statesl_order.set('')

    # ปุ่มค้นหา
    Button(dateorderframe, font=('sarabun', 10), text='🔍 ค้นหา', 
        command=lambda: get_orders_by_date(yearsl_order.get(), 
                                            monthssl_order.get(), 
                                            daysl_order.get(),
                                            statesl_order.get()),
        bg='#4CAF50', fg='white', width=8
        ).grid(row=0, column=8, padx=5)

    # ปุ่มแสดงทั้งหมด
    Button(dateorderframe, font=('sarabun', 10), text='📋 ทั้งหมด', 
        command=load_all_orders,
        bg='#2196F3', fg='white', width=8
        ).grid(row=0, column=9, padx=2)

    # Header (เพิ่มคอลัมน์สถานะ)
    Label(frameorderadd, font=('sarabun', 13, 'bold'), text='ผู้ซื้อ', 
        width=25, bg=COLORS['warning'], relief='raised', borderwidth=2
        ).grid(row=1, column=0, padx=2, pady=(5,2), sticky='ew')

    Label(frameorderadd, font=('sarabun', 13, 'bold'), text='สินค้า', 
        width=30, bg=COLORS['warning'], relief='raised', borderwidth=2
        ).grid(row=1, column=1, padx=2, pady=(5,2), sticky='ew')

    Label(frameorderadd, font=('sarabun', 13, 'bold'), text='วันที่สั่ง', 
        width=15, bg=COLORS['warning'], relief='raised', borderwidth=2
        ).grid(row=1, column=2, padx=2, pady=(5,2), sticky='ew')

    Label(frameorderadd, font=('sarabun', 13, 'bold'), text='สถานะ', 
        width=15, bg=COLORS['warning'], relief='raised', borderwidth=2
        ).grid(row=1, column=3, padx=2, pady=(5,2), sticky='ew')

    Label(frameorderadd, font=('sarabun', 13, 'bold'), text='จัดการ', 
        width=8, bg=COLORS['warning'], relief='raised', borderwidth=2
        ).grid(row=1, column=4, padx=2, pady=(5,2), sticky='ew')

    Label(frameorderadd, font=('sarabun', 13, 'bold'), text='ลำดับ', 
        width=5, bg=COLORS['warning'], relief='raised', borderwidth=2
        ).grid(row=1, column=5, padx=2, pady=(5,2), sticky='ew')

    # แสดงข้อมูลเริ่มต้น
    state['search_text'] = 'ทั้งหมด'
    refresh_order_display()
    mainaddproduct_menu()

#-----------------------------------------------------------------------------------------
def gotoroot_window(windownow,parent1=None):
    try:
        if not parent1: parent1=windownow
    except:
        parent1=windownow
    result = messagebox.askyesno("ยืนยันการออก", "คุณต้องการออกจากโปรแกรมหรือไม่?",parent=parent1)
    if result:   # ถ้ากด "ใช่" 
        root.deiconify()
        windownow.destroy()
    else: return
#-------------------------------------------------------------------------------------
def edit_product_munu(frameforadd,datapd0):
    for widget in frameforadd.winfo_children():
        widget.destroy()
    
    # ตัวแปรเก็บรูปภาพ
    current_images = {'img1': None, 'img2': None, 'img3': None, 'img4': None}
    img_labels = {}  # เก็บ label แสดงรูป

    #เซทข้อมูลลงในช่วงว่าง
    def setdataproducttoanybox():
        idpd0,namepd0,pricepd0,numberpd0,unitpd0,detailspd0,img1,img2,img3,img4,categorypd0 = datapd0
        refreshbtn.config(state=DISABLED)
        entryhavename.delete(0,END)
        entryhavename.insert(0,namepd0)
        entryhavenumber.delete(0,END)
        entryhavenumber.insert(0,numberpd0)
        entryhaveprice.delete(0,END)
        entryhaveprice.insert(0,pricepd0)
        texthavedetailspd.delete('1.0',END)
        texthavedetailspd.insert('1.0',detailspd0)
        boxhaveunitpd.set(unitpd0)
        if categorypd0:
            boxhavecategory.set(categorypd0)
        else:
            boxhavecategory.set('')
        
        # โหลดรูปภาพที่มีอยู่
        current_images['img1'] = img1
        current_images['img2'] = img2
        current_images['img3'] = img3
        current_images['img4'] = img4
        
        # แสดงรูปภาพ
        show_images()
        
        refreshbtn.config(state=NORMAL)

    # ฟังก์ชันแสดงรูปภาพ
    def show_images():
        for i, (key, img_data) in enumerate(current_images.items(), 1):
            if img_data and img_data != 'None':
                try:
                    
                    img_bytes = base64.b64decode(img_data)
                    img = Image.open(BytesIO(img_bytes))
                    
                    # ยืดให้เต็มกรอบเลย
                    img = img.resize((100,100), Image.Resampling.LANCZOS)
                    
                    photo = ImageTk.PhotoImage(img)
                    img_labels[key].config(image=photo, text='', bg='white',
                                        width=30, height=30)  # กำหนดขนาดคงที่
                    img_labels[key].image = photo
                except:
                    img_labels[key].config(image='', text=f'{i}', 
                                        font=('sarabun', 1, 'bold'), 
                                        fg='#cccccc', bg='white',
                                        width=30, height=30)  # กำหนดขนาดคงที่
            else:
                img_labels[key].config(image='', text=f'{i}', 
                                    font=('sarabun', 1, 'bold'), 
                                    fg='#cccccc', bg='white',
                                    width=30, height=30)  # กำหนดขนาดคงที่

    # ฟังก์ชันอัปโหลดรูปภาพ
    def upload_image(img_num):
        
        file_path = filedialog.askopenfilename(
            title=f"เลือกรูปภาพที่ {img_num}",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")]
        )
        
        if file_path:
            try:
                # เปิดและปรับขนาดรูป
                img = Image.open(file_path)
                img.thumbnail((800, 800), Image.Resampling.LANCZOS)
                
                # แปลงเป็น base64
                buffered = BytesIO()
                img.save(buffered, format="PNG")
                img_str = base64.b64encode(buffered.getvalue()).decode()
                
                # เก็บในตัวแปร
                current_images[f'img{img_num}'] = img_str
                
                # แสดงรูป
                show_images()
                
                showwhatcanadd = Label(admincheckframe,font=('sarabun',12),
                    text=f'✅ เพิ่มรูปที่ {img_num} แล้ว', fg=COLORS['success'])
                showwhatcanadd.place(relx=0.5,rely=0.85,anchor='center')
                admincheckframe.after(2000,showwhatcanadd.destroy)
                
            except Exception as e:
                showwhatcanadd = Label(admincheckframe,font=('sarabun',12),
                    text=f'❌ ไม่สามารถโหลดรูปได้', fg=COLORS['warning'])
                showwhatcanadd.place(relx=0.5,rely=0.85,anchor='center')
                admincheckframe.after(2000,showwhatcanadd.destroy)

    # ฟังก์ชันลบรูปภาพ
    def delete_image(img_num):
        current_images[f'img{img_num}'] = None
        show_images()
        showwhatcanadd = Label(admincheckframe,font=('sarabun',12),
            text=f'🗑️ ลบรูปที่ {img_num} แล้ว', fg=COLORS['warning'])
        showwhatcanadd.place(relx=0.5,rely=0.85,anchor='center')
        admincheckframe.after(2000,showwhatcanadd.destroy)
    #ลบสินค้า
    def deleteproductadmin():
        idpd0,namepd0,pricepd0,numberpd0,unitpd0,detailspd0,img1,img2,img3,img4,categorypd0 = datapd0
        askuser = messagebox.askyesno('⚠️การลบสินค้า',f'คุณต้องการลบสินค้า{namepd0}ทันทีหรือไม่',parent=admincheckframe)
        if askuser:
            try:
                conn = sqlite3.connect('pj.db')
                c = conn.cursor()
                c.execute('DELETE FROM product WHERE  id=?',(idpd0,))
                conn.commit()
                conn.close()
                showproduct_foradmin(pdframe)
                mainaddproduct_menu()
            except:
                showwhatcando = Label(admincheckframe,font=('sarabun',12),text=f'ผิดพลาดไม่สามารถลบได้ !', fg=COLORS['danger'])
                showwhatcando.place(relx=0.5,rely=0.85,anchor='center')
                admincheckframe.after(3000,showwhatcando.destroy)
        else:pass

    #การอัปเดทรายละเอียดสินค้าแบบมีเงื่อนไขด้วย
    def updatedataproduct():
        idpd0,namepd0,pricepd0,numberpd0,unitpd0,detailspd0,img1,img2,img3,img4,category0 = datapd0
        nameup = entryhavename.get()
        priceup = entryhaveprice.get()
        numberup = entryhavenumber.get()
        unitup = boxhaveunitpd.get()
        detailsup = texthavedetailspd.get("1.0", "end-1c")
        categoryup = boxhavecategory.get()

        try:
            pricetest = float(priceup)
            numbertest = int(numberup)
        except ValueError:
            showwhatcanadd = Label(admincheckframe,font=('sarabun',14),text='❌กรุณากรอกข้อมูลตัวเลขให้ถูกต้อง', fg=COLORS['warning'])
            showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
            admincheckframe.after(3000,showwhatcanadd.destroy)
            return
        if len(nameup)>33 or pricetest>999999999999 or pricetest<0 or numbertest>999999999999 or numbertest<1:
                showwhatcanadd = Label(admincheckframe,font=('sarabun',14),
                    text=f'⚠️ชื่อและราคาหรือจำนวนยาวหรือสั้นเกินไป', fg=COLORS['warning'])
                showwhatcanadd.place(relx=0.5, rely=0.8, anchor='center')
                admincheckframe.after(3000, showwhatcanadd.destroy)
                return
        
        conn = sqlite3.connect('pj.db')
        c=conn.cursor()
        # อัปเดตทั้งข้อมูลและรูปภาพ
        c.execute('''UPDATE product SET name=?,price=?,number=?,unit=?,details=?,
                     img1=?,img2=?,img3=?,img4=?,category=? WHERE id=?''',
                  (nameup, priceup, numberup, unitup, detailsup,
                   current_images['img1'], current_images['img2'], 
                   current_images['img3'], current_images['img4'],categoryup, idpd0))
        conn.commit()
        c.execute('SELECT * FROM product WHERE id=?',(idpd0,))
        datapd02 = c.fetchone()
        conn.close()
        
        showproduct_foradmin(pdframe)
        idpd0,namepd0,pricepd0,numberpd0,unitpd0,detailspd0,img1,img2,img3,img4,categorypd0 = datapd02
        refreshbtn.config(state=DISABLED)
        entryhavename.delete(0,END)
        entryhavename.insert(0,namepd0)
        entryhavenumber.delete(0,END)
        entryhavenumber.insert(0,numberpd0)
        entryhaveprice.delete(0,END)
        entryhaveprice.insert(0,pricepd0)
        texthavedetailspd.delete('1.0',END)
        texthavedetailspd.insert('1.0',detailspd0)
        boxhaveunitpd.set(unitpd0)
        if categorypd0:
            boxhavecategory.set(categorypd0)
        else:
            boxhavecategory.set('')
        
        # อัปเดตรูปภาพ
        current_images['img1'] = img1
        current_images['img2'] = img2
        current_images['img3'] = img3
        current_images['img4'] = img4
        show_images()
        
        refreshbtn.config(state=NORMAL)
        showwhatcanadd = Label(admincheckframe,font=('sarabun',14),text='😀อัปเดตข้อมูลแล้ว', fg=COLORS['success'])
        showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
        admincheckframe.after(3000,showwhatcanadd.destroy)

    #************************************
    Button(frameforadd,font=('sarabun',14),text='🔙', command=mainaddproduct_menu, fg=COLORS['text_light'],bg=COLORS['background'],bd=0).grid(row=0,column=0,pady=(0,15))
    refreshbtn = Button(frameforadd,font=('sarabun',14),text='🔄️', command=setdataproducttoanybox, fg=COLORS['text_light'],bg=COLORS['background'],bd=0)
    refreshbtn.grid(row=0,column=1,pady=(0,15),sticky='w')

    Label(frameforadd,font=('sarabun',14),text='ชื่อ', bg=COLORS['background']).grid(row=1,column=0,pady=(0,10))
    entryhavename = ttk.Entry(frameforadd,font=('sarabun',14),width=60)
    entryhavename.grid(row=1,column=1,pady=(0,10),sticky='w')

    Label(frameforadd,font=('sarabun',14),text='ราคา', bg=COLORS['background']).grid(row=2,column=0,pady=(0,10))
    entryhaveprice = ttk.Entry(frameforadd,font=('sarabun',14),width=60)
    entryhaveprice.grid(row=2,column=1,pady=(0,10),sticky='w')

    Label(frameforadd,font=('sarabun',14),text='จำนวน', bg=COLORS['background']).grid(row=3,column=0,pady=(0,10))
    entryhavenumber = ttk.Entry(frameforadd,font=('sarabun',14),width=60)
    entryhavenumber.grid(row=3,column=1,pady=(0,10),sticky='w')

    Label(frameforadd,font=('sarabun',14),text='หน่วย', bg=COLORS['background']).grid(row=4,column=0,pady=(0,10))
    boxhaveunitpd = ttk.Combobox(frameforadd,font=('sarabun',14),width=40, values=['กิโลกรัม', 'ตัน', 'ขีด', 'ลิตร', 'มิลลิลิตร', 'ถุง', 'แพ็ค', 'ชิ้น', 'กล่อง', 'ต้น', 'ชุด'])
    boxhaveunitpd.grid(row=4,column=1,pady=(0,10),sticky='w')

    Label(frameforadd,font=('sarabun',14),text='เพิ่มเติม', bg=COLORS['background']).grid(row=5,column=0,pady=(0,10),sticky='nw')
    texthavedetailspd = Text(frameforadd,font=('sarabun',12), width=72,height=10)
    texthavedetailspd.grid(row=5,column=1,pady=(0,10),sticky='w')

    Label(frameforadd,font=('sarabun',14),text='ประเภท', bg=COLORS['background']).grid(row=6,column=0)
    boxhavecategory = ttk.Combobox(frameforadd,font=('sarabun',14),width=40, values=["","ผัก", "ผลไม้", "เมล็ด", "ดอกไม้", "ผลิตภัณฑ์จากสัตว์", "ข้าว", "พืชไร่", "อื่นๆ"],state='readonly')
    boxhavecategory.grid(row=6,column=1,sticky='w')

    Button(frameforadd,font=('sarabun',18),text='🪶แก้ไขรายละเอียดสินค้า', command=updatedataproduct, width=20,bg=COLORS['primary'],fg='white').grid(row=8,column=1,padx=10,pady=(30,2),sticky='e')
    Button(frameforadd,font=('sarabun',12),text='🗑️ลบสินค้า', command=deleteproductadmin, width=31,bg=COLORS['danger'],fg='white').grid(row=9,column=1,padx=10,sticky='e')
    # Frame สำหรับรูปภาพ
    Label(frameforadd,font=('sarabun',14),text='รูปภาพ').grid(row=7,column=0,sticky='nw',pady=(10,0))
    img_frame = Frame(frameforadd)
    img_frame.grid(row=7,column=1,sticky='w',pady=(10,10))

    # สร้างปุ่มสำหรับรูป 1-4
    for i in range(1, 5):
        btn_frame = Frame(img_frame)
        btn_frame.pack(side='left', padx=5)
        
        # Label แสดงรูป/หมายเลข
        img_label = Label(btn_frame, text=f'{i}', width=10, height=5, 
                         relief='solid', bd=1, bg='white')
        img_label.pack()
        img_label.pack_propagate(False)
        img_labels[f'img{i}'] = img_label
        
        # ปุ่มอัปโหลด
        Button(btn_frame, text='📤', font=('sarabun',10),
               command=lambda n=i: upload_image(n)).pack(side='left', padx=2)
        
        # ปุ่มลบ
        Button(btn_frame, text='🗑️', font=('sarabun',10), fg='red',
               command=lambda n=i: delete_image(n)).pack(side='left')

    setdataproducttoanybox()

#---------------------------------------------------------------------------------------
def edit_order_munu(frameforadd, idorder, numb, tateorder_adminorder1):
    for widget in frameforadd.winfo_children():
        widget.destroy()   
    conn = sqlite3.connect('pj.db')
    c = conn.cursor()
    c.execute('SELECT * FROM orders WHERE id=?', (idorder,))
    dataorder = c.fetchone()
    conn.close()  
    if dataorder is None:
        return  # ไม่พบ order
    idorder, customerorder, pdorder, addressorder, telorder, dateorder, stateorder, textorder, imgorder = dataorder
    
    # สร้าง Canvas และ Scrollbar
    canvas = Canvas(frameforadd, bg='white', highlightthickness=0)
    scrollbar = Scrollbar(frameforadd, orient='vertical', command=canvas.yview)
    scrollable_frame = Frame(canvas, bg='white')   
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )   
    canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
    canvas.configure(yscrollcommand=scrollbar.set)   
    # ปรับ width ของ scrollable_frame ให้เต็ม canvas
    def _configure_canvas(event):
        canvas.itemconfig(canvas_window, width=event.width)  
    canvas.bind("<Configure>", _configure_canvas)  
    # Pack Canvas และ Scrollbar
    scrollbar.pack(side='right', fill='y')
    canvas.pack(side='left', fill='both', expand=True)  

    # --- เนื้อหาใน scrollable_frame ---   **********************************************
    # หัวข้อผู้ซื้อ
    Label(scrollable_frame, font=('sarabun', 18, 'bold'), text='👤 ผู้ซื้อ', 
        bg='#f0f8ff', fg='#2c3e50', anchor='w', 
        padx=10, pady=5).grid(row=0, column=0, sticky='ew', pady=(0,5), padx=(10,20))
    # รายละเอียดผู้ซื้อ - ใช้ Text widget
    buyer_frame = Frame(scrollable_frame, bg='white')
    buyer_frame.grid(row=1, column=0, sticky='ew', pady=(0,10), padx=(10,20))

    buyer_text = Text(buyer_frame, font=('sarabun', 13),
        bg='white', fg='#34495e', wrap='word', 
        height=6, relief='flat', padx=15, pady=8, cursor='arrow')
    buyer_text.insert('1.0', f'  ชื่อ: {customerorder}\n  ที่อยู่: {addressorder}\n  เบอร์: {telorder}\n  ลำดับ: {numb}')
    buyer_text.config(state='disabled')  # ไม่ให้แก้ไข
    buyer_text.pack(fill='both', expand=True)
    
    # หัวข้อสินค้า
    Label(scrollable_frame, font=('sarabun', 18, 'bold'), text='🌱 สินค้า', 
        bg='#f0fff0', fg='#2c3e50', anchor='w',
        padx=10, pady=5).grid(row=2, column=0, sticky='ew', pady=(0,5), padx=(10,20))
    
    # รายละเอียดสินค้า - ใช้ Text widget
    product_frame = Frame(scrollable_frame, bg='white')
    product_frame.grid(row=3, column=0, sticky='ew', pady=(0,10), padx=(10,20))
    
    product_text = Text(product_frame, font=('sarabun', 13), 
        bg='white', fg='#34495e', wrap='word', 
        height=min(int((textorder.count('\n'))*2), 40), relief='flat',
        padx=8, pady=8, cursor='arrow')
    product_text.insert('1.0', f'  {textorder}')
    product_text.config(state='disabled')  # ไม่ให้แก้ไข
    product_text.pack(fill='both', expand=True)
    
    # เวลาที่ซื้อ - ใช้ Text widget
    time_frame = Frame(scrollable_frame, bg='#fffacd')
    time_frame.grid(row=4, column=0, sticky='ew', pady=(0,10), padx=(10,20))
    
    time_text = Text(time_frame, font=('sarabun', 18, 'bold'),
        bg='#fffacd', fg='#2c3e50', wrap='word',
        height=1, relief='flat', padx=10, pady=5, cursor='arrow')
    time_text.insert('1.0', f'⌚ เวลาที่ซื้อ: {dateorder}')
    time_text.config(state='disabled')
    time_text.pack(fill='both', expand=True)
    
    # Label สำหรับรูป
    img_label = Label(scrollable_frame, anchor='w', bg='white', bd=2, relief='groove')
    img_label.grid(row=5, column=0, pady=10, padx=(10,20), sticky='w')

    if imgorder and imgorder != 'None':
        try:
            img_bytes = base64.b64decode(imgorder)
            img = Image.open(BytesIO(img_bytes))
            img.thumbnail((400, 400), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            img_label.config(image=photo)
            img_label.image = photo  # เก็บ reference
        except Exception as e:
            img_label.config(text="  ไม่สามารถโหลดรูปภาพได้  ", 
                            font=('sarabun', 12), fg='#e74c3c', padx=20, pady=20)
    else:
        img_label.config(text="  ไม่มีรูปภาพ  ", 
                        font=('sarabun', 12), fg='#95a5a6', padx=20, pady=20)
    
    # Frame สำหรับปุ่มและ Combobox
    control_frame = Frame(scrollable_frame, bg='white')
    control_frame.grid(row=6, column=0, sticky='ew', pady=10, padx=(10,20))
    
    status_combo = ttk.Combobox(control_frame, font=('sarabun', 14),
        values=["ยังไม่ยืนยัน","ตกลงขาย","ไม่ขาย","กำลังจัดส่ง","เกิดข้อผิดพลาด"], 
        state='readonly', width=20)
    status_combo.set(stateorder if stateorder else "ยังไม่ยืนยัน")
    status_combo.pack(side='left', padx=(0,10))
    
    def save_status():
        try:
            new_status = status_combo.get()
            conn = sqlite3.connect('pj.db')
            c = conn.cursor()
            c.execute('UPDATE orders SET state=? WHERE id=?', (new_status, idorder))
            conn.commit()
            conn.close()
            messagebox.showinfo("สำเร็จ", "อัปเดตสถานะเรียบร้อย")
            tateorder_adminorder1.config(text=new_status,fg="#7A7A7A")
        except:messagebox.showinfo("ไม่สำเร็จ", "⚠️มีปัญหา")
    
    Button(control_frame, font=('sarabun', 12), text='ตกลง', 
        bg=COLORS['primary'], fg='white', padx=20, 
        command=save_status).pack(side='right')
    
    # Configure column weight
    scrollable_frame.grid_columnconfigure(0, weight=1)

#----------------------------------------------------------------------------------------
def showdetailsuser_foruser(mainwindowadd):
    global detailsuserwindow
    try: detailsuserwindow.destroy()
    except: pass       
    detailsuserwindow = Toplevel(mainwindowadd)
    detailsuserwindow.geometry(f'{int(screen_width/2)}x{screen_height}+0+0')
    detailsuserwindow.title('👤ลายละเอียดผู้ใช้')
    detailsuserwindow.config(bg=COLORS['background'])
    conn = sqlite3.connect('pj.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE mail=?',(usernow,))
    datauser0 = c.fetchone()
    conn.close()
    iduser,mailuser,passworduser,nameuser,addressuser,teluser,detailsuser,img1,img2,img3 = datauser0


    def toggle_password2():
        if entry_password2.cget('show') == "*":
            # แสดงรหัสผ่าน
            entry_password2.config(show="")
            entry_password22.config(show="")
            btn_showpassword.config(text="🙈ซ่อนรหัสผ่าน")
        else:
            # ซ่อนรหัสผ่าน
            entry_password2.config(show="*")
            entry_password22.config(show="*")
            btn_showpassword.config(text="👁️แสดงรหัสผ่าน")
    def checksigninbutton():
        if agree1.get() == 1:
            signinbt.config(state=NORMAL,bg=COLORS['accent'])
        else:
            signinbt.config(state=DISABLED,bg=COLORS['border'])
    def orderuser_show():
        try: btnandentry_detailsuser.grid_forget()
        except: pass
        for widget in orderuserframe.winfo_children():
            widget.destroy()
        orderuserframe.grid(row=1, column=0, sticky='ew', pady=(0, 40))

        conn = sqlite3.connect('pj.db')
        c = conn.cursor()
        c.execute('SELECT * FROM orders WHERE customer=?',(usernow,))
        dataorder = c.fetchall()
        conn.close()
        
        orderuserframe.grid(row=1,column=0,sticky='ew',pady=(0,40))
        for i,order1 in enumerate(dataorder):
            idorder,customerorder,productorder,addressorder,telorder,dateorder,stateorder,textorder,imgorer = order1
            textorderuser = Text(orderuserframe,font=('sarabun',16), wrap='word',width=45,height=8)
            textorderuser.grid(row=i+1,column=0,pady=(0,20))
            textorderuser.insert('1.0',f'  {i+1}.สินค้า: {productorder}\n\n  เวลา: {dateorder}\n\n  สถานะล่าสุด: {stateorder}\n\n{textorder}\n\n  ที่อยู่ที่แสดง: {addressorder}\n\n  เบอร์ที่แสดง: {telorder}')
            statethisorder = ttk.Combobox(orderuserframe,font=('sarabun',14), values=["ได้รับแล้ว","ยกเลิกการสั่งซื้อ","ไม่ได้รับ","ขอร้องเรียนมีปัญหา"], width=15,height=2,state='readonly')
            statethisorder.grid(row=i+1,column=1,sticky='n')
            Button(orderuserframe,font=('sarabun',14),text='ตกลง', command=lambda idordersl=idorder, statesl=statethisorder:orderset_foruser(idordersl,statesl.get(),orderuserframe)).grid(row=i+1,column=1,sticky='ew')

            if stateorder is None: stateorder=''
            statethisorder.set(stateorder)
        Text(orderuserframe,font=('sarabun',16), wrap='word',width=45,height=8).grid()

    def btnandentryuser_show():
        try: orderuserframe.grid_forget()
        except: pass
        btnandentry_detailsuser.grid(row=2,column=0,sticky='nesw',pady=(0,40))  
        canvasuser.configure(scrollregion=canvasuser.bbox("all"))
        canvasuser.configure(yscrollcommand=scrollbar.set)    
    def editdetails_user(signinframe,passwordadd1,passwordadd2,nameadd,addressadd,teladd,idadd):
        if passwordadd1 != passwordadd2:
            showwhatcanadd = Label(signinframe,font=('Arial',14),text='ยืนยันรหัสผ่านไม่ถูกต้อง !', fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
            signinbt.after(3000,showwhatcanadd.destroy)
            return
        elif len(nameadd) > 25 or len(nameadd) < 5 or len(passwordadd1) > 15 or len(passwordadd1) < 8 or len(teladd) != 10:
            showwhatcanadd = Label(signinframe,font=('Arial',14),text=' ชื่อรหัสผ่านยาวหรือสั้นเกินไป เบอร์ต้อง10ตัว !', fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
            signinbt.after(3000,showwhatcanadd.destroy)
            return
        try:#ลงชื่อเข้าในฐานข้อมูล
            teladd = int(teladd)
            conn = sqlite3.connect('pj.db')
            c = conn.cursor()
            c.execute('UPDATE users SET password=?, name=?, address=?, tel=? WHERE id=?',(passwordadd1, nameadd, addressadd, teladd, idadd))
            conn.commit()
            conn.close()
            showwhatcanadd = Label(signinframe,font=('Arial',14),text='แก้ไขสำเร็จ😀 ออกจากระบบแล้วเข้าใหม่เพื่ออัปเดตข้อมูลท่าน⚠️', fg=COLORS['success'])
            showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
            result = messagebox.askyesno("✅ ต้องการออกหรือไม่ ?", "⚠️คุณได้อัปเดตข้อมูลพื้นฐานแล้ว ออกจากบัญชีแล้วลงชื่อเข้าใช้อีกครั้ง เพื่ออัปเดตข้อมูลที่เปลี่ยน",parent=mainwindowadd)
            if result:   # ถ้ากด "ใช่" 
                root.deiconify()
                mainwindowadd.destroy()
            else: return
        except:
            showwhatcanadd = Label(signinframe,font=('Arial',14),text='แก้ไขไม่สำเร็จ เบอร์ผิดพลาดหรือต้องไม่ซ้ำ  !', fg=COLORS['danger'])
            showwhatcanadd.place(relx=0.5,rely=0.8,anchor='center')
            signinframe.after(3000,showwhatcanadd.destroy)
            
    #เมนูหน้าต่าง***
    menu_detailsuser = Frame(detailsuserwindow)
    menu_detailsuser.pack(side='top',fill='x')
    Button(menu_detailsuser,font=('sarabun',12),text='🔙ออกจากบัญชีนี้', command=lambda:gotoroot_window(mainwindowadd,detailsuserwindow), bg=COLORS['danger'],fg='white',width=20).grid(row=0,column=0)
    Button(menu_detailsuser,font=('sarabun',12),text='👤ลายละเอียดพื้นฐานของคุณ', command=btnandentryuser_show, bg=COLORS['primary'],fg='white',width=20).grid(row=0,column=1)
    Button(menu_detailsuser,font=('sarabun',12),text='📃รายการสั่งซื้อ', command=orderuser_show, bg=COLORS['warning'],fg='white',width=20).grid(row=0,column=2)
    #****************************
    canvasuser = Canvas(detailsuserwindow, bg=COLORS['background'])
    canvasuser.pack(side=LEFT, fill=BOTH, expand=1)
    # สร้าง Scrollbar แนวตั้ง
    scrollbar = Scrollbar(detailsuserwindow, orient=VERTICAL, width=25, command=canvasuser.yview)
    scrollbar.pack(side=RIGHT, fill=Y)
    # เชื่อม Canvas กับ Scrollbar
    canvasuser.configure(yscrollcommand=scrollbar.set)
    # สร้าง Frame ภายใน Canvas สำหรับใส่ widget จริง***
    detailsuserframe = Frame(canvasuser, bg=COLORS['background'])
    canvasuser.create_window((0,0), window=detailsuserframe, anchor="nw")
    # ฟังก์ชันการเลือนหน้าต่าง
    def update_scrollregion(event):
        canvasuser.configure(scrollregion=canvasuser.bbox("all"))
    detailsuserframe.bind("<Configure>", update_scrollregion)
    #**********************************

    btnandentry_detailsuser = Frame(detailsuserframe,bg=COLORS['background'])#***
    orderuserframe = Frame(detailsuserframe,bg=COLORS['background'])#***
    btnandentry_detailsuser.grid(row=2,column=0,sticky='nesw') 
    try:
        # ถอดรหัส base64 → bytes
        img_data = base64.b64decode(img1)
        # แปลงเป็น Image ของ PIL
        image = Image.open(io.BytesIO(img_data))
        image = image.resize((int(screen_width/12), int(screen_width/12)))
        img_tk = ImageTk.PhotoImage(image)
    except:img_tk = None

    name1=StringVar()
    password1=StringVar()
    password2=StringVar()
    mail1=StringVar()
    tel1=StringVar()
    if img_tk is not None:
        imageuser = Label(btnandentry_detailsuser, image=img_tk, bg="#D0D0D0")
        imageuser.img_ref = img_tk  # <-- เก็บ reference ไว้
        imageuser.place(relx=0.5,rely=0.1,anchor='center',width=int(screen_width/12),height=int(screen_width/12))
    else:
        imageuser = Label(btnandentry_detailsuser,font=('sarabun',14),text='👤', bg="#D0D0D0")
        imageuser.place(relx=0.5,rely=0.1,anchor='center',width=int(screen_width/12),height=int(screen_width/12))
    imageuser.bind("<Button-1>", lambda e: addimageuser_foruser(detailsuserwindow,imageuser))
    imageuser.bind("<Enter>", lambda e: imageuser.config(bg="#ffddab"))
    imageuser.bind("<Leave>", lambda e: imageuser.config(bg="#D0D0D0"))
    Label(btnandentry_detailsuser,font=('sarabun',12),text='ชื่อ', bg=COLORS['background']).grid(row=1,column=0,pady=(180,15))
    ttk.Entry(btnandentry_detailsuser,font=('sarabun',18),textvariable=name1, width=48).grid(row=1,column=1,pady=(180,15))

    Label(btnandentry_detailsuser,font=('sarabun',12),text='เมลล์', bg=COLORS['background']).grid(row=2,column=0)
    Entry(btnandentry_detailsuser,font=('sarabun',18),textvariable=mail1, width=48,state='readonly').grid(row=2,column=1,pady=(0,15),sticky='w')

    Label(btnandentry_detailsuser,font=('sarabun',12),text='รหัสผ่าน', bg=COLORS['background']).grid(row=3,column=0)
    entry_password2 = ttk.Entry(btnandentry_detailsuser,font=('sarabun',18),textvariable=password1, show='*',width=48)
    entry_password2.grid(row=3,column=1,pady=(0,15),sticky='w')

    Label(btnandentry_detailsuser,font=('sarabun',12),text='ยืนยันรหัสผ่าน', bg=COLORS['background']).grid(row=4,column=0)
    entry_password22 = ttk.Entry(btnandentry_detailsuser,font=('sarabun',18),textvariable=password2, show='*',width=48)
    entry_password22.grid(row=4,column=1,pady=(0,15),sticky='w')

    Label(btnandentry_detailsuser,font=('sarabun',12),text='เบอร์', bg=COLORS['background']).grid(row=5,column=0)
    ttk.Entry(btnandentry_detailsuser,font=('sarabun',18),textvariable=tel1, width=48).grid(row=5,column=1,pady=(0,15),sticky='w')

    Label(btnandentry_detailsuser,font=('sarabun',12),text='ที่อยู่', bg=COLORS['background']).grid(row=6,column=0,sticky='n')
    address_box = tk.Text(btnandentry_detailsuser, width=52, height=5, font=('Sarabun', 16))
    address_box.grid(row=6,column=1,pady=(0,15),sticky='w') #ดึงข้อความมาใช้ address_box.get("1.0", "end-1c")

    signinbt = Button(btnandentry_detailsuser, command=lambda:editdetails_user(detailsuserwindow,password1.get(),password2.get(),name1.get(),address_box.get('1.0','end-1c'),tel1.get(),iduser), font=('sarabun',20),text='🪶แก้ไข',bg=COLORS['border'],fg='white',bd=1)
    signinbt.grid(row=7,column=1,sticky='e')
    btn_showpassword = Button(btnandentry_detailsuser,font=('sarabun',14),text='👁️แสดงรหัสผ่าน', command=toggle_password2, width=15,bd=0,bg=COLORS['background'])
    btn_showpassword.grid(row=7,column=1,sticky='w')

    agree1 = IntVar()
    checkbutt1 = Checkbutton(btnandentry_detailsuser,font=('sarabun',12),text='⚠️ต้องการแก้ไขข้อมูล', variable=agree1,command=checksigninbutton, bg=COLORS['background'])
    checkbutt1.grid(row=8,column=1,pady=40,columnspan=1)

    name1.set(nameuser)
    password1.set(passworduser)
    password2.set(passworduser)
    mail1.set(mailuser)
    tel1.set(teluser)
    address_box.insert('1.0',addressuser)

#-------------------------------------------------------------------------------------------
def orderset_foruser(idorder, dataorder, frameforadd=None):
    try:
        conn = sqlite3.connect('pj.db')
        c = conn.cursor()

        # ดึง state ปัจจุบันของออเดอร์
        c.execute('SELECT state FROM orders WHERE id=?', (idorder,))
        result = c.fetchone()

        # ตรวจว่ามีข้อมูลหรือไม่
        if result is None:
            conn.close()
            messagebox.showinfo('⚠️ ไม่พบคำสั่งซื้อ', 'ไม่พบรหัสคำสั่งซื้อนี้ในระบบ', parent=frameforadd)
            return

        stateorder = result[0]  # ดึงค่าจาก tuple เช่น ('ตกลงขาย',)

        # 💥 เพิ่มเงื่อนไข: ห้ามยกเลิกถ้ากำลังจัดส่ง
        if stateorder == 'กำลังจัดส่ง' and dataorder == 'ยกเลิกการสั่งซื้อ':
            conn.close()
            messagebox.showinfo('⚠️ ไม่สามารถยกเลิกได้', 'สินค้ากำลังจัดส่งแล้ว ไม่สามารถยกเลิกได้', parent=frameforadd)
            return
        
        if stateorder == 'ได้รับแล้ว' and dataorder!='ขอร้องเรียนมีปัญหา':
            conn.close()
            messagebox.showinfo('⚠️ ไม่สามารถเปลี่ยนได้', 'คุณได้ยืนยันว่าได้รับสินค้าแล้ว', parent=frameforadd)
            return
        
        if stateorder == 'ขอร้องเรียนมีปัญหา':
            conn.close()
            messagebox.showinfo('⚠️ ไม่สามารถเปลี่ยนได้', 'รอการยืนยันจากร้าน สามารถติดต่อร้านโดยตรงเกี่ยวกับปัญกาเพิ่มเติม', parent=frameforadd)
            return

        # กรณีที่ผู้ใช้กดยืนยันว่า "ได้รับแล้ว"
        if dataorder == 'ได้รับแล้ว':
            if stateorder in ('ตกลงขาย', 'กำลังจัดส่ง'):
                c.execute('UPDATE orders SET state=? WHERE id=?', (dataorder, idorder))
                conn.commit()
            else:
                conn.close()
                messagebox.showinfo('⚠️ ไม่แนะนำ', 'ร้านยังไม่ยืนยันหรือจัดส่งเลย', parent=frameforadd)
                return
        else:
            # อัปเดตสถานะอื่นๆ (เช่น ยกเลิก, รอยืนยัน, ฯลฯ)
            c.execute('UPDATE orders SET state=? WHERE id=?', (dataorder, idorder))
            conn.commit()
        frameforadd.update()
        messagebox.showinfo('✅ สำเร็จ', 'อัปเดตสถานะเรียบร้อยแล้ว', parent=frameforadd)

    except Exception as e:
        messagebox.showinfo('⚠️ ผิดพลาด', f'ไม่สามารถอัปเดตสถานะได้\n{e}', parent=frameforadd)

    finally:
        conn.close()
#----------------------------------------------------------------------------------------
def aboutususer_window(): #ที่จริงมันคือ aboutus แสดงภาพ ที่เกี่ยวกับลายละเอียดการติดต่อผู้พัฒนา
    global aboutususerwindow
    try: aboutususerwindow.destroy()
    except: pass
    aboutususerwindow = Toplevel(root)
    aboutususerwindow.title("เกี่ยวกับเรา")
    aboutususerwindow.geometry('+0+0')

    # โหลดภาพจากไฟล์
    img = Image.open("aboutus.png")  # ชื่อไฟล์ต้องอยู่ในโฟลเดอร์เดียวกับโปรแกรม
    imgyk = ImageTk.PhotoImage(img)

    # แสดงภาพ
    lbl = Label(aboutususerwindow, image=imgyk)
    lbl.image = imgyk  # 💡 เก็บ reference ไว้ไม่ให้ภาพหาย
    lbl.pack()
#---------------------------------------------------------------------------------------------
def forget_password_window():
    global forgetpasswordwindow
    try:
        forgetpasswordwindow.destroy()
    except:
        pass

    def show_error(message):
        """ฟังก์ชันแสดงข้อความ error"""
        error_label = Label(
            forgetpasswordwindow,
            font=('Sarabun', 14),
            text=message,
            fg='#E74C3C',
            bg='#FCE4E4',
            padx=10,
            pady=5
        )
        error_label.grid(row=7, column=0, columnspan=2, pady=10, sticky='ew')
        forgetpasswordwindow.after(3000, error_label.destroy)

    def show_success(message):
        """ฟังก์ชันแสดงข้อความสำเร็จ"""
        success_label = Label(
            forgetpasswordwindow,
            font=('Sarabun', 14),
            text=message,
            fg='#27AE60',
            bg='#D5F4E6',
            padx=10,
            pady=5
        )
        success_label.grid(row=7, column=0, columnspan=2, pady=10, sticky='ew')
        forgetpasswordwindow.after(3000, success_label.destroy)

    def check_forgetpassword():
        password1check = password1forgetet.get().strip()
        password2check = password2forgetet.get().strip()
        mailcheck = mailforgetet.get().strip()
        namecheck = nameforgetet.get().strip()
        telcheck = telforgetet.get().strip()
        
        if not all([password1check, password2check, mailcheck, namecheck, telcheck]):
            show_error('⚠️ กรุณากรอกข้อมูลให้ครบทุกช่อง')
            return
        
        if password1check != password2check:
            show_error('⚠️ ยืนยันรหัสผ่านไม่ตรงกัน')
            return
        
        if len(password1check) < 8 or len(password1check) > 15:
            show_error('⚠️ รหัสผ่านต้องมี 8-15 ตัวอักษร')
            return
        
        if len(namecheck) < 5 or len(namecheck) > 25:
            show_error('⚠️ ชื่อต้องมี 5-25 ตัวอักษร')
            return
        
        if len(telcheck) != 10:
            show_error('⚠️ เบอร์โทรต้องมี 10 หลัก')
            return
        
        try:
            telcheck_int = int(telcheck)
        except ValueError:
            show_error('⚠️ เบอร์โทรต้องเป็นตัวเลขเท่านั้น')
            return
        
        conn = None
        try:
            conn = sqlite3.connect('pj.db')
            c = conn.cursor()
            c.execute('SELECT id, name, password, tel FROM users WHERE mail=?', (mailcheck,))
            datauser = c.fetchone()
        except sqlite3.Error as e:
            show_error(f'❌ เกิดข้อผิดพลาด: {e}')
            if conn:
                conn.close()
            return
        finally:
            if conn:
                conn.close()
        
        if not datauser:
            show_error('❌ ไม่พบอีเมลนี้ในระบบ')
            return
        
        idhave, namehave, passwordhave, telhave = datauser
        
        if namehave.strip() != namecheck.strip():
            show_error('❌ ชื่อไม่ถูกต้อง')
            return
        
        if int(telhave) != telcheck_int:
            show_error('❌ เบอร์โทรศัพท์ไม่ถูกต้อง')
            return
        
        conn = None
        try:
            conn = sqlite3.connect('pj.db')
            c = conn.cursor()
            c.execute('UPDATE users SET password=? WHERE mail=?', (password2check, mailcheck))
            conn.commit()
            
            mailforgetet.delete(0, 'end')
            nameforgetet.delete(0, 'end')
            telforgetet.delete(0, 'end')
            password1forgetet.delete(0, 'end')
            password2forgetet.delete(0, 'end')
            
            show_success('✅ เปลี่ยนรหัสผ่านสำเร็จ!')
            forgetpasswordwindow.after(2000, forgetpasswordwindow.destroy)
            
        except sqlite3.Error as e:
            show_error(f'❌ อัพเดทล้มเหลว: {e}')
        finally:
            if conn:
                conn.close()

    # UI เหมือนเดิม...
    forgetpasswordwindow = Toplevel(root)
    forgetpasswordwindow.title('เปลี่ยนรหัสผ่าน')
    forgetpasswordwindow.geometry('500x450')
    forgetpasswordwindow.configure(bg='#F0F3F4')
    forgetpasswordwindow.resizable(False, False)
    
    forgetpasswordwindow.update_idletasks()
    width = forgetpasswordwindow.winfo_width()
    height = forgetpasswordwindow.winfo_height()
    x = (forgetpasswordwindow.winfo_screenwidth() // 2) - (width // 2)
    y = (forgetpasswordwindow.winfo_screenheight() // 2) - (height // 2)
    forgetpasswordwindow.geometry(f'{width}x{height}+{x}+{y}')
    
    title_frame = Frame(forgetpasswordwindow, bg='#3498DB', height=60)
    title_frame.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 20))
    
    Label(
        title_frame,
        font=('Sarabun', 18, 'bold'),
        text='🔐 เปลี่ยนรหัสผ่าน',
        bg='#3498DB',
        fg='white'
    ).pack(pady=15)
    
    form_frame = Frame(forgetpasswordwindow, bg='#F0F3F4')
    form_frame.grid(row=1, column=0, columnspan=2, padx=30, pady=10)
    
    fields = [
        ('📧 อีเมล:', 'mailforgetet'),
        ('👤 ชื่อ:', 'nameforgetet'),
        ('📱 เบอร์โทร:', 'telforgetet'),
        ('🔒 รหัสผ่านใหม่:', 'password1forgetet'),
        ('🔒 ยืนยันรหัสผ่าน:', 'password2forgetet')
    ]
    
    entries = {}
    for i, (label_text, var_name) in enumerate(fields):
        Label(
            form_frame,
            font=('Sarabun', 13),
            text=label_text,
            bg='#F0F3F4',
            anchor='w'
        ).grid(row=i, column=0, sticky='w', pady=8, padx=(0, 10))
        
        entry = ttk.Entry(form_frame, font=('Sarabun', 12), width=35)
        
        if 'password' in var_name:
            entry.config(show='●')
        
        entry.grid(row=i, column=1, pady=8, sticky='ew')
        entries[var_name] = entry
    
    mailforgetet = entries['mailforgetet']
    nameforgetet = entries['nameforgetet']
    telforgetet = entries['telforgetet']
    password1forgetet = entries['password1forgetet']
    password2forgetet = entries['password2forgetet']
    
    confirm_btn = Button(
        forgetpasswordwindow,
        font=('Sarabun', 14, 'bold'),
        text='✓ ยืนยันการเปลี่ยนรหัสผ่าน',
        command=check_forgetpassword,
        bg='#2ECC71',
        fg='white',
        activebackground='#27AE60',
        activeforeground='white',
        cursor='hand2',
        relief='flat',
        padx=20,
        pady=10
    )
    confirm_btn.grid(row=6, column=0, columnspan=2, pady=20)
    
    cancel_btn = Button(
        forgetpasswordwindow,
        font=('Sarabun', 12),
        text='✗ ยกเลิก',
        command=forgetpasswordwindow.destroy,
        bg='#95A5A6',
        fg='white',
        activebackground='#7F8C8D',
        activeforeground='white',
        cursor='hand2',
        relief='flat',
        padx=15,
        pady=5
    )
    cancel_btn.grid(row=8, column=0, columnspan=2, pady=(0, 10))
#-----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------
COLORS = {
    'primary': '#4A90E2',
    'primary_dark': '#357ABD',
    'secondary': '#50C878',
    'accent': '#F39C12',
    'background': '#F5F7FA',
    'card_bg': '#FFFFFF',
    'text_dark': '#2C3E50',
    'text_light': '#7F8C8D',
    'success': '#27AE60',
    'danger': '#E74C3C',
    'warning': '#F39C12',
    'border': '#E0E0E0'
}


def toggle_password():
    if entry_password.cget('show') == "*": 
        entry_password.config(show="")
        togglepassword_button.config(text="🙈")
    else:
        entry_password.config(show="*")
        togglepassword_button.config(text="👁️")



loginframe = Frame(root,bg=COLORS['background'],padx=100,pady=140)
loginframe.place(relx=0.5,rely=0.5,anchor='center')
loginframe.propagate(False)

mail=StringVar()
password=StringVar()
Label(loginframe,font=('sarabun',50,'bold'),text='🌿ลงชื่อเข้าใช้เกษตรคลัง', bg=COLORS['background'],fg=COLORS['secondary']).grid(row=0,column=0,pady=(0,80))
Label(loginframe,font=('sarabun',12),text='เมลล์', bg=COLORS['background']).grid(row=1,column=0,padx=100,sticky='w')
entry_username = ttk.Entry(loginframe, width=35, font=('Arial', 20), textvariable=mail)
entry_username.grid(row=2,column=0,pady=(0,30))
entry_username.focus_set()
Label(loginframe,font=('sarabun',12),text='รหัสผ่าน', bg=COLORS['background']).grid(row=3,column=0,padx=100,sticky='w')
entry_password = ttk.Entry(loginframe, width=35, show="*", font=('Arial', 20), textvariable=password)
entry_password.grid(row=4,column=0,)
Button(loginframe,font=('sarabun',25),text='ลงชื่อเข้าใช้', command=lambda:main_window(mail,password), bg=COLORS['primary'],fg='white',relief='groove',bd=4,highlightbackground=COLORS['primary_dark']).grid(row=5,column=0,pady=(80,30))
Button(loginframe,font=('sarabun',22,'underline'),text='สมัครสมาชิก',command=menu_signin, bd=0,fg=COLORS['accent'],bg=COLORS['background'],activebackground=COLORS['background']).grid(row=6,column=0)

togglepassword_button = Button(loginframe,font=('Arial',16),text='👁️',command=toggle_password, bg=COLORS['background'],bd=0,width=4)
togglepassword_button.grid(row=4,column=0,sticky='e')

Button(loginframe,font=('Arial',16),text='admin',command=admin_windowcheck, bg=COLORS['background'],fg="#AAFFC2",bd=0).grid(row=7,column=0,pady=90,columnspan=2,sticky='e')
Button(loginframe,font=('sarabun',16,'underline'),text='📞เกี่ยวกับเรา', command=aboutususer_window, bd=0,fg=COLORS['text_light'],bg=COLORS['background'],activebackground=COLORS['background']).grid(row=7,column=0,pady=90,sticky='w')
Button(loginframe,font=('sarabun',16,'underline'),text='? ลืมรหัสผ่าน', command=forget_password_window, bd=0,fg=COLORS['text_dark'],bg=COLORS['background'],activebackground=COLORS['background']).grid(row=7,column=0,pady=90)





mainloop()
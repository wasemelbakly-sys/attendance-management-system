import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import json
import os
import sys
from datetime import datetime, timedelta, date, time

# --- دالة تحديد المسار الحقيقي ---
def get_base_path():
    if getattr(sys, 'frozen', False):
        application_path = os.path.dirname(sys.executable)
    else:
        application_path = os.path.dirname(os.path.abspath(__file__))
    return application_path

BASE_DIR = get_base_path()

# --- ثوابت التصميم ---
CLR_HEADER    = "#2C3E50"
CLR_SIDEBAR   = "#ECF0F1"
CLR_ACTIVE    = "#2980B9"
CLR_TEXT      = "#2C3E50"
CLR_WHITE     = "#FFFFFF"
CLR_SUCCESS   = "#27AE60"
CLR_INACTIVE  = "#95A5A6"
CLR_WARNING   = "#E67E22"
CLR_DANGER    = "#C0392B"
CLR_BG        = "#F0F2F5"

FONT_H1 = ("Segoe UI", 18, "bold")
FONT_H2 = ("Segoe UI", 12, "bold")
FONT_BODY = ("Segoe UI", 11)
FONT_BOLD = ("Segoe UI", 11, "bold")
FONT_LIST = ("Segoe UI", 12, "bold")

# --- ملفات البيانات ---
EMP_DB = os.path.join(BASE_DIR, 'employees_db.json')       
SHIFTS_DB = os.path.join(BASE_DIR, 'shifts_db.json') 
ACTIONS_DB = os.path.join(BASE_DIR, 'actions_db_v1.json')
MANUAL_EDITS_DB = os.path.join(BASE_DIR, 'manual_edits.json')

LIST_DEPTS = [
    "الموارد البشرية", "الحسابات", "المدراء", "الوكالات", "المبيعات",
    "المشتريات", "خدمة العملاء", "المستودع", "إشراقية" 
]

EXEMPT_TYPES = ["لا يوجد", "كلي", "حضور فقط", "انصراف فقط"]

ARABIC_MONTHS = {
    1: "يناير", 2: "فبراير", 3: "مارس", 4: "أبريل", 5: "مايو", 6: "يونيو",
    7: "يوليو", 8: "أغسطس", 9: "سبتمبر", 10: "أكتوبر", 11: "نوفمبر", 12: "ديسمبر"
}

class AttendanceSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXTUS HR - نظام إدارة الحضور")
        
        try:
            self.root.state('zoomed') 
        except:
            self.root.geometry("1400x950")
            
        self.root.configure(bg=CLR_BG)
        
        # تحميل البيانات
        self.shifts = self.load_json_file(SHIFTS_DB)
        self.employees = self.load_json_file(EMP_DB) 
        self.actions = self.load_json_file(ACTIONS_DB)
        self.manual_edits = self.load_json_file(MANUAL_EDITS_DB)
        
        if not self.shifts: self.create_default_shift()

        self.editing_action_ref = None 
        self.all_emp_options = [] 
        self.file_path = ""
        self.raw_df = pd.DataFrame() 
        self.final_report_df = pd.DataFrame() 

        self.setup_styles()
        self.build_ui()

    def load_json_file(self, filename):
        if not os.path.exists(filename):
            return [] if 'actions' in filename else {}
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return [] if 'actions' in filename else {}
        except Exception as e:
            messagebox.showerror("خطأ", str(e))
            return [] if 'actions' in filename else {}

    def save_json_file(self, f, d): 
        try:
            with open(f, 'w', encoding='utf-8') as file:
                json.dump(d, file, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("خطأ حفظ", str(e))

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background=CLR_BG)
        style.configure("Card.TFrame", background=CLR_WHITE, relief="flat")
        style.configure("TLabel", background=CLR_BG, foreground=CLR_TEXT, font=FONT_BODY)
        style.configure("CardLabel.TLabel", background=CLR_WHITE, foreground=CLR_TEXT, font=FONT_BODY)
        style.configure("BoldLabel.TLabel", background=CLR_WHITE, foreground=CLR_TEXT, font=FONT_BOLD)
        style.configure("Title.TLabel", background=CLR_WHITE, foreground=CLR_ACTIVE, font=("Segoe UI", 24, "bold"))
        style.configure("Stat.TLabel", background=CLR_WHITE, foreground=CLR_TEXT, font=("Segoe UI", 30, "bold"))
        style.configure("NoteLabel.TLabel", background=CLR_WHITE, foreground="#E74C3C", font=("Segoe UI", 9, "bold"))
        
        style.configure("TNotebook", background=CLR_BG, borderwidth=0, tabposition='ne')
        style.configure("TNotebook.Tab", font=FONT_BOLD, padding=[20, 10], background="#BDC3C7")
        style.map("TNotebook.Tab", background=[("selected", CLR_HEADER)], foreground=[("selected", CLR_WHITE)])
        
        style.configure("Primary.TButton", background=CLR_ACTIVE, foreground=CLR_WHITE, font=FONT_BOLD)
        style.map("Primary.TButton", background=[('active', '#1F618D')])
        style.configure("Success.TButton", background=CLR_SUCCESS, foreground=CLR_WHITE, font=FONT_BOLD)
        style.map("Success.TButton", background=[('active', '#1E8449')])
        style.configure("Danger.TButton", background=CLR_DANGER, foreground=CLR_WHITE, font=FONT_BOLD)
        
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=30, background=CLR_WHITE, foreground="black")
        style.configure("Treeview.Heading", font=FONT_BOLD, background=CLR_HEADER, foreground=CLR_WHITE)
        
        style.configure("Switch.TCheckbutton", font=("Segoe UI", 11, "bold"), background=CLR_WHITE, foreground=CLR_TEXT)

    def build_ui(self):
        header = tk.Frame(self.root, bg=CLR_HEADER, height=70)
        header.pack(fill="x")
        tk.Label(header, text="HR Attendance System", font=FONT_H1, bg=CLR_HEADER, fg=CLR_WHITE).pack(pady=15)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=10)

        self.tab_home = ttk.Frame(self.notebook)
        self.tab_process = ttk.Frame(self.notebook)
        self.tab_reports = ttk.Frame(self.notebook)
        self.tab_actions = ttk.Frame(self.notebook) 
        self.tab_employees = ttk.Frame(self.notebook)
        self.tab_shifts = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_shifts, text=' إدارة الدوامات📅')
        self.notebook.add(self.tab_employees, text=' الموظفين👥')
        self.notebook.add(self.tab_actions, text=' الإجراءات ⚠️') 
        self.notebook.add(self.tab_reports, text=' التقارير📊')
        self.notebook.add(self.tab_process, text=' المعالجة⚙️')
        self.notebook.add(self.tab_home, text=' الرئيسية 🏠')

        self.notebook.select(self.tab_home)

        self.init_home_tab()
        self.init_process_tab()
        self.init_reports_tab()
        self.init_actions_tab() 
        self.init_employees_tab()
        self.init_shifts_tab()

    def format_time_ampm(self, t_obj):
        if pd.isna(t_obj) or t_obj == "-" or str(t_obj).strip() == "": return "-"
        try:
            if isinstance(t_obj, str):
                try: t_obj = self.parse_time_flexible(t_obj)
                except: return t_obj
            
            if isinstance(t_obj, (datetime, pd.Timestamp)): t_obj = t_obj.time()
            t_str = t_obj.strftime("%I:%M %p")
            return t_str.replace("AM", "صباحاً").replace("PM", "مساءً")
        except: return str(t_obj)

    def parse_time_flexible(self, t_str):
        if not t_str or t_str == "-": return None
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                return datetime.strptime(t_str, fmt).time()
            except ValueError:
                continue
        return None

    # --- 0. الصفحة الرئيسية ---
    def init_home_tab(self):
        container = ttk.Frame(self.tab_home)
        container.pack(fill="both", expand=True, padx=40, pady=40)
        welcome_frame = ttk.Frame(container, style="Card.TFrame", padding=30)
        welcome_frame.pack(fill="x", pady=(0, 30))
        ttk.Label(welcome_frame, text="مرحباً بك في نظام NEXTUS HR", style="Title.TLabel").pack(anchor="center", pady=(0, 10))
        
        stats_frame = ttk.Frame(container); stats_frame.pack(fill="x")
        
        def create_stat_card(parent, title, value, icon, color):
            card = ttk.Frame(parent, style="Card.TFrame", padding=20)
            ttk.Label(card, text=icon, font=("Segoe UI", 30), background=CLR_WHITE, foreground=color).pack(side="right", padx=10)
            ttk.Label(card, text=value, style="Stat.TLabel", foreground=color).pack(anchor="w")
            ttk.Label(card, text=title, style="CardLabel.TLabel", font=("Segoe UI", 12, "bold")).pack(anchor="w")
            return card
            
        emp_count = len(self.employees)
        shift_count = len(self.shifts)
        dept_count = len(set([d.get('dept', '') for d in self.employees.values() if d.get('dept')]))
        
        stats_frame.columnconfigure(0, weight=1); stats_frame.columnconfigure(1, weight=1); stats_frame.columnconfigure(2, weight=1)
        create_stat_card(stats_frame, "عدد الموظفين", str(emp_count), "👥", CLR_ACTIVE).grid(row=0, column=2, sticky="ew", padx=10)
        create_stat_card(stats_frame, "الأقسام النشطة", str(dept_count), "🏢", CLR_WARNING).grid(row=0, column=1, sticky="ew", padx=10)
        create_stat_card(stats_frame, "انظمة الدوام", str(shift_count), "📅", CLR_SUCCESS).grid(row=0, column=0, sticky="ew", padx=10)
        
        ttk.Label(container, text="NEXTUS HR System V2.12 © 2025", font=("Segoe UI", 10), foreground="#BDC3C7").pack(side="bottom", pady=20)

    # --- 1. المعالجة ---
    def init_process_tab(self):
        container = ttk.Frame(self.tab_process)
        container.pack(fill="both", expand=True, padx=50, pady=40)
        file_frame = ttk.Frame(container, style="Card.TFrame", padding=30); file_frame.pack(fill="x", pady=20)
        ttk.Button(file_frame, text=" استعراض ملف البصمة📂", command=self.browse_file).pack(side="right", padx=5)
        self.btn_clear_file = ttk.Button(file_frame, text="✖", width=3, style="Danger.TButton", command=self.clear_selected_file)
        self.lbl_file = ttk.Label(file_frame, text="...", style="CardLabel.TLabel", foreground="gray")
        self.lbl_file.pack(side="right", padx=10)
        ttk.Button(container, text="تحليل البيانات", style="Success.TButton", command=self.process_data).pack(fill="x", pady=30, ipady=10)

    def browse_file(self): 
        f = filedialog.askopenfilename()
        if f:
            self.file_path = f; self.lbl_file.config(text=os.path.basename(f), foreground="black"); self.btn_clear_file.pack(side="right", padx=2)

    def clear_selected_file(self):
        self.file_path = ""; self.lbl_file.config(text="...", foreground="gray"); self.btn_clear_file.pack_forget()

    def process_data(self):
        if not self.file_path and self.raw_df.empty: return messagebox.showerror("خطأ", "فضلاً قم باختيار ملف البصمة أولاً")
        
        try:
            if self.file_path:
                if self.file_path.endswith('.csv'): df = pd.read_csv(self.file_path, engine='python')
                elif self.file_path.endswith(('.xls', '.xlsx')): df = pd.read_excel(self.file_path)
                else: return messagebox.showerror("خطأ في الصيغة", "صيغة الملف غير مدعومة.")
                
                if len(df.columns) < 2: raise ValueError("الملف يحتوي على أقل من عمودين.")
                
                df.iloc[:,0] = df.iloc[:,0].astype(str)
                df.columns = ["Emp_ID", "Timestamp"] + list(df.columns[2:])
                df['DT'] = pd.to_datetime(df['Timestamp'], dayfirst=False, errors='coerce')
                df.dropna(subset=['DT'], inplace=True)
                df['Date'] = df['DT'].dt.date
                df['Time'] = df['DT'].dt.time
                self.raw_df = df.copy()
            else:
                df = self.raw_df

            rows = []
            ar_days = {"Saturday": "السبت", "Sunday": "الأحد", "Monday": "الاثنين", "Tuesday": "الثلاثاء", "Wednesday": "الأربعاء", "Thursday": "الخميس", "Friday": "الجمعة"}
            
            def calc_minutes_diff(t1, t2):
                dummy_date = date.today()
                if isinstance(t1, str): t1 = self.parse_time_flexible(t1)
                if isinstance(t2, str): t2 = self.parse_time_flexible(t2)
                
                if not t1 or not t2: return 0

                dt1 = datetime.combine(dummy_date, t1)
                dt2 = datetime.combine(dummy_date, t2)
                return (dt1 - dt2).total_seconds() / 60
            
            def get_leave_status(e_id, check_date):
                c_dt = check_date
                for act in self.actions:
                    if str(act['id']) == str(e_id):
                        try:
                            s = datetime.strptime(act['start'], "%Y-%m-%d").date()
                            e = datetime.strptime(act['end'], "%Y-%m-%d").date()
                            if s <= c_dt <= e: return act['type']
                        except: continue
                return None
            
            if df.empty: return

            min_d = df['Date'].min()
            max_d = df['Date'].max()
            date_range = pd.date_range(start=min_d, end=max_d)

            for eid, edata in self.employees.items():
                ename = edata['name']; edept = edata.get('dept', 'الموارد البشرية')
                exempt_type = edata.get('exempt_type', "لا يوجد")
                if isinstance(edata.get('exempt'), bool) and edata.get('exempt') is True and exempt_type == "لا يوجد":
                      exempt_type = "كلي"

                shift = self.shifts.get(edata.get('shift', ''), list(self.shifts.values())[0])
                g_in = int(shift.get('grace_in', 0))
                g_out = int(shift.get('grace_out', 0))
                shift_days = shift.get('days', shift)

                for s_date in date_range:
                    c_date = s_date.date()
                    d_eng = s_date.strftime("%A")
                    d_rules = shift_days.get(d_eng, {"active": False})
                    
                    row_data = {
                        "Date": c_date, "Day": ar_days.get(d_eng, d_eng), 
                        "Name": ename, "ID": eid, "Dept": edept, 
                        "Time_In": "-", "Time_Out": "-", "Status": "-", 
                        "Note": "", "Delay_Mins": 0, "Extra_Mins": 0
                    }
                    
                    manual_key = f"{eid}_{c_date}"
                    is_manual = False
                    manual_in = None
                    manual_out = None
                    
                    if manual_key in self.manual_edits:
                        is_manual = True
                        m_data = self.manual_edits[manual_key]
                        if m_data.get('in') and m_data['in'] != "-":
                            manual_in = self.parse_time_flexible(m_data['in'])
                        if m_data.get('out') and m_data['out'] != "-":
                            manual_out = self.parse_time_flexible(m_data['out'])

                    if exempt_type == "كلي":
                        row_data["Status"] = "معفي"; row_data["Note"] = "إعفاء كلي"; rows.append(row_data); continue
                    
                    leave = get_leave_status(eid, c_date)
                    if leave:
                        row_data["Status"] = leave; row_data["Note"] = f"{leave} (مسجلة)"; rows.append(row_data); continue

                    actual_in = None
                    actual_out = None
                    
                    if is_manual:
                        actual_in = manual_in
                        actual_out = manual_out
                        row_data["Note"] = "تعديل يدوي "
                    else:
                        punches = df[(df['Emp_ID'] == eid) & (df['Date'] == c_date)]
                        if not punches.empty:
                            mid_day = time(12, 0)
                            all_times = sorted(punches['Time'].tolist())
                            if all_times[0] < mid_day: actual_in = all_times[0]
                            if all_times[-1] > mid_day: actual_out = all_times[-1]

                    if actual_in or actual_out:
                        row_data["Time_In"] = actual_in if actual_in else "-"
                        row_data["Time_Out"] = actual_out if actual_out else "-"
                        
                        notes_parts = []
                        if is_manual: notes_parts.append("(معدل)")
                        
                        main_status = "حضور"
                        delay_calc = 0
                        extra_calc = 0

                        if d_rules['active']:
                            s_t = datetime.strptime(d_rules['start'], "%H:%M").time()
                            e_t = datetime.strptime(d_rules['end'], "%H:%M").time()
                            limit_in = (datetime.combine(date.today(), s_t) + timedelta(minutes=g_in)).time()
                            limit_out = (datetime.combine(date.today(), e_t) - timedelta(minutes=g_out)).time()
                            
                            if actual_in:
                                if actual_in > limit_in:
                                    if exempt_type != "حضور فقط":
                                        notes_parts.append("تأخير")
                                        delay_calc += calc_minutes_diff(actual_in, s_t)
                                elif actual_in < s_t:
                                    notes_parts.append("مبكر")
                                    if edept != "إشراقية":
                                        extra_calc += calc_minutes_diff(s_t, actual_in)
                            else:
                                if exempt_type != "حضور فقط":
                                    notes_parts.append("فقدان دخول")

                            if actual_out:
                                if actual_out < limit_out:
                                    if exempt_type != "انصراف فقط":
                                        notes_parts.append("خروج مبكر")
                                        delay_calc += calc_minutes_diff(e_t, actual_out)
                                elif actual_out > e_t:
                                    notes_parts.append("إضافي")
                                    extra_calc += calc_minutes_diff(actual_out, e_t)
                            else:
                                if exempt_type != "انصراف فقط":
                                    notes_parts.append("فقدان انصراف")
                        else:
                            notes_parts.append("دوام في عطلة")
                            if actual_in and actual_out:
                                extra_calc += calc_minutes_diff(actual_out, actual_in)

                        row_data["Status"] = main_status
                        current_note = row_data["Note"].replace("تعديل يدوي ", "")
                        row_data["Note"] = (current_note + " + " if current_note else "") + " + ".join(notes_parts) if notes_parts else "طبيعي"
                        row_data["Delay_Mins"] = int(delay_calc)
                        row_data["Extra_Mins"] = int(extra_calc)
                        
                        rows.append(row_data)
                    else:
                        if d_rules['active']:
                            row_data["Status"] = "غياب"
                            row_data["Note"] = "غياب"
                            rows.append(row_data)

            self.final_report_df = pd.DataFrame(rows)
            self.apply_report_filter()
            
            if self.file_path:
                messagebox.showinfo("تم", "تمت المعالجة بنجاح")
            
            self.notebook.select(3) 
        except Exception as e: messagebox.showerror("خطأ", f"حدث خطأ:\n{str(e)}")

    # --- 2. التقارير ---
    def init_reports_tab(self):
        paned = ttk.PanedWindow(self.tab_reports, orient="horizontal"); paned.pack(fill="both", expand=True, padx=20, pady=20)
        sidebar = ttk.Frame(paned, style="Card.TFrame", padding=20)
        main_area = ttk.Frame(paned, padding=10)
        paned.add(main_area, weight=4); paned.add(sidebar, weight=1)
        
        ttk.Label(sidebar, text="خيارات العرض 🔍", style="BoldLabel.TLabel", font=FONT_H2).pack(pady=(0, 15), anchor="center")
        
        ttk.Label(sidebar, text="بحث (اسم/رقم): ", style="CardLabel.TLabel").pack(anchor="e", pady=2)
        self.ent_search_emp = ttk.Entry(sidebar, font=FONT_BODY, justify="right")
        self.ent_search_emp.pack(fill="x", pady=(0, 5))
        
        ttk.Label(sidebar, text="نوع الحالة:", style="CardLabel.TLabel").pack(anchor="e", pady=2)
        self.cmb_filter_type = ttk.Combobox(sidebar, state="readonly", font=FONT_BODY, justify="right", values=("الكل", "غياب", "تأخير", "خروج مبكر", "إضافي", "حضور مبكر"))
        self.cmb_filter_type.current(0); self.cmb_filter_type.pack(fill="x", pady=(0, 5))
        
        ttk.Button(sidebar, text="تطبيق الفلتر✔️", style="Primary.TButton", command=self.apply_report_filter).pack(fill="x", pady=5)
        ttk.Button(sidebar, text="إلغاء الفلتر❌", command=self.reset_report_filter).pack(fill="x", pady=5)
        
        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=15)
        
        ttk.Label(sidebar, text="تقرير الموظف :", style="BoldLabel.TLabel").pack(anchor="e", pady=(5, 5))
        self.cmb_report_emp_export = ttk.Combobox(sidebar, state="normal", font=FONT_BODY, justify="right")
        self.cmb_report_emp_export.pack(fill="x", pady=(0, 10))
        self.update_report_emp_list() 
        self.cmb_report_emp_export.bind('<KeyRelease>', self.on_report_emp_search)

        ttk.Button(sidebar, text="تقرير الموظف (Excel) 📄", style="Success.TButton", command=self.export_employee_detailed_report).pack(fill="x", pady=(0, 5))

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=15)
        ttk.Label(sidebar, text="تقارير الأقسام:", style="BoldLabel.TLabel").pack(anchor="e", pady=(5, 2))
        self.stats_dept_var = tk.StringVar(value="الكل")
        self.cmb_stats_dept = ttk.Combobox(sidebar, textvariable=self.stats_dept_var, state="readonly", font=FONT_BODY, justify="right")
        self.cmb_stats_dept['values'] = ["الكل"] + LIST_DEPTS
        self.cmb_stats_dept.pack(fill="x", pady=(0, 5))
        ttk.Button(sidebar, text="تقرير إحصائي (Pivot)📑", style="Primary.TButton", command=self.export_summary_report).pack(fill="x", pady=5)

        cols = ("extra", "delay", "note", "out_time", "in_time", "day", "date", "name", "id")
        self.tree_report = ttk.Treeview(main_area, columns=cols, show="headings")
        headers = [
            ("id", "الرقم"), ("name", "الاسم"), ("date", "التاريخ"), ("day", "اليوم"), 
            ("in_time", "دخول"), ("out_time", "خروج"), 
            ("note", "الملاحظات"), ("delay", "تأخير (د)"), ("extra", "إضافي (د)")
        ]
        for col, txt in headers: self.tree_report.heading(col, text=txt)
        
        self.tree_report.column("id", width=50, anchor="center")
        self.tree_report.column("name", width=150, anchor="center")
        self.tree_report.column("date", width=80, anchor="center")
        self.tree_report.column("day", width=70, anchor="center")
        self.tree_report.column("in_time", width=80, anchor="center")
        self.tree_report.column("out_time", width=80, anchor="center")
        self.tree_report.column("note", width=200, anchor="center")
        self.tree_report.column("delay", width=60, anchor="center")
        self.tree_report.column("extra", width=60, anchor="center")
        
        self.tree_report.tag_configure('late', background='#FCF3CF')
        self.tree_report.tag_configure('early', background='#FAE5D3')
        self.tree_report.tag_configure('absent', background='#F1948A')
        self.tree_report.tag_configure('overtime', background='#D5F5E3')
        self.tree_report.tag_configure('exempt', background='#AED6F1')
        self.tree_report.tag_configure('leave', background='#D1F2EB') 
        
        sb = ttk.Scrollbar(main_area, orient="vertical", command=self.tree_report.yview)
        self.tree_report.configure(yscroll=sb.set); sb.pack(side="left", fill="y"); self.tree_report.pack(side="right", fill="both", expand=True)
        
        self.tree_report.bind("<Double-1>", self.open_punch_manager)

    # --- نافذة إدارة البصمات (المحدثة والمنظمة بشكل أفقي) ---
    def open_punch_manager(self, event):
        item_id = self.tree_report.selection()
        if not item_id: return
        item = self.tree_report.item(item_id[0])
        vals = item['values']
        
        emp_id = str(vals[8])
        emp_name = vals[7]
        target_date_str = vals[6]
        
        win = tk.Toplevel(self.root)
        win.title(f"تعديل بصمات: {emp_name}")
        win.geometry("900x550") # توسيع العرض لاستيعاب العناصر في سطر واحد
        win.configure(bg=CLR_BG)
        
        # 1. إطار القائمة (في الأعلى)
        top_frame = ttk.Frame(win, padding=10)
        top_frame.pack(side="top", fill="both", expand=True)
        
        ttk.Label(top_frame, text=f"{emp_name} | {target_date_str}", font=("Segoe UI", 12, "bold"), foreground=CLR_ACTIVE).pack(pady=(0, 5))
        ttk.Label(top_frame, text="قائمة البصمات المسجلة:", font=FONT_BODY).pack(anchor='e')
        
        columns = ("time",)
        tree_raw = ttk.Treeview(top_frame, columns=columns, show="headings")
        tree_raw.heading("time", text="التوقيت")
        tree_raw.column("time", anchor="center")
        tree_raw.pack(side="left", fill="both", expand=True)
        
        sb = ttk.Scrollbar(top_frame, orient="vertical", command=tree_raw.yview)
        sb.pack(side='right', fill='y')
        tree_raw.configure(yscrollcommand=sb.set)
        
        target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date()
        if not self.raw_df.empty:
            raw_punches = self.raw_df[
                (self.raw_df['Emp_ID'] == emp_id) & 
                (self.raw_df['Date'] == target_date)
            ]['Time'].tolist()
            raw_punches.sort()
            for p in raw_punches: tree_raw.insert("", "end", values=(p,))

        # 2. إطار التحكم (في الأسفل - ثابت)
        bottom_frame = ttk.Frame(win, style="Card.TFrame", padding=15)
        bottom_frame.pack(side="bottom", fill="x")

        # --- التصميم الأفقي الموحد ---
        # زر الحفظ (يسار) | خروج (وسط) | دخول (يمين)
        
        # حاوية رئيسية أفقية داخل bottom_frame
        ctrl_container = ttk.Frame(bottom_frame)
        ctrl_container.pack(fill='x', expand=True)

        # -- منطقة الحقول (يمين) --
        fields_area = ttk.Frame(ctrl_container)
        fields_area.pack(side='right')

        # مجموعة الدخول
        in_group = ttk.LabelFrame(fields_area, text="تسجيل الدخول", padding=5)
        in_group.pack(side='right', padx=10)
        
        ent_in = ttk.Entry(in_group, width=12, justify='center', font=FONT_BODY)
        ent_in.pack(side='right', padx=5)
        def set_in():
            sel = tree_raw.selection()
            if sel: ent_in.delete(0, tk.END); ent_in.insert(0, tree_raw.item(sel[0])['values'][0])
        ttk.Button(in_group, text="استخدم المحدد", command=set_in).pack(side='right', padx=5)

        # مجموعة الخروج
        out_group = ttk.LabelFrame(fields_area, text="تسجيل الخروج", padding=5)
        out_group.pack(side='right', padx=10)
        
        ent_out = ttk.Entry(out_group, width=12, justify='center', font=FONT_BODY)
        ent_out.pack(side='right', padx=5)
        def set_out():
            sel = tree_raw.selection()
            if sel: ent_out.delete(0, tk.END); ent_out.insert(0, tree_raw.item(sel[0])['values'][0])
        ttk.Button(out_group, text="استخدم المحدد", command=set_out).pack(side='right', padx=5)

        # -- منطقة الزر (يسار) --
        # تعبئة القيم
        key = f"{emp_id}_{target_date}"
        if key in self.manual_edits:
            ent_in.insert(0, self.manual_edits[key].get('in', ''))
            ent_out.insert(0, self.manual_edits[key].get('out', ''))
        else:
            if vals[4] != "-": ent_in.insert(0, str(datetime.strptime(vals[4], "%I:%M %p".replace("صباحاً","AM").replace("مساءً","PM")).strftime("%H:%M:%S")))
            if vals[3] != "-": ent_out.insert(0, str(datetime.strptime(vals[3], "%I:%M %p".replace("صباحاً","AM").replace("مساءً","PM")).strftime("%H:%M:%S")))

        def save_action(event=None):
            t_in = ent_in.get().strip()
            t_out = ent_out.get().strip()
            valid = True
            if t_in and t_in != "-" and not self.parse_time_flexible(t_in): valid = False
            if t_out and t_out != "-" and not self.parse_time_flexible(t_out): valid = False
            if not valid: return messagebox.showerror("خطأ", "صيغة الوقت غير صحيحة")

            fin = t_in
            fout = t_out
            if t_in and t_in != "-": fin = self.parse_time_flexible(t_in).strftime("%H:%M:%S")
            if t_out and t_out != "-": fout = self.parse_time_flexible(t_out).strftime("%H:%M:%S")

            self.manual_edits[key] = {"in": fin if fin else "-", "out": fout if fout else "-"}
            self.save_json_file(MANUAL_EDITS_DB, self.manual_edits)
            self.file_path = "" 
            self.process_data()
            win.destroy()
            messagebox.showinfo("تم", "تم التحديث")

        # زر الحفظ الكبير في اليسار
        btn_save = ttk.Button(ctrl_container, text="حفظ التغييرات (Enter) ✅", style="Success.TButton", command=save_action)
        btn_save.pack(side='left', fill='y', padx=10, ipadx=20)

        # تفعيل Enter
        win.bind('<Return>', save_action)
        ent_in.focus()

    def apply_report_filter(self):
        if self.final_report_df.empty: return
        for r in self.tree_report.get_children(): self.tree_report.delete(r)
        
        ft = self.cmb_filter_type.get()
        st = self.ent_search_emp.get().strip().lower()
        
        for _, r in self.final_report_df.iterrows():
            if ft != "الكل":
                note_str = str(r['Note']); status_str = str(r['Status'])
                if ft == "حضور مبكر":
                    if "مبكر" not in note_str or "خروج" in note_str: continue 
                elif (ft not in note_str and ft not in status_str): continue
            
            if st and not ((str(r['ID']).lower() == st) or (st in str(r['Name']).lower())): continue
            
            delay_v = r['Delay_Mins']
            extra_v = r['Extra_Mins']
            delay_disp = delay_v if delay_v > 0 else "-"
            extra_disp = extra_v if extra_v > 0 else "-"
            
            t_in = self.format_time_ampm(r['Time_In'])
            t_out = self.format_time_ampm(r['Time_Out'])
            
            row_tag = ''
            note_txt = str(r['Note']); status_txt = str(r['Status'])
            if 'معفي' in status_txt: row_tag = 'exempt'
            elif 'إجازة' in status_txt: row_tag = 'leave'
            elif 'تأخير' in note_txt: row_tag = 'late'
            elif 'خروج مبكر' in note_txt: row_tag = 'early'
            elif 'غياب' in status_txt or 'فقدان' in note_txt: row_tag = 'absent'
            elif 'إضافي' in note_txt: row_tag = 'overtime'
            
            self.tree_report.insert("", tk.END, values=(extra_disp, delay_disp, r['Note'], t_out, t_in, r['Day'], r['Date'], r['Name'], r['ID']), tags=(row_tag,))

    def update_report_emp_list(self):
        self.all_emp_options = [f"{data['name']} ({eid})" for eid, data in self.employees.items()]
        self.all_emp_options.sort()
        self.cmb_report_emp_export['values'] = self.all_emp_options

    def on_report_emp_search(self, event):
        typed_text = self.cmb_report_emp_export.get()
        if typed_text == '': self.cmb_report_emp_export['values'] = self.all_emp_options
        else:
            filtered_data = [item for item in self.all_emp_options if typed_text.lower() in item.lower()]
            self.cmb_report_emp_export['values'] = filtered_data

    # --- تصدير تقرير الموظف ---
    def export_employee_detailed_report(self):
        if self.final_report_df.empty: return messagebox.showwarning("تنبيه", "لا توجد بيانات للمعالجة")
        selection = self.cmb_report_emp_export.get().strip()
        if not selection: return messagebox.showerror("خطأ", "فضلاً اختر الموظف")

        try:
            if '(' in selection: search_id = selection.split('(')[-1].replace(')', '')
            else: search_id = selection
        except: search_id = selection

        df_emp = self.final_report_df[self.final_report_df['ID'].astype(str) == str(search_id)]
        if df_emp.empty: return messagebox.showwarning("تنبيه", "لا سجلات")
        
        emp_id = df_emp.iloc[0]['ID']
        emp_name = df_emp.iloc[0]['Name']
        raw_emp_data = self.employees.get(str(emp_id), {})
        exempt_text = raw_emp_data.get('exempt_type', 'لا يوجد')
        
        min_date = df_emp['Date'].min()
        max_date = df_emp['Date'].max()
        month_name = ARABIC_MONTHS.get(max_date.month, str(max_date.month))
        
        file_name = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile=f"تقرير {emp_name}")
        if not file_name: return

        try:
            with pd.ExcelWriter(file_name, engine='xlsxwriter') as writer:
                sheet_name = 'Employee Report'
                workbook = writer.book
                worksheet = workbook.add_worksheet(sheet_name)
                worksheet.right_to_left()
                
                std_font = 'Arial'
                fmt_header_right = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 14, 'align': 'right', 'valign': 'vcenter'})
                fmt_header_left = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 14, 'align': 'left', 'valign': 'vcenter'})
                fmt_title = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 16, 'align': 'center', 'bg_color': '#F2F3F4', 'border': 1})
                fmt_sub_header = workbook.add_format({'font_name': std_font, 'font_size': 11, 'align': 'center', 'valign': 'vcenter', 'bottom': 1})
                fmt_info = workbook.add_format({'bold': True, 'font_name': std_font, 'align': 'right'})
                fmt_th = workbook.add_format({'bold': True, 'font_name': std_font, 'bg_color': '#2C3E50', 'font_color': 'white', 'border': 1, 'align': 'center'})
                fmt_cell = workbook.add_format({'border': 1, 'font_name': std_font, 'align': 'center'})
                fmt_red = workbook.add_format({'border': 1, 'font_name': std_font, 'align': 'center', 'font_color': 'red', 'bold': True})
                fmt_green = workbook.add_format({'border': 1, 'font_name': std_font, 'align': 'center', 'font_color': 'green', 'bold': True})
                fmt_footer_auto = workbook.add_format({'font_name': std_font, 'font_size': 9, 'italic': True, 'align': 'center', 'font_color': '#7F8C8D'})

                worksheet.merge_range('A1:C1', 'إدارة الموارد البشرية', fmt_header_right)
                worksheet.merge_range('D1:F1', 'Human Resources Dept', fmt_header_left)
                worksheet.merge_range('A3:G3', 'سجل الحضور والانصراف التفصيلي', fmt_title)
                
                info_text = f"شهر: {month_name} | الفترة من: {min_date} إلى: {max_date}"
                worksheet.merge_range('A4:G4', info_text, fmt_sub_header)
                
                worksheet.merge_range('A5:G5', f'الموظف: {emp_name} | {emp_id} | إعفاء: {exempt_text}', fmt_info)

                headers = ["التاريخ", "اليوم", "دخول", "خروج", "الملاحظات", "تأخير (د)", "إضافي (د)"]
                start_row = 6
                for i, h in enumerate(headers): worksheet.write(start_row, i, h, fmt_th)
                
                worksheet.set_column('A:B', 15); worksheet.set_column('C:D', 15); worksheet.set_column('E:E', 30)
                
                curr = start_row + 1
                for _, row in df_emp.iterrows():
                    worksheet.write(curr, 0, str(row['Date']), fmt_cell)
                    worksheet.write(curr, 1, str(row['Day']), fmt_cell)
                    worksheet.write(curr, 2, self.format_time_ampm(row['Time_In']), fmt_cell)
                    worksheet.write(curr, 3, self.format_time_ampm(row['Time_Out']), fmt_cell)
                    worksheet.write(curr, 4, str(row['Note']), fmt_cell)
                    
                    delay = row['Delay_Mins']
                    extra = row['Extra_Mins']
                    worksheet.write(curr, 5, delay if delay > 0 else "-", fmt_red if delay > 0 else fmt_cell)
                    worksheet.write(curr, 6, extra if extra > 0 else "-", fmt_green if extra > 0 else fmt_cell)
                    curr += 1
                
                worksheet.merge_range(curr + 1, 0, curr + 1, 6, "Generated automatically by NEXTUS HR System 2025", fmt_footer_auto)
                    
            messagebox.showinfo("تم", "تم التصدير بنجاح")
        except Exception as e: messagebox.showerror("خطأ", str(e))

    # --- تصدير تقرير الأقسام (Pivot) ---
    def export_summary_report(self):
        if self.final_report_df.empty: 
            return messagebox.showwarning("تنبيه", "لا توجد بيانات للمعالجة")
            
        try:
            target_dept = self.cmb_stats_dept.get()
            df = self.final_report_df.copy()
            
            if target_dept != "الكل": 
                df = df[df['Dept'] == target_dept]
            
            if df.empty: 
                return messagebox.showwarning("تنبيه", f"لا توجد بيانات للقسم: {target_dept}")

            min_date = df['Date'].min()
            max_date = df['Date'].max()
            month_name = ARABIC_MONTHS.get(max_date.month, str(max_date.month))
            
            aggregated_data = []
            grouped = df.groupby(['ID', 'Name'])
            
            for (emp_id, emp_name), group in grouped:
                emp_details = self.employees.get(str(emp_id), {})
                ex_type = emp_details.get('exempt_type', 'لا يوجد')
                
                status_str = "طبيعي"
                if ex_type == "كلي": status_str = "معفي كلياً"
                
                notes = group['Note'].astype(str)
                statuses = group['Status'].astype(str)
                actual_work_days = group[(group['Time_In'] != '-') | (group['Time_Out'] != '-')].shape[0]
                
                count_incomplete = notes.str.contains("فقدان").sum() + notes.str.contains("سجل غير مكتمل").sum()
                count_absent = statuses.str.contains("غياب").sum()
                count_delay = notes.str.contains("تأخير").sum()
                count_early = notes.str.contains("خروج مبكر").sum()
                count_overtime_incidence = group[(group['Extra_Mins'] > 0) | (notes.str.contains("إضافي"))].shape[0]
                
                total_shortage_mins = group['Delay_Mins'].sum() 
                total_overtime_mins = group['Extra_Mins'].sum()

                row_dict = {
                    "الرقم الوظيفي": emp_id,
                    "اسم الموظف": emp_name,
                    "حالة الموظف": status_str,
                    "أيام الدوام": actual_work_days,
                    "ح سجل غير مكتمل": count_incomplete,
                    "ح الغياب": count_absent,
                    "ح التأخير": count_delay,
                    "ح الإنصراف المبكر": count_early,
                    "ح الإضافي": count_overtime_incidence,
                    "إجمالي التقصير (دقيقة)": total_shortage_mins,
                    "إجمالي الإضافي (دقيقة)": total_overtime_mins,
                    "Manager Action / الإجراء الإداري": "" 
                }
                aggregated_data.append(row_dict)
            
            final_pivot = pd.DataFrame(aggregated_data)
            
            dept_safe_name = target_dept.replace(" ", "_") if target_dept != "الكل" else "جميع_الأقسام"
            initial_name = f"تقرير-{dept_safe_name}"
            
            file_name = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile=initial_name, title="حفظ التقرير الإحصائي")
            if not file_name: return

            with pd.ExcelWriter(file_name, engine='xlsxwriter') as writer:
                workbook = writer.book
                sheet_name = 'Summary Report'
                final_pivot.to_excel(writer, sheet_name=sheet_name, startrow=7, index=False, header=False)
                worksheet = writer.sheets[sheet_name]
                
                worksheet.right_to_left()
                std_font = 'Arial'
                fmt_header_right = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 12, 'align': 'right', 'valign': 'vcenter'})
                fmt_header_left = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 12, 'align': 'left', 'valign': 'vcenter'})
                fmt_main_title = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 16, 'align': 'center', 'valign': 'vcenter'})
                fmt_sub_info = workbook.add_format({'font_name': std_font, 'font_size': 11, 'align': 'center', 'valign': 'vcenter', 'bottom': 1})
                fmt_table_header = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 10, 'bg_color': '#E5E8E8', 'font_color': '#000000', 'border': 1, 'align': 'center', 'valign': 'vcenter', 'text_wrap': True})
                fmt_cell_text = workbook.add_format({'font_name': std_font, 'font_size': 10, 'border': 1, 'align': 'center', 'valign': 'vcenter'})
                fmt_sign_label = workbook.add_format({'bold': True, 'font_name': std_font, 'font_size': 11, 'align': 'center', 'valign': 'vcenter', 'border': 0})
                fmt_sign_box = workbook.add_format({'border': 1, 'align': 'center', 'valign': 'vcenter', 'font_color': '#BDC3C7', 'font_size': 10})
                fmt_footer_note = workbook.add_format({'font_name': std_font, 'font_size': 8, 'italic': True, 'align': 'left', 'font_color': '#7F8C8D'})

                last_col = len(final_pivot.columns) - 1
                worksheet.merge_range(0, 0, 0, 3, "إدارة الموارد البشرية", fmt_header_right)
                worksheet.merge_range(0, last_col-3, 0, last_col, "Human Resources Dept", fmt_header_left)
                worksheet.merge_range(1, 0, 2, last_col, "التقرير الإحصائي الشهري للحضور والانصراف", fmt_main_title)
                
                dept_txt = target_dept if target_dept != "الكل" else "جميع الأقسام"
                info_text = f"القسم : {dept_txt} | شهر: {month_name} | الفترة من: {min_date} إلى: {max_date}"
                worksheet.merge_range(3, 0, 3, last_col, info_text, fmt_sub_info)
                worksheet.merge_range(4, 0, 4, last_col, "( الإختصارات: (ح) = الحالات | (ج) = الإجازات )", workbook.add_format({'align': 'right', 'font_size': 9}))

                worksheet.set_row(6, 40)
                headers = final_pivot.columns.tolist()
                for col_num, value in enumerate(headers): worksheet.write(6, col_num, value, fmt_table_header)
                
                worksheet.set_column(0, 0, 12); worksheet.set_column(1, 1, 35); worksheet.set_column(2, 2, 18)
                worksheet.set_column(3, 3, 12); worksheet.set_column(4, 8, 10); worksheet.set_column(9, 10, 15); worksheet.set_column(11, 11, 25)

                for row_idx, row_data in final_pivot.iterrows():
                    excel_row = 7 + row_idx
                    for col_idx, cell_value in enumerate(row_data):
                        display_val = cell_value
                        if isinstance(cell_value, (int, float)) and cell_value == 0: display_val = ""
                        worksheet.write(excel_row, col_idx, display_val, fmt_cell_text)

                footer_start_row = 7 + len(final_pivot) + 2
                worksheet.merge_range(footer_start_row, 0, footer_start_row, 2, "إدارة الموارد البشرية", fmt_sign_label)
                worksheet.merge_range(footer_start_row + 1, 0, footer_start_row + 3, 2, "التوقيع", fmt_sign_box)
                sign_col_start = last_col - 3
                worksheet.merge_range(footer_start_row, sign_col_start, footer_start_row, last_col, "مدير القسم للاعتماد والإجراء", fmt_sign_label)
                worksheet.merge_range(footer_start_row + 1, sign_col_start, footer_start_row + 3, last_col, "التوقيع", fmt_sign_box)
                worksheet.merge_range(footer_start_row + 5, 0, footer_start_row + 5, 4, "Generated automatically by NEXTUS HR System 2025", fmt_footer_note)

            messagebox.showinfo("تم", "تم تصدير التقرير الإحصائي مطابقاً للتصميم المطلوب.")
        except Exception as e: messagebox.showerror("خطأ", f"حدث خطأ أثناء التصدير:\n{str(e)}")

    def reset_report_filter(self): 
        self.cmb_filter_type.current(0); self.ent_search_emp.delete(0, tk.END); self.apply_report_filter()

    # --- 3. تبويب الإجراءات ---
    def init_actions_tab(self):
        container = ttk.Frame(self.tab_actions); container.pack(fill="both", expand=True, padx=20, pady=20)

        form_frame = ttk.Frame(container, style="Card.TFrame", padding=15); form_frame.pack(fill="x", pady=(0, 15))
        self.lbl_action_form_title = ttk.Label(form_frame, text="تسجيل إجازة / إجراء جديد 📝", style="BoldLabel.TLabel")
        self.lbl_action_form_title.pack(anchor="ne", pady=(0,15), padx=10)
        
        input_strip = ttk.Frame(form_frame, style="Card.TFrame"); input_strip.pack(fill="x", anchor="e") 
        ttk.Label(input_strip, text="الموظف:", style="CardLabel.TLabel").pack(side="right", padx=(5, 10))
        self.cmb_action_emp = ttk.Combobox(input_strip, width=25, justify="right", font=FONT_BODY)
        self.update_action_emp_list(); self.cmb_action_emp.pack(side="right", padx=(15, 0))
        self.cmb_action_emp.bind('<KeyRelease>', self.on_action_emp_search)

        ttk.Label(input_strip, text="النوع:", style="CardLabel.TLabel").pack(side="right", padx=(5, 10))
        self.cmb_action_type = ttk.Combobox(input_strip, state="readonly", width=15, justify="right", font=FONT_BODY)
        self.cmb_action_type['values'] = ["إجازة سنوية", "إجازة مرضية", "إجازة استثنائية", "مأمورية عمل", "أخرى"]
        self.cmb_action_type.current(0); self.cmb_action_type.pack(side="right", padx=(15, 0))
        self.cmb_action_type.bind("<<ComboboxSelected>>", self.toggle_other_type) 
        self.ent_other_type = ttk.Entry(input_strip, width=15, justify="right", font=FONT_BODY)
        
        ttk.Label(input_strip, text="من:", style="CardLabel.TLabel").pack(side="right", padx=(5, 10))
        self.ent_action_start = ttk.Entry(input_strip, width=10, justify="center", font=FONT_BODY)
        self.ent_action_start.pack(side="right", padx=(15, 0)); self.ent_action_start.insert(0, date.today().strftime("%Y-%m-%d"))
        self.ent_action_start.bind("<KeyRelease>", self.calculate_end_date) 

        ttk.Label(input_strip, text="المدة:", style="CardLabel.TLabel").pack(side="right", padx=(5, 10))
        self.ent_duration = ttk.Entry(input_strip, width=5, justify="center", font=FONT_BODY)
        self.ent_duration.pack(side="right", padx=(15, 0)); self.ent_duration.insert(0, "1")
        self.ent_duration.bind("<KeyRelease>", self.calculate_end_date) 

        ttk.Label(input_strip, text="إلى:", style="CardLabel.TLabel").pack(side="right", padx=(5, 10))
        self.ent_action_end = ttk.Entry(input_strip, width=10, justify="center", font=FONT_BODY)
        self.ent_action_end.pack(side="right", padx=(5, 0))
        self.calculate_end_date()

        btn_box = ttk.Frame(form_frame, style="Card.TFrame"); btn_box.pack(fill="x", pady=(20, 5))
        self.btn_save_action = ttk.Button(btn_box, text="حفظ الإجراء 💾", style="Success.TButton", command=self.save_action)
        self.btn_save_action.pack(side="right", padx=5)
        ttk.Button(btn_box, text="تفريغ الحقول / إلغاء 🧹", command=self.clear_action_form).pack(side="right", padx=5)
        ttk.Button(btn_box, text="حذف السجل المحدد 🗑️", style="Danger.TButton", command=self.delete_action).pack(side="left", padx=5)

        search_frame = ttk.Frame(container); search_frame.pack(fill="x", pady=(0, 10))
        ttk.Label(search_frame, text="🔍 بحث بالاسم:", style="TLabel").pack(side="right", padx=(10, 5))
        self.ent_action_search = ttk.Entry(search_frame, width=25, justify="right", font=FONT_BODY)
        self.ent_action_search.pack(side="right", padx=5)
        self.ent_action_search.bind("<KeyRelease>", self.refresh_actions_list)
        
        ttk.Label(search_frame, text="عرض شهر:", style="TLabel").pack(side="right", padx=(20, 5))
        self.filter_month_var = tk.StringVar(value="الكل")
        self.cmb_filter_month = ttk.Combobox(search_frame, textvariable=self.filter_month_var, state="readonly", width=15, justify="right", font=FONT_BODY)
        curr_year = date.today().year; months_list = ["الكل"]
        for y in [curr_year, curr_year-1]:
            for m in range(12, 0, -1): months_list.append(f"{y}-{m:02d}")
        self.cmb_filter_month['values'] = months_list
        self.cmb_filter_month.pack(side="right", padx=5)
        self.cmb_filter_month.bind("<<ComboboxSelected>>", self.refresh_actions_list)

        cols = ("days", "end", "start", "type", "name", "id")
        self.tree_actions = ttk.Treeview(container, columns=cols, show="headings")
        self.tree_actions.heading("id", text="الرقم"); self.tree_actions.heading("name", text="الموظف")
        self.tree_actions.heading("type", text="نوع الإجراء"); self.tree_actions.heading("start", text="من تاريخ")
        self.tree_actions.heading("end", text="إلى تاريخ"); self.tree_actions.heading("days", text="المدة (يوم)")
        for c in cols: self.tree_actions.column(c, anchor="center")
        self.tree_actions.column("name", width=200); self.tree_actions.column("days", width=80)
        self.tree_actions.pack(fill="both", expand=True, pady=5)
        self.tree_actions.bind("<<TreeviewSelect>>", self.on_action_select)
        self.refresh_actions_list()

    def on_action_select(self, event):
        sel = self.tree_actions.selection()
        if not sel: return
        item = self.tree_actions.item(sel[0])['values']
        self.editing_action_ref = {"id": str(item[5]), "start": item[2], "end": item[1]}
        self.cmb_action_emp.set(f"{item[4]} ({item[5]})")
        if item[3] in self.cmb_action_type['values']:
            self.cmb_action_type.set(item[3]); self.ent_other_type.pack_forget()
        else:
            self.cmb_action_type.set("أخرى"); self.ent_other_type.pack(side="right", padx=(15, 0), after=self.cmb_action_type)
            self.ent_other_type.delete(0, tk.END); self.ent_other_type.insert(0, item[3])
        self.ent_action_start.delete(0, tk.END); self.ent_action_start.insert(0, item[2])
        self.ent_action_end.delete(0, tk.END); self.ent_action_end.insert(0, item[1])
        try:
            d1 = datetime.strptime(item[2], "%Y-%m-%d"); d2 = datetime.strptime(item[1], "%Y-%m-%d")
            diff = (d2 - d1).days + 1
            self.ent_duration.delete(0, tk.END); self.ent_duration.insert(0, str(diff))
        except: pass
        self.lbl_action_form_title.config(text="تعديل إجراء موجود ✏️", foreground="#E67E22")
        self.btn_save_action.config(text="حفظ التعديلات 🔄")

    def on_action_emp_search(self, event):
        typed_text = self.cmb_action_emp.get()
        if typed_text == '': self.cmb_action_emp['values'] = self.all_emp_options
        else:
            filtered_data = [item for item in self.all_emp_options if typed_text.lower() in item.lower()]
            self.cmb_action_emp['values'] = filtered_data

    def toggle_other_type(self, event=None):
        if self.cmb_action_type.get() == "أخرى":
            self.ent_other_type.pack(side="right", padx=(15, 0), after=self.cmb_action_type); self.ent_other_type.focus()
        else: self.ent_other_type.pack_forget(); self.ent_other_type.delete(0, tk.END)

    def calculate_end_date(self, event=None):
        start_str = self.ent_action_start.get(); duration_str = self.ent_duration.get()
        if not start_str or not duration_str: return
        try:
            start_date = datetime.strptime(start_str, "%Y-%m-%d").date(); days = int(duration_str)
            if days < 1: return 
            end_date = start_date + timedelta(days=days - 1)
            self.ent_action_end.delete(0, tk.END); self.ent_action_end.insert(0, end_date.strftime("%Y-%m-%d"))
        except ValueError: pass

    def update_action_emp_list(self):
        self.all_emp_options = [f"{data['name']} ({eid})" for eid, data in self.employees.items()]
        self.all_emp_options.sort()
        self.cmb_action_emp['values'] = self.all_emp_options
        self.cmb_report_emp_export['values'] = self.all_emp_options

    def save_action(self):
        emp_str = self.cmb_action_emp.get(); act_type_selection = self.cmb_action_type.get()
        start_date = self.ent_action_start.get(); end_date = self.ent_action_end.get()
        final_act_type = act_type_selection
        if act_type_selection == "أخرى":
            custom_type = self.ent_other_type.get().strip()
            if not custom_type: return messagebox.showerror("خطأ", "يرجى كتابة نوع الإجراء")
            final_act_type = custom_type
        if not emp_str or not start_date or not end_date: return messagebox.showerror("خطأ", "جميع الحقول مطلوبة")
        try:
            d1 = datetime.strptime(start_date, "%Y-%m-%d").date(); d2 = datetime.strptime(end_date, "%Y-%m-%d").date()
            if d2 < d1: return messagebox.showerror("خطأ", "تاريخ النهاية يجب أن يكون بعد تاريخ البداية")
            if '(' in emp_str and ')' in emp_str: emp_id = emp_str.split('(')[-1].replace(')', '')
            else:
                found_id = None
                for eid, edata in self.employees.items():
                    if edata['name'] == emp_str.strip(): found_id = eid; break
                if found_id: emp_id = found_id
                else: return messagebox.showerror("خطأ", "الموظف غير موجود")
            new_action = {"id": emp_id, "name": self.employees[emp_id]['name'], "type": final_act_type, "start": start_date, "end": end_date}
            if self.editing_action_ref:
                for i, act in enumerate(self.actions):
                    if str(act['id']) == self.editing_action_ref['id'] and act['start'] == self.editing_action_ref['start'] and act['end'] == self.editing_action_ref['end']:
                        del self.actions[i]; break
            self.actions.append(new_action); self.save_json_file(ACTIONS_DB, self.actions)
            self.refresh_actions_list(); self.clear_action_form()
            msg = "تم تعديل الإجراء بنجاح" if self.editing_action_ref else "تم حفظ الإجراء بنجاح"
            messagebox.showinfo("تم", msg)
        except ValueError: messagebox.showerror("خطأ", "تأكد من صحة التواريخ")

    def refresh_actions_list(self, event=None):
        for r in self.tree_actions.get_children(): self.tree_actions.delete(r)
        search_txt = self.ent_action_search.get().lower(); filter_month = self.cmb_filter_month.get()
        for act in self.actions:
            if search_txt and (search_txt not in act['name'].lower() and search_txt not in str(act['id'])): continue
            if filter_month != "الكل" and not act['start'].startswith(filter_month): continue
            try:
                d1 = datetime.strptime(act['start'], "%Y-%m-%d"); d2 = datetime.strptime(act['end'], "%Y-%m-%d")
                days_diff = (d2 - d1).days + 1
            except: days_diff = "-"
            self.tree_actions.insert("", tk.END, values=(days_diff, act['end'], act['start'], act['type'], act['name'], act['id']))

    def delete_action(self):
        sel = self.tree_actions.selection()
        if not sel: return
        if messagebox.askyesno("تأكيد", "حذف الإجراء المحدد؟"):
            item = self.tree_actions.item(sel[0])['values']
            act_to_remove = None
            for act in self.actions:
                if str(act['id']) == str(item[5]) and act['start'] == item[2] and act['end'] == item[1]:
                    act_to_remove = act; break
            if act_to_remove:
                self.actions.remove(act_to_remove); self.save_json_file(ACTIONS_DB, self.actions)
                self.refresh_actions_list(); self.clear_action_form()

    def clear_action_form(self):
        self.cmb_action_emp.set(''); self.ent_action_start.delete(0, tk.END); self.ent_action_end.delete(0, tk.END)
        self.ent_duration.delete(0, tk.END); today_str = date.today().strftime("%Y-%m-%d")
        self.ent_action_start.insert(0, today_str); self.ent_action_end.insert(0, today_str); self.ent_duration.insert(0, "1")
        self.cmb_action_type.current(0); self.toggle_other_type()
        self.editing_action_ref = None; self.lbl_action_form_title.config(text="تسجيل إجازة / إجراء جديد 📝", foreground=CLR_TEXT)
        self.btn_save_action.config(text="حفظ الإجراء 💾"); self.tree_actions.selection_remove(self.tree_actions.selection())

    # --- 4. صفحة الموظفين ---
    def init_employees_tab(self):
        container = ttk.Frame(self.tab_employees); container.pack(fill="both", expand=True, padx=20, pady=20)
        form_card = ttk.Frame(container, style="Card.TFrame", padding=20); form_card.pack(fill="x", pady=(0, 10))
        ttk.Label(form_card, text="بيانات الموظف📄", style="BoldLabel.TLabel").pack(anchor="ne", pady=(0,10))
        grid = ttk.Frame(form_card, style="Card.TFrame"); grid.pack(fill="x")
        
        ttk.Label(grid, text="رقم الموظف:", style="BoldLabel.TLabel").grid(row=0, column=9, padx=(5,0), sticky="e")
        self.ent_emp_id = ttk.Entry(grid, width=12, font=FONT_BODY, justify="right"); 
        self.ent_emp_id.grid(row=0, column=8, padx=(10, 5), sticky="e")
        
        ttk.Label(grid, text="الاسم:", style="BoldLabel.TLabel").grid(row=0, column=7, padx=(5,0), sticky="e")
        self.ent_emp_name = ttk.Entry(grid, width=25, font=FONT_BODY, justify="right"); 
        self.ent_emp_name.grid(row=0, column=6, padx=(10, 5), sticky="e")
        
        ttk.Label(grid, text="القسم :", style="BoldLabel.TLabel").grid(row=0, column=5, padx=(5,0), sticky="e")
        self.ent_emp_dept = ttk.Combobox(grid, values=LIST_DEPTS, width=15, font=FONT_BODY, justify="right"); 
        self.ent_emp_dept.grid(row=0, column=4, padx=(10, 5), sticky="e")

        ttk.Label(grid, text="الدوام:", style="BoldLabel.TLabel").grid(row=0, column=3, padx=(5,0), sticky="e")
        self.combo_emp_shift = ttk.Combobox(grid, state="readonly", width=15, font=FONT_BODY, justify="right"); 
        self.combo_emp_shift.grid(row=0, column=2, padx=(10, 5), sticky="e")

        ttk.Label(grid, text="نوع الإعفاء:", style="BoldLabel.TLabel").grid(row=0, column=1, padx=(5,0), sticky="e")
        self.cmb_exempt_type = ttk.Combobox(grid, values=EXEMPT_TYPES, state="readonly", width=12, font=FONT_BODY, justify="right")
        self.cmb_exempt_type.current(0)
        self.cmb_exempt_type.grid(row=0, column=0, padx=(5, 20), sticky="e")

        grid.columnconfigure(0, weight=1)
        
        btn_box = ttk.Frame(form_card, style="Card.TFrame"); btn_box.pack(fill="x", pady=20)
        ttk.Button(btn_box, text="حفظ / تحديث💾", style="Primary.TButton", command=self.save_employee).pack(side="right", padx=5)
        ttk.Button(btn_box, text="جديد", style="Success.TButton", command=self.clear_employee_form).pack(side="right", padx=5)
        ttk.Button(btn_box, text="تصدير الموظفين (Excel)📤", command=self.export_employees_excel).pack(side="right", padx=5)
        ttk.Button(btn_box, text=" استيراد (Excel)📥", command=self.import_employees_excel).pack(side="right", padx=20)
        ttk.Button(btn_box, text="حذف الموظف", command=self.delete_employee).pack(side="left", padx=5)
        filter_frame = ttk.Frame(container); filter_frame.pack(fill="x", pady=(5, 5))
        ttk.Label(filter_frame, text="بحث (اسم/رقم):", style="BoldLabel.TLabel").pack(side="right", padx=(5, 5))
        self.ent_search_emp_list = ttk.Entry(filter_frame, font=FONT_BODY, justify="right", width=20)
        self.ent_search_emp_list.pack(side="right", padx=5)
        self.ent_search_emp_list.bind("<KeyRelease>", self.refresh_emp_list) 
        
        cols = ("exempt_status", "shift", "dept", "name", "id")
        self.tree_emps = ttk.Treeview(container, columns=cols, show="headings")
        self.tree_emps.heading("id", text="الرقم"); self.tree_emps.heading("name", text="الاسم")
        self.tree_emps.heading("dept", text="القسم"); self.tree_emps.heading("shift", text="الدوام")
        self.tree_emps.heading("exempt_status", text="نوع الإعفاء")
        for c in cols: self.tree_emps.column(c, anchor="center")
        self.tree_emps.column("name", width=200)
        self.tree_emps.pack(fill="both", expand=True); self.tree_emps.bind("<<TreeviewSelect>>", self.on_emp_select)
        self.refresh_emp_list()

    def export_employees_excel(self):
        if not self.employees: return messagebox.showwarning("تنبيه", "لا توجد بيانات موظفين لتصديرها")
        data = []
        for emp_id, details in self.employees.items():
            ex = details.get('exempt_type', "لا يوجد")
            if details.get('exempt') is True and ex == "لا يوجد": ex = "كلي" 
            
            data.append({
                "رقم الموظف": emp_id, 
                "الاسم": details['name'], 
                "القسم": details.get('dept', ''), 
                "الدوام": details.get('shift', ''), 
                "نوع الإعفاء": ex
            })
        df = pd.DataFrame(data)
        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx", title="تصدير بيانات الموظفين")
        if file_path:
            try: df.to_excel(file_path, index=False); messagebox.showinfo("تم", "تم تصدير بيانات الموظفين بنجاح")
            except Exception as e: messagebox.showerror("خطأ", str(e))

    def import_employees_excel(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls")])
        if not file_path: return
        try:
            df = pd.read_excel(file_path)
            df.columns = [str(c).strip() for c in df.columns]
            count = 0
            for _, row in df.iterrows():
                e_id = row.get('رقم الموظف') or row.get('الرقم') or row.get('ID')
                e_name = row.get('الاسم') or row.get('Name')
                e_dept = row.get('القسم') or row.get('Department')
                e_shift = row.get('الدوام') or row.get('Shift')
                
                e_exempt_type = row.get('نوع الإعفاء') or row.get('Exempt Type')
                if pd.isna(e_exempt_type): e_exempt_type = "لا يوجد"
                
                e_exempt_bool = row.get('معفي') or row.get('Exempt')
                if str(e_exempt_bool).lower() in ['yes', 'true', '1', 'نعم', 'صحيح']:
                    e_exempt_type = "كلي"

                if pd.isna(e_id) or pd.isna(e_name): continue
                
                self.employees[str(e_id).split('.')[0]] = {
                    "name": str(e_name).strip(), 
                    "shift": str(e_shift) if not pd.isna(e_shift) else "الدوام الرسمي", 
                    "dept": str(e_dept) if not pd.isna(e_dept) else "الموارد البشرية", 
                    "exempt_type": e_exempt_type
                }
                count += 1
            self.save_json_file(EMP_DB, self.employees); self.refresh_emp_list(); self.update_action_emp_list()
            messagebox.showinfo("تم", f"تم تحديث بيانات {count} موظف بنجاح.")
        except Exception as e: messagebox.showerror("خطأ في الاستيراد", f"تأكد من صحة الملف.\nالخطأ: {str(e)}")

    # --- 5. الدوامات ---
    def init_shifts_tab(self):
        paned = ttk.PanedWindow(self.tab_shifts, orient="horizontal"); paned.pack(fill="both", expand=True, padx=15, pady=15)
        left_list = ttk.Frame(paned, style="Card.TFrame", padding=15); right_settings = ttk.Frame(paned, style="Card.TFrame", padding=20)
        paned.add(right_settings, weight=3); paned.add(left_list, weight=1)
        ttk.Label(left_list, text=" قائمة الدوامات📋", style="BoldLabel.TLabel").pack(pady=(0,5))
        self.list_shifts = tk.Listbox(left_list, font=FONT_LIST, height=20, justify="right", bg=CLR_WHITE, fg="black", selectbackground=CLR_ACTIVE, selectforeground=CLR_WHITE)
        self.list_shifts.pack(fill="both", expand=True, pady=5); self.list_shifts.bind('<<ListboxSelect>>', self.on_shift_list_select)
        ttk.Button(left_list, text=" إضافة (تفريغ الحقول)➕", command=self.clear_shift_form).pack(fill="x", pady=2)
        ttk.Button(left_list, text="حذف الدوام🗑️", command=self.delete_shift).pack(fill="x", pady=2)
        btns_frame = ttk.Frame(right_settings, style="Card.TFrame"); btns_frame.pack(side="bottom", fill="x", pady=15)
        ttk.Button(btns_frame, text="حفظ التغييرات💾", style="Success.TButton", command=self.smart_save_shift).pack(side="right", expand=True, fill="x", padx=5)
        top_settings = ttk.LabelFrame(right_settings, text=" الإعدادات العامة ⚙️", padding=15, labelanchor="ne"); top_settings.pack(side="top", fill="x", pady=(0, 10))
        row1 = ttk.Frame(top_settings); row1.pack(fill="x", pady=5)
        ttk.Label(row1, text="اسم الدوام:", style="BoldLabel.TLabel").pack(side="right", padx=10)
        self.ent_shift_name = ttk.Entry(row1, font=FONT_BODY, justify="right"); self.ent_shift_name.pack(side="right", fill="x", expand=True)
        row2 = ttk.Frame(top_settings); row2.pack(fill="x", pady=10)
        ttk.Label(row2, text="سماح تأخير (دقيقة):", style="BoldLabel.TLabel").pack(side="right", padx=5)
        self.v_global_grace_in = tk.StringVar(value="0"); ttk.Entry(row2, textvariable=self.v_global_grace_in, width=5, justify="center").pack(side="right", padx=5)
        ttk.Label(row2, text="|", foreground="gray").pack(side="right", padx=20)
        ttk.Label(row2, text="سماح انصراف (دقيقة):", style="BoldLabel.TLabel").pack(side="right", padx=5)
        self.v_global_grace_out = tk.StringVar(value="0"); ttk.Entry(row2, textvariable=self.v_global_grace_out, width=5, justify="center").pack(side="right", padx=5)
        ttk.Label(row2, text="(ملاحظة: وقت السماح يطبق على جميع الأيام المختاره)", style="NoteLabel.TLabel").pack(side="left", padx=10)
        center_wrapper = ttk.Frame(right_settings, style="Card.TFrame"); center_wrapper.pack(side="top", fill="both", expand=True)
        self.days_frame_container = ttk.Frame(center_wrapper, style="Card.TFrame"); self.days_frame_container.place(relx=0.5, rely=0.5, anchor="center")
        headers = ["حالة اليوم", "انصراف (End)", "حضور (Start)", "اليوم"]
        for col, txt in enumerate(headers): ttk.Label(self.days_frame_container, text=txt, font=("Segoe UI", 10, "bold"), style="CardLabel.TLabel").grid(row=0, column=col, padx=10, pady=8)
        self.days_vars = {}; self.days_widgets = {}
        ar_days = ["السبت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"]
        en_days = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        for i, (ar, en) in enumerate(zip(ar_days, en_days)):
            r = i + 1
            v_active = tk.BooleanVar(value=False if en=="Friday" else True)
            lbl = ttk.Label(self.days_frame_container, text=ar, style="CardLabel.TLabel")
            lbl.grid(row=r, column=3, padx=10, pady=5, sticky="e")
            v_start = tk.StringVar(value="08:00")
            e_start = ttk.Entry(self.days_frame_container, textvariable=v_start, width=12, justify="center")
            e_start.grid(row=r, column=2, padx=5)
            v_end = tk.StringVar(value="17:00")
            e_end = ttk.Entry(self.days_frame_container, textvariable=v_end, width=12, justify="center")
            e_end.grid(row=r, column=1, padx=5)
            chk_active = ttk.Checkbutton(self.days_frame_container, variable=v_active, text="يوم عمل", style="Switch.TCheckbutton", command=lambda d=en: self.update_row_visuals(d))
            chk_active.grid(row=r, column=0, padx=5, pady=4)
            self.days_vars[en] = {'active': v_active, 'start': v_start, 'end': v_end}
            self.days_widgets[en] = [e_start, e_end, chk_active]
            self.update_row_visuals(en)
        self.refresh_shift_listbox()

    def update_row_visuals(self, d):
        s=self.days_vars[d]['active'].get(); w=self.days_widgets[d]
        if s:
            w[0].config(state='normal'); w[1].config(state='normal')
        else:
            w[0].config(state='disabled'); w[1].config(state='disabled')

    def create_default_shift(self):
        d = {"grace_in": "0", "grace_out": "0", "days": {day: {"active": False if day=="Friday" else True, "start":"08:00", "end":"17:00"} for day in ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]}}
        self.shifts["الدوام الرسمي"] = d; self.save_json_file(SHIFTS_DB, self.shifts)
    
    def refresh_emp_list(self, event=None): 
        for r in self.tree_emps.get_children(): self.tree_emps.delete(r)
        search_query = self.ent_search_emp_list.get().strip().lower() 
        try:
            sorted_ids = sorted(self.employees.keys(), key=lambda x: int(x))
        except:
            sorted_ids = sorted(self.employees.keys())

        for i in sorted_ids:
            d = self.employees[i]; emp_dept = d.get('dept', 'الحسابات'); emp_name = d.get('name', '').lower(); emp_id = str(i).lower()
            ex_display = d.get('exempt_type', 'لا يوجد')
            
            if search_query and (search_query not in emp_name and search_query not in emp_id): continue
            self.tree_emps.insert("", tk.END, values=(ex_display, d['shift'], emp_dept, d['name'], i))
            
    def on_emp_select(self, e): 
        if self.tree_emps.selection(): 
            v=self.tree_emps.item(self.tree_emps.selection())['values']
            self.ent_emp_id.delete(0, tk.END); self.ent_emp_id.insert(0, v[4])
            self.ent_emp_name.delete(0, tk.END); self.ent_emp_name.insert(0, v[3])
            self.ent_emp_dept.set(v[2]); self.combo_emp_shift.set(v[1])
            self.cmb_exempt_type.set(v[0])

    def save_employee(self): 
        i,n,s = self.ent_emp_id.get(), self.ent_emp_name.get(), self.combo_emp_shift.get(); dpt = self.ent_emp_dept.get()
        ex_type = self.cmb_exempt_type.get()
        if not dpt: dpt = "الحسابات"
        if i and n and s: 
            self.employees[str(i)]={
                "name":n, "shift":s, "dept":dpt, 
                "exempt_type": ex_type,
                "exempt": (ex_type == "كلي") 
            }
            self.save_json_file(EMP_DB, self.employees); self.refresh_emp_list(); self.update_action_emp_list(); messagebox.showinfo("تم", "تم الحفظ")
            
    def delete_employee(self): 
        if not self.tree_emps.selection(): return
        if messagebox.askyesno("تأكيد الحذف", "هل أنت متأكد من رغبتك في حذف الموظف المحدد؟"):
            emp_id_to_del = str(self.tree_emps.item(self.tree_emps.selection())['values'][4])
            if emp_id_to_del in self.employees:
                del self.employees[emp_id_to_del]; self.save_json_file(EMP_DB, self.employees); self.refresh_emp_list(); self.clear_employee_form(); self.update_action_emp_list(); messagebox.showinfo("تم", "تم الحذف بنجاح")
    
    def clear_employee_form(self): 
        self.ent_emp_id.delete(0, tk.END); self.ent_emp_name.delete(0, tk.END); self.ent_emp_dept.set("الحسابات"); self.combo_emp_shift.set(''); self.ent_emp_id.focus()
        self.cmb_exempt_type.current(0) 

    def refresh_shift_listbox(self): self.list_shifts.delete(0, tk.END); [self.list_shifts.insert(tk.END, n) for n in self.shifts]; self.combo_emp_shift['values'] = list(self.shifts.keys())
    def clear_shift_form(self): 
        self.ent_shift_name.delete(0, tk.END); self.list_shifts.selection_clear(0, tk.END); self.v_global_grace_in.set("0"); self.v_global_grace_out.set("0")
        for d, v in self.days_vars.items(): v['start'].set("08:00"); v['end'].set("17:00"); v['active'].set(False if d=="Friday" else True); self.update_row_visuals(d)
    def on_shift_list_select(self, e):
        if not self.list_shifts.curselection(): return
        n = self.list_shifts.get(self.list_shifts.curselection()); self.ent_shift_name.delete(0, tk.END); self.ent_shift_name.insert(0, n); d = self.shifts[n]
        self.v_global_grace_in.set(d.get('grace_in', "0")); self.v_global_grace_out.set(d.get('grace_out', "0")); days_data = d.get('days', d)
        for k, v in self.days_vars.items(): dd = days_data.get(k, {"active":False}); v['active'].set(dd['active']); v['start'].set(dd.get('start', "08:00")); v['end'].set(dd.get('end', "17:00")); self.update_row_visuals(k)
    def delete_shift(self): 
        if self.list_shifts.curselection(): del self.shifts[self.list_shifts.get(self.list_shifts.curselection())]; self.save_json_file(SHIFTS_DB, self.shifts); self.refresh_shift_listbox(); self.clear_shift_form()
    def smart_save_shift(self):
        n = self.ent_shift_name.get().strip()
        if not n: return messagebox.showwarning("تنبيه", "يرجى كتابة اسم الدوام")
        data = {"grace_in": self.v_global_grace_in.get(), "grace_out": self.v_global_grace_out.get(), "days": {k: {"active": v['active'].get(), "start": v['start'].get(), "end": v['end'].get()} for k, v in self.days_vars.items()}}
        if n in self.shifts and not messagebox.askyesno("تنبيه", f"تحديث '{n}'؟"): return
        self.shifts[n] = data; self.save_json_file(SHIFTS_DB, self.shifts); self.refresh_shift_listbox(); messagebox.showinfo("تم", "تم الحفظ")

if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceSystem(root)
    root.mainloop()
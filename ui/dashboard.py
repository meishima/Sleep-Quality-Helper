import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, data_handler):
        super().__init__(master)
        self.data_handler = data_handler
        
        # Configure Grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 1. Header with KPI Cards
        self.create_kpi_section()

        # 2. Charts Section (Scrollable)
        self.scrollable = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scrollable.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.scrollable.grid_columnconfigure(0, weight=1)
        self.scrollable.grid_columnconfigure(1, weight=1)

        if self.data_handler:
            self.create_charts()

    def create_kpi_section(self):
        stats = self.data_handler.get_summary_stats()
        
        kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        kpi_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        kpi_frame.grid_columnconfigure((0,1,2,3), weight=1)

        # Helper to make cards
        def make_card(parent, title, value, col, color):
            frame = ctk.CTkFrame(parent, fg_color=color)
            frame.grid(row=0, column=col, padx=10, sticky="ew")
            ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=14)).pack(pady=(15,0))
            ctk.CTkLabel(frame, text=value, font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(5,15))

        make_card(kpi_frame, "Ortalama Uyku", f"{stats['avg_sleep']} sa", 0, "#2980b9")
        make_card(kpi_frame, "Uyku Kalitesi", f"{stats['avg_quality']}/10", 1, "#27ae60")
        make_card(kpi_frame, "Ortalama Stres", f"{stats['avg_stress']}/10", 2, "#e74c3c")
        make_card(kpi_frame, "Toplam Kullanıcı", str(stats['total_users']), 3, "#8e44ad")

    def create_charts(self):
        # Use dark background style
        plt.style.use('dark_background')
        
        # Row 0
        self.add_chart(self.create_activity_quality_chart, 0, 0)
        self.add_chart(self.create_disorder_chart, 0, 1)

        # Row 1
        self.add_chart(self.create_occupation_chart, 1, 0, colspan=2)
        
        # Row 2
        self.add_chart(self.create_stress_boxplot, 2, 0)
        self.add_chart(self.create_bmi_disorder_chart, 2, 1)

        # Row 3
        self.add_chart(self.create_age_sleep_chart, 3, 0)
        self.add_chart(self.create_gender_stress_chart, 3, 1)

    def add_chart(self, creator_func, row, col, colspan=1):
        frame = ctk.CTkFrame(self.scrollable)
        frame.grid(row=row, column=col, columnspan=colspan, padx=10, pady=10, sticky="nsew")
        
        fig = creator_func()
        fig.patch.set_facecolor('#2b2b2b') 
        
        canvas = FigureCanvasTkAgg(fig, frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
        plt.close(fig)

    # --- Chart Creators (Turkish) ---

    def create_activity_quality_chart(self):
        # Bar Chart showing Avg Quality per Activity Group
        data = self.data_handler.get_activity_quality_bins()
        # Translate Index (Sedentary -> Sedanter, etc) - Using map if keys exist
        data.index = [self.data_handler.get_translation(i) for i in data.index]
        
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.set_facecolor('#2b2b2b')
        data.plot(kind='bar', ax=ax, color='#00d2d3', alpha=0.8)
        
        ax.set_title("Egzersiz İşe Yarıyor mu?", color='white', fontsize=10)
        ax.set_xlabel("Aktivite Seviyesi", color='gray', fontsize=8)
        ax.set_ylabel("Ort. Kalite (1-10)", color='gray', fontsize=8)
        ax.set_ylim(4, 9)
        ax.tick_params(colors='gray', labelsize=8, axis='x', rotation=0)
        for spine in ax.spines.values(): spine.set_edgecolor('gray')
        plt.tight_layout()
        return fig

    def create_disorder_chart(self):
        data = self.data_handler.get_disorder_counts()
        # Translate Index (Gender) and Columns (Disorder)
        data.index = [self.data_handler.get_translation(i) for i in data.index]
        data.columns = [self.data_handler.get_translation(c) for c in data.columns]
        
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.set_facecolor('#2b2b2b')
        data.plot(kind='bar', stacked=True, ax=ax, color=['#badc58', '#ff7979', '#f9ca24'])
        ax.set_title("Cinsiyete Göre Rahatsızlıklar", color='white', fontsize=10)
        ax.set_xlabel("")
        ax.tick_params(colors='gray', labelsize=8, axis='x', rotation=0)
        ax.legend(fontsize=8, facecolor='#2b2b2b', edgecolor='gray', labelcolor='white')
        for spine in ax.spines.values(): spine.set_edgecolor('gray')
        plt.tight_layout()
        return fig

    def create_occupation_chart(self):
        stats = self.data_handler.get_occupation_sleep_stats()
        # Translate Index (Occupations)
        stats.index = [self.data_handler.get_translation(i) for i in stats.index]
        
        fig, ax = plt.subplots(figsize=(10, 4), dpi=100)
        ax.set_facecolor('#2b2b2b')
        stats['Sleep Duration'].plot(kind='bar', ax=ax, color='#22a6b3')
        ax.set_title("Mesleklere Göre Ort. Uyku Süresi", color='white', fontsize=10)
        ax.set_xlabel("")
        ax.tick_params(colors='gray', labelsize=8, axis='x', rotation=45)
        ax.set_ylim(5, 8.5)
        for spine in ax.spines.values(): spine.set_edgecolor('gray')
        plt.tight_layout()
        return fig

    def create_stress_boxplot(self):
        data_dict = self.data_handler.get_stress_sleep_distribution()
        
        # Translate Keys
        tr_data = {
            "Düşük Stres": data_dict['Low Stress'],
            "Orta Stres": data_dict['Med Stress'],
            "Yüksek Stres": data_dict['High Stress']
        }
        
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.set_facecolor('#2b2b2b')
        
        labels = list(tr_data.keys())
        values = list(tr_data.values())
        
        bp = ax.boxplot(values, labels=labels, patch_artist=True, 
                        boxprops=dict(facecolor='#eb4d4b', color='gray'),
                        capprops=dict(color='gray'),
                        whiskerprops=dict(color='gray'),
                        medianprops=dict(color='white'))
        
        ax.set_title("Stresin Uykuya Etkisi", color='white', fontsize=10)
        ax.set_ylabel("Uyku Süresi (saat)", color='gray', fontsize=8)
        ax.tick_params(colors='gray', labelsize=8)
        for spine in ax.spines.values(): spine.set_edgecolor('gray')
        plt.tight_layout()
        return fig

    def create_bmi_disorder_chart(self):
        data = self.data_handler.get_bmi_disorder_data()
        # Translate Index (BMI) & Columns (Disorder)
        data.index = [self.data_handler.get_translation(i) for i in data.index]
        data.columns = [self.data_handler.get_translation(c) for c in data.columns]
        
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.set_facecolor('#2b2b2b')
        
        data_pct = data.div(data.sum(1), axis=0) * 100
        
        data_pct.plot(kind='bar', stacked=True, ax=ax, color=['#6ab04c', '#d63031', '#f0932b'])
        ax.set_title("Obezite Riski (Uyku Apnesi Dağılımı)", color='white', fontsize=10)
        ax.set_ylabel("Yüzde %", color='gray', fontsize=8)
        ax.set_xlabel("")
        ax.tick_params(colors='gray', labelsize=8, axis='x', rotation=0)
        ax.legend(title="Durum", fontsize=7, facecolor='#2b2b2b', edgecolor='gray', labelcolor='white', bbox_to_anchor=(1, 1))
        for spine in ax.spines.values(): spine.set_edgecolor('gray')
        plt.tight_layout()
        return fig

    def create_age_sleep_chart(self):
        data = self.data_handler.get_age_sleep_data()
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.set_facecolor('#2b2b2b')
        ax.scatter(data['Age'], data['Sleep Duration'], alpha=0.5, color='#9b59b6')
        ax.set_title("Yaşlandıkça Daha mı Az Uyuyoruz?", color='white', fontsize=10)
        ax.set_xlabel("Yaş", color='gray', fontsize=8)
        ax.set_ylabel("Uyku Süresi", color='gray', fontsize=8)
        ax.tick_params(colors='gray', labelsize=8)
        for spine in ax.spines.values(): spine.set_edgecolor('gray')
        plt.tight_layout()
        return fig

    def create_gender_stress_chart(self):
        data = self.data_handler.get_gender_stress_data()
        # Translate Index (Gender)
        data.index = [self.data_handler.get_translation(i) for i in data.index]
        
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.set_facecolor('#2b2b2b')
        data.plot(kind='bar', ax=ax, color=['#3498db', '#e84393'])
        ax.set_title("Cinsiyete Göre Stres", color='white', fontsize=10)
        ax.set_xlabel("")
        ax.set_ylabel("Ort. Stres Seviyesi", color='gray', fontsize=8)
        ax.tick_params(colors='gray', labelsize=8, axis='x', rotation=0)
        ax.set_ylim(0, 10)
        for spine in ax.spines.values(): spine.set_edgecolor('gray')
        plt.tight_layout()
        return fig

import customtkinter as ctk

class RecommendationsFrame(ctk.CTkFrame):
    def __init__(self, master, data_handler):
        super().__init__(master)
        self.data_handler = data_handler
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1) 

        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, pady=10, sticky="ew")
        self.label = ctk.CTkLabel(self.header_frame, text="Uyku Sağlığı Değerlendirmesi", font=ctk.CTkFont(size=24, weight="bold"))
        self.label.pack()

        # Main Content
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=1) # Results column

        # --- Left Side: Inputs ---
        self.input_frame = ctk.CTkFrame(self.content_frame)
        self.input_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=10)
        self.create_inputs()

        # --- Right Side: Results ---
        self.result_container = ctk.CTkFrame(self.content_frame)
        self.result_container.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=10)
        self.result_container.grid_columnconfigure(0, weight=1)
        self.result_container.grid_rowconfigure(4, weight=1) # Action plan expands

        # Placeholder for results
        self.score_label = ctk.CTkLabel(self.result_container, text="Veri Giriniz...", font=ctk.CTkFont(size=20, weight="bold"), text_color="gray")
        self.score_label.grid(row=0, column=0, pady=(40, 10))

        self.progress_bar = ctk.CTkProgressBar(self.result_container, width=250, height=20)
        self.progress_bar.grid(row=1, column=0, pady=10)
        self.progress_bar.set(0)

        self.persona_label = ctk.CTkLabel(self.result_container, text="", font=ctk.CTkFont(size=16, slant="italic"))
        self.persona_label.grid(row=2, column=0, pady=10)

        self.details_label = ctk.CTkLabel(self.result_container, text="", font=ctk.CTkFont(size=12))
        self.details_label.grid(row=3, column=0, pady=5)

        self.action_plan_frame = ctk.CTkScrollableFrame(self.result_container, label_text="Eylem Planınız", fg_color="transparent")
        self.action_plan_frame.grid(row=4, column=0, sticky="nsew", padx=10, pady=10)

    def create_inputs(self):
        # 1. Occupation
        ctk.CTkLabel(self.input_frame, text="Meslek:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        
        # Get English occupations but display Turkish
        raw_occupations = self.data_handler.get_occupations() if self.data_handler else []
        self.occ_display_map = {self.data_handler.get_translation(o): o for o in raw_occupations}
        self.occ_display_map["Diğer"] = "Other"
        
        display_occupations = sorted(list(self.occ_display_map.keys()))
        
        self.occupation_var = ctk.StringVar(value="Diğer")
        ctk.CTkComboBox(self.input_frame, values=display_occupations, variable=self.occupation_var).grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # 2. Gender
        ctk.CTkLabel(self.input_frame, text="Cinsiyet:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.gender_var = ctk.StringVar(value="Erkek")
        ctk.CTkComboBox(self.input_frame, values=["Erkek", "Kadın"], variable=self.gender_var).grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        # 3. Age
        ctk.CTkLabel(self.input_frame, text="Yaş:").grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.age_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Örn: 30")
        self.age_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        # 4. Sleep
        ctk.CTkLabel(self.input_frame, text="Uyku (saat):").grid(row=3, column=0, padx=10, pady=10, sticky="e")
        self.sleep_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Örn: 6.5")
        self.sleep_entry.grid(row=3, column=1, padx=10, pady=10, sticky="ew")

        # 5. Steps
        ctk.CTkLabel(self.input_frame, text="Günlük Adım:").grid(row=4, column=0, padx=10, pady=10, sticky="e")
        self.steps_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Örn: 5000")
        self.steps_entry.grid(row=4, column=1, padx=10, pady=10, sticky="ew")

        # 6. BMI
        ctk.CTkLabel(self.input_frame, text="Vücut Kitle Endeksi:").grid(row=5, column=0, padx=10, pady=10, sticky="e")
        self.bmi_var = ctk.StringVar(value="Normal")
        ctk.CTkComboBox(self.input_frame, values=["Normal", "Kilolu", "Obez"], variable=self.bmi_var).grid(row=5, column=1, padx=10, pady=10, sticky="ew")

        # 7. Stress (Slider with Label)
        ctk.CTkLabel(self.input_frame, text="Stres Seviyesi:").grid(row=6, column=0, padx=10, pady=10, sticky="e")
        
        slider_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        slider_frame.grid(row=6, column=1, padx=10, pady=10, sticky="ew")
        slider_frame.grid_columnconfigure(0, weight=1)
        
        self.stress_value_label = ctk.CTkLabel(slider_frame, text="5", width=20)
        self.stress_value_label.grid(row=0, column=1, padx=(5, 0))

        self.stress_slider = ctk.CTkSlider(slider_frame, from_=1, to=10, number_of_steps=9, command=self.update_stress_label)
        self.stress_slider.grid(row=0, column=0, sticky="ew")
        self.stress_slider.set(5)

        ctk.CTkButton(self.input_frame, text="Uyku Sağlığını Analiz Et", command=self.analyze, fg_color="#2ecc71", hover_color="#27ae60", height=40, font=ctk.CTkFont(size=15, weight="bold")).grid(row=8, column=0, columnspan=2, pady=30, sticky="ew", padx=20)

    def update_stress_label(self, value):
        self.stress_value_label.configure(text=str(int(value)))


    def analyze(self):
        try:
            # Map Turkish inputs back to English for ML
            gender_map = {"Erkek": "Male", "Kadın": "Female"}
            bmi_map = {"Normal": "Normal", "Kilolu": "Overweight", "Obez": "Obese"}
            
            # Occupation Map (UI Turkish -> English Key)
            occ_input = self.occupation_var.get()
            occ_val = self.occ_display_map.get(occ_input, "Other")

            profile = {
                'occupation': occ_val,
                'gender': gender_map.get(self.gender_var.get(), "Male"),
                'age': int(self.age_entry.get()),
                'sleep_duration': float(self.sleep_entry.get()),
                'daily_steps': int(self.steps_entry.get()),
                'bmi_category': bmi_map.get(self.bmi_var.get(), "Normal"),
                'stress_level': int(self.stress_slider.get())
            }
            
            report = self.data_handler.get_detailed_report(profile)
            
            # --- AI Prediction ---
            if hasattr(self.data_handler, 'predict_disorder'):
                report['prediction'] = self.data_handler.predict_disorder(profile)
            else:
                 report['prediction'] = "N/A"

            self.display_report(report)
            
        except ValueError:
            self.score_label.configure(text="Girdileri Kontrol Edin", text_color="red")
            self.persona_label.configure(text="Yaş, Uyku ve Adım alanlarına sayı girdiğinizden emin olun.")


    def display_report(self, report):
        score = report['score']
        
        # Color logic
        color = "#e74c3c" # Red
        if score >= 80: color = "#2ecc71" # Green
        elif score >= 50: color = "#f1c40f" # Yellow

        self.score_label.configure(text=f"Sağlık Puanı: {score}/100", text_color=color)
        self.progress_bar.set(score / 100)
        self.progress_bar.configure(progress_color=color)
        
        self.persona_label.configure(text=f"Uyku Kişiliği: {report['persona']}")
        self.details_label.configure(text=report['comparison'])

        # Clear previous action plan
        for widget in self.action_plan_frame.winfo_children():
            widget.destroy()

        # Rebuild Action Plan
        row = 0
        ctk.CTkLabel(self.action_plan_frame, text="Acil Öneriler:", font=ctk.CTkFont(weight="bold", size=14)).grid(row=row, column=0, sticky="w", pady=(10, 5))
        row += 1
        for action in report['immediate_actions']:
            ctk.CTkLabel(self.action_plan_frame, text=f"• {action}", wraplength=350, justify="left").grid(row=row, column=0, sticky="w", padx=10, pady=2)
            row += 1

        ctk.CTkLabel(self.action_plan_frame, text="Uzun Vadeli Hedefler:", font=ctk.CTkFont(weight="bold", size=14)).grid(row=row, column=0, sticky="w", pady=(15, 5))
        row += 1
        for goal in report['long_term_goals']:
            ctk.CTkLabel(self.action_plan_frame, text=f"➜ {goal}", wraplength=350, justify="left").grid(row=row, column=0, sticky="w", padx=10, pady=2)
            row += 1
        
        # Add Prediction Display if available
        if 'prediction' in report:
             ctk.CTkLabel(self.action_plan_frame, text=f"\nYZ Risk Tahmini: {report['prediction']}", font=ctk.CTkFont(weight="bold", size=14, slant="italic"), text_color="#3498db").grid(row=row, column=0, sticky="w", pady=(15, 5))

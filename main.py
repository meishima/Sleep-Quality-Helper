import customtkinter as ctk
from ui.dashboard import DashboardFrame
from ui.recommendations import RecommendationsFrame
from ui.ml_analysis import MLAnalysisFrame
from data.data_handler import DataHandler

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Uyku Kalitesi Asistanı")
        self.geometry("1400x900")

        # Data Handler
        try:
            self.data_handler = DataHandler()
        except Exception as e:
            print(f"Error loading data: {e}")
            self.data_handler = None

        # Layout configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Uyku Asistanı", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.dashboard_button = ctk.CTkButton(self.sidebar_frame, text="Kontrol Paneli", command=self.show_dashboard)
        self.dashboard_button.grid(row=1, column=0, padx=20, pady=10)

        self.recommendations_button = ctk.CTkButton(self.sidebar_frame, text="Değerlendirme & Tavsiye", command=self.show_recommendations)
        self.recommendations_button.grid(row=2, column=0, padx=20, pady=10)
        
        self.ml_button = ctk.CTkButton(self.sidebar_frame, text="YZ Analizi", command=self.show_ml_analysis)
        self.ml_button.grid(row=3, column=0, padx=20, pady=10)

        # Main Content Frames
        self.dashboard_frame = DashboardFrame(self, self.data_handler)
        self.recommendations_frame = RecommendationsFrame(self, self.data_handler)
        self.ml_frame = MLAnalysisFrame(self, self.data_handler)

        # Initial view
        self.show_dashboard()

    def show_dashboard(self):
        self.select_frame_by_name("dashboard")

    def show_recommendations(self):
        self.select_frame_by_name("recommendations")
        
    def show_ml_analysis(self):
        self.select_frame_by_name("ml")

    def select_frame_by_name(self, name):
        # set button color for selected button
        self.dashboard_button.configure(fg_color=("gray75", "gray25") if name == "dashboard" else "transparent")
        self.recommendations_button.configure(fg_color=("gray75", "gray25") if name == "recommendations" else "transparent")
        self.ml_button.configure(fg_color=("gray75", "gray25") if name == "ml" else "transparent")

        # show selected frame
        if name == "dashboard":
            self.dashboard_frame.grid(row=0, column=1, sticky="nsew")
        else:
            self.dashboard_frame.grid_forget()
        
        if name == "recommendations":
            self.recommendations_frame.grid(row=0, column=1, sticky="nsew")
        else:
            self.recommendations_frame.grid_forget()
            
        if name == "ml":
            self.ml_frame.grid(row=0, column=1, sticky="nsew")
        else:
            self.ml_frame.grid_forget()

if __name__ == "__main__":
    app = App()
    app.mainloop()

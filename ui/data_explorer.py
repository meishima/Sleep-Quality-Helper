import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns

class DataExplorerFrame(ctk.CTkFrame):
    def __init__(self, master, data_handler):
        super().__init__(master)
        self.data_handler = data_handler
        self.columns = self.data_handler.get_plottable_columns()
        self.df = self.data_handler.get_raw_data_for_plot()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Controls Frame
        self.controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.controls_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(self.controls_frame, text="X Ekseni:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
        self.x_var = ctk.StringVar(value=self.columns[0])
        self.x_combo = ctk.CTkComboBox(self.controls_frame, values=self.columns, variable=self.x_var, command=self.update_plot)
        self.x_combo.pack(side="left", padx=5)

        ctk.CTkLabel(self.controls_frame, text="Y Ekseni:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
        self.y_var = ctk.StringVar(value=self.columns[1])
        self.y_combo = ctk.CTkComboBox(self.controls_frame, values=self.columns, variable=self.y_var, command=self.update_plot)
        self.y_combo.pack(side="left", padx=5)

        # Plot Frame
        self.plot_frame = ctk.CTkFrame(self, fg_color="#2b2b2b")
        self.plot_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        self.canvas = None
        self.update_plot()

    def update_plot(self, _=None):
        x_col = self.x_var.get()
        y_col = self.y_var.get()

        if self.canvas:
            self.canvas.get_tk_widget().destroy()

        fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')

        # Scatter Plot with Seaborn for better handling (optional hue later)
        sns.scatterplot(data=self.df, x=x_col, y=y_col, ax=ax, color='#00d2d3', s=80, alpha=0.7)

        ax.set_title(f"{x_col} vs {y_col}", color='white', fontsize=12)
        ax.set_xlabel(x_col, color='white')
        ax.set_ylabel(y_col, color='white')
        ax.tick_params(colors='white', which='both')
        
        for spine in ax.spines.values():
            spine.set_edgecolor('white')

        plt.tight_layout()

        self.canvas = FigureCanvasTkAgg(fig, self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

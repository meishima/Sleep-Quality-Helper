import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd

class MLAnalysisFrame(ctk.CTkFrame):
    def __init__(self, master, data_handler):
        super().__init__(master)
        self.data_handler = data_handler
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(self, text="Gelişmiş Analitik & YZ Kıyaslama", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, pady=20)

        # Tab View
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        
        self.tab_metrics = self.tabview.add("Kıyaslama (Metrics)")
        self.tab_cm = self.tabview.add("Confusion Matrix")
        self.tab_fi = self.tabview.add("Özellik Önemi")
        self.tab_corr = self.tabview.add("Korelasyon")
        
        for tab in [self.tab_metrics, self.tab_cm, self.tab_fi, self.tab_corr]:
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

        if self.data_handler:
            self.create_metrics_chart()
            self.create_confusion_matrix()
            self.create_feature_importance()
            self.create_heatmap()

    def create_metrics_chart(self):
        results = self.data_handler.get_all_metrics()
        
        # Prepare data for plotting
        models = list(results.keys())
        metrics = ["Accuracy", "Precision", "Recall", "F1 Score"]
        
        x = np.arange(len(models))
        width = 0.2
        
        fig, ax = plt.subplots(figsize=(10, 6), dpi=100)
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        
        # Plot bars for each metric
        for i, metric in enumerate(metrics):
            values = [results[m][metric] for m in models]
            # Offsets: -0.3, -0.1, 0.1, 0.3 for 4 bars centered
            offset = width * i - (width * 1.5) 
            ax.bar(x + offset, values, width, label=metric)

        ax.set_ylabel("Skor (0-1)", color='white')
        ax.set_title("Model Performans Kıyaslaması", color='white')
        ax.set_xticks(x)
        ax.set_xticklabels(models, color='white', fontsize=9)
        ax.tick_params(colors='white', axis='y')
        ax.set_ylim(0, 1.1)
        
        # Legend
        ax.legend(facecolor='#2b2b2b', edgecolor='gray', labelcolor='white', loc='lower right')
        
        for spine in ax.spines.values():
            spine.set_edgecolor('white')
            
        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, self.tab_metrics)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def create_confusion_matrix(self):
        # Get Matrix for Best Model (Default)
        cm, classes = self.data_handler.get_confusion_matrix()
        
        fig, ax = plt.subplots(figsize=(6, 5), dpi=100)
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        
        cax = ax.matshow(cm, cmap='Blues', alpha=0.8)
        
        # Axis labels
        ax.set_xticks(np.arange(len(classes)))
        ax.set_yticks(np.arange(len(classes)))
        ax.set_xticklabels(classes, color='white', rotation=45)
        ax.set_yticklabels(classes, color='white')
        
        ax.set_xlabel('Tahmin Edilen', color='white')
        ax.set_ylabel('Gerçek Değer', color='white')
        ax.set_title('Karmaşıklık Matrisi (En İyi Model)', color='white', pad=20)
        
        # Numbers inside box
        for i in range(len(classes)):
            for j in range(len(classes)):
                ax.text(j, i, str(cm[i, j]), va='center', ha='center', color='white' if cm[i, j] > cm.max()/2 else 'black')

        plt.colorbar(cax)
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, self.tab_cm)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def create_feature_importance(self):
        df_fi = self.data_handler.get_feature_importance()
        
        if df_fi is None:
            ctk.CTkLabel(self.tab_fi, text="Random Forest modeli bulunamadı.").pack()
            return
            
        # Top 10 Features
        df_fi = df_fi.head(10).sort_values(by='Importance', ascending=True) # Ascending for horizontal bar
        
        fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        
        ax.barh(df_fi['Feature'], df_fi['Importance'], color='#e17055')
        
        ax.set_title("Özellik Önemi (neler uykuyu etkiliyor?)", color='white')
        ax.set_xlabel("Önem Derecesi", color='white')
        ax.tick_params(colors='white', axis='x')
        ax.tick_params(colors='white', axis='y')
        
        for spine in ax.spines.values():
            spine.set_edgecolor('white')
            
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, self.tab_fi)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def create_heatmap(self):
        corr_matrix = self.data_handler.get_correlation_matrix()
        
        # Translate Columns/Index
        translated_cols = [self.data_handler.get_translation(c) for c in corr_matrix.columns]
        corr_matrix.columns = translated_cols
        corr_matrix.index = translated_cols
        
        fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        
        cax = ax.imshow(corr_matrix, cmap='coolwarm', vmin=-1, vmax=1)
        
        # Add colorbar
        cbar = fig.colorbar(cax)
        cbar.ax.yaxis.set_tick_params(color='white')
        plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color='white')

        # Ticks
        ax.set_xticks(np.arange(len(corr_matrix.columns)))
        ax.set_yticks(np.arange(len(corr_matrix.columns)))
        
        # Labels
        ax.set_xticklabels(corr_matrix.columns, rotation=45, ha="right", color='white')
        ax.set_yticklabels(corr_matrix.columns, color='white')
        
        # Loop over data dimensions and create text annotations.
        for i in range(len(corr_matrix.columns)):
            for j in range(len(corr_matrix.columns)):
                text = ax.text(j, i, f"{corr_matrix.iloc[i, j]:.2f}",
                               ha="center", va="center", color="black" if abs(corr_matrix.iloc[i, j]) < 0.5 else "white", fontsize=8)

        for spine in ax.spines.values():
            spine.set_edgecolor('white')

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, self.tab_corr)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

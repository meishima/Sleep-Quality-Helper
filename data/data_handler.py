import pandas as pd
import os
import sys
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import warnings

warnings.filterwarnings("ignore") # Suppress warnings for cleaner output

class DataHandler:
    TRANSLATION_MAP = {
        # Occupations
        "Accountant": "Muhasebeci",
        "Doctor": "Doktor",
        "Engineer": "Mühendis",
        "Lawyer": "Avukat",
        "Manager": "Yönetici",
        "Nurse": "Hemşire",
        "Sales Representative": "Satış Temsilcisi",
        "Salesperson": "Satış Elemanı",
        "Software Engineer": "Yazılım Müh.",
        "Teacher": "Öğretmen",
        "Scientist": "Bilim İnsanı",
        "Other": "Diğer",
        
        # Gender
        "Male": "Erkek",
        "Female": "Kadın",
        
        # BMI
        "Normal": "Normal",
        "Normal Weight": "Normal",
        "Overweight": "Kilolu",
        "Obese": "Obez",
        
        # Disorders
        "None": "Yok",
        "Insomnia": "Uykusuzluk",
        "Sleep Apnea": "Uyku Apnesi",
        
        # Activity
        "Sedentary": "Hareketsiz",
        "Active": "Aktif",
        "Athlete": "Sporcu",
        
        # Columns / Features for Heatmap
        "Age": "Yaş",
        "Sleep Duration": "Uyku Süresi",
        "Quality of Sleep": "Uyku Kalitesi",
        "Physical Activity Level": "Aktivite",
        "Stress Level": "Stres",
        "Heart Rate": "Kalp Atışı",
        "Daily Steps": "Adım",
        "Sleep Disorder": "Rahatsızlık"
    }

    def __init__(self, filename="Sleep_health_and_lifestyle_dataset.csv"):
        self.filepath = self.get_resource_path(filename)
        self.df = None
        self.models = {}
        self.model_accuracies = {}
        self.best_model = None
        self.encoders = {}
        self.load_data()
        self.train_models() # Train on init

    def get_resource_path(self, relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        import sys
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        
        return os.path.join(base_path, relative_path)

    def get_translation(self, key):
        """Helper to get translation safer."""
        return self.TRANSLATION_MAP.get(key, key)

    def load_data(self):
        """Loads and cleans the dataset."""
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"Dataset not found at {self.filepath}")
        
        self.df = pd.read_csv(self.filepath)
        # Basic cleaning
        self.df['Sleep Disorder'] = self.df['Sleep Disorder'].fillna('None')

    def train_models(self):
        """Trains 5 ML models and selects the best one."""
        # Preprocessing
        df_ml = self.df.copy()
        
        # Encode categorical variables
        categorical_cols = ['Gender', 'Occupation', 'BMI Category', 'Sleep Disorder']
        for col in categorical_cols:
            le = LabelEncoder()
            df_ml[col] = le.fit_transform(df_ml[col])
            self.encoders[col] = le

        # Features and Target
        # Removed 'Person ID' and 'Blood Pressure' (simplification)
        features = ['Gender', 'Age', 'Occupation', 'Sleep Duration', 'Quality of Sleep', 
                    'Physical Activity Level', 'Stress Level', 'BMI Category', 'Heart Rate', 'Daily Steps']
        
        X = df_ml[features]
        y = df_ml['Sleep Disorder']

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Store test data for later visualization (Confusion matrix etc.)
        self.X_test = X_test
        self.y_test = y_test

        # Define Models
        classifiers = {
            "Logistic Regression": LogisticRegression(max_iter=1000),
            "Random Forest": RandomForestClassifier(n_estimators=100),
            "SVM": SVC(probability=True),
            "KNN": KNeighborsClassifier(),
            "Gradient Boosting": GradientBoostingClassifier()
        }

        self.models = {}
        self.model_accuracies = {} # For backward compatibility
        self.model_results = {} # For new metrics
        
        best_acc = 0
        
        for name, clf in classifiers.items():
            clf.fit(X_train, y_train)
            preds = clf.predict(X_test)
            
            acc = accuracy_score(y_test, preds)
            prec = precision_score(y_test, preds, average='weighted', zero_division=0)
            rec = recall_score(y_test, preds, average='weighted', zero_division=0)
            f1 = f1_score(y_test, preds, average='weighted', zero_division=0)
            
            self.models[name] = clf
            self.model_accuracies[name] = acc
            self.model_results[name] = {
                "Accuracy": acc,
                "Precision": prec,
                "Recall": rec,
                "F1 Score": f1
            }
            
            if acc > best_acc:
                best_acc = acc
                self.best_model = clf
                self.best_model_name = name
                
    def predict_disorder(self, user_profile):
        """Predicts sleep disorder for a user profile."""
        if not self.best_model:
            return "Model not trained"

        # Prepare input vector
        # Must match feature order: Gender, Age, Occupation, Sleep Duration, Quality, Physical Activity, Stress, BMI, Heart Rate, Steps
        
        # We need to handle missing inputs (e.g. Heart Rate, Quality) by using averages or user input if we add them
        # For now, we will use dataset averages for missing fields to allow prediction
        
        defaults = self.df.mean(numeric_only=True)
        default_quality = defaults['Quality of Sleep']
        default_activity = defaults['Physical Activity Level']
        default_hr = defaults['Heart Rate']
        
        # Encoding
        gender_code = self.encoders['Gender'].transform([user_profile['gender']])[0]
        
        occ_input = user_profile['occupation']
        if occ_input not in self.encoders['Occupation'].classes_:
            occ_input = "Engineer" # Fallback
        occ_code = self.encoders['Occupation'].transform([occ_input])[0]
        
        bmi_input = user_profile['bmi_category']
        if bmi_input not in self.encoders['BMI Category'].classes_:
             bmi_input = "Normal"
        bmi_code = self.encoders['BMI Category'].transform([bmi_input])[0]

        input_vector = [[
            gender_code,
            user_profile['age'],
            occ_code,
            user_profile['sleep_duration'],
            default_quality, # Estimation
            default_activity, # Estimation (could link to steps)
            user_profile['stress_level'],
            bmi_code,
            default_hr, # Estimation
            user_profile['daily_steps']
        ]]
        
        pred_code = self.best_model.predict(input_vector)[0]
        return self.encoders['Sleep Disorder'].inverse_transform([pred_code])[0]

    def get_model_performance(self):
        return self.model_accuracies, self.best_model_name

    def get_all_metrics(self):
        """Returns the dictionary containing Acc, Prec, Rec, F1 for all models."""
        return self.model_results

    def get_confusion_matrix(self, model_name=None):
        """Returns confusion matrix for the specified (or best) model."""
        if not model_name:
            # Default to best model
            model_name = self.best_model_name
        
        model = self.models[model_name]
        y_pred = model.predict(self.X_test)
        cm = confusion_matrix(self.y_test, y_pred)
        
        # Get class names from encoder
        classes = self.encoders['Sleep Disorder'].classes_
        
        # Translate class names if possible
        tr_classes = [self.get_translation(c) for c in classes]
        
        return cm, tr_classes

    def get_feature_importance(self):
        """Returns feature importance from Random Forest model."""
        if "Random Forest" in self.models:
            rf = self.models["Random Forest"]
            importances = rf.feature_importances_
            feature_names = self.X_test.columns
            
            # Create a dataframe for easy sorting
            fi_df = pd.DataFrame({'Feature': feature_names, 'Importance': importances})
            fi_df = fi_df.sort_values(by='Importance', ascending=False)
            
            # Translate feature names for display
            fi_df['Feature'] = fi_df['Feature'].apply(lambda x: self.get_translation(x.split('_')[0]) if '_' not in x else x)
            
            return fi_df
        return None

    def get_plottable_columns(self):
        """Returns list of columns suitable for scatter plots (Numeric + Ordinal)."""
        # Return translations where possible
        cols = ['Age', 'Sleep Duration', 'Quality of Sleep', 'Physical Activity Level', 
                'Stress Level', 'Heart Rate', 'Daily Steps']
        return [self.get_translation(c) for c in cols]

    def get_raw_data_for_plot(self):
        """Returns dataframe with translated columns for easier plotting."""
        df_plot = self.df.copy()
        
        # Rename columns to Turkish
        trans_map = {}
        for col in df_plot.columns:
            trans_map[col] = self.get_translation(col)
        
        df_plot.rename(columns=trans_map, inplace=True)
        return df_plot

    def get_correlation_matrix(self):
        """Calculates the correlation matrix for relevant numerical/encoded features."""
        df_ml = self.df.copy()
        
        # Encode
        categorical_cols = ['Gender', 'Occupation', 'BMI Category', 'Sleep Disorder']
        for col in categorical_cols:
            le = LabelEncoder()
            # Handle potential NaNs just in case, though load_data handles Sleep Disorder
            df_ml[col] = le.fit_transform(df_ml[col].astype(str))
            
        # Select columns for heatmap
        cols = ['Age', 'Sleep Duration', 'Quality of Sleep', 'Physical Activity Level', 
                'Stress Level', 'Heart Rate', 'Daily Steps', 'Sleep Disorder']
        
        return df_ml[cols].corr()

    def get_summary_stats(self):
        """Returns key summary statistics for KPI cards."""
        return {
            'avg_sleep': round(self.df['Sleep Duration'].mean(), 1),
            'avg_stress': round(self.df['Stress Level'].mean(), 1),
            'avg_quality': round(self.df['Quality of Sleep'].mean(), 1),
            'total_users': len(self.df)
        }

    def get_activity_quality_bins(self):
        """Returns average sleep quality grouped by Activity Level (Low/Med/High)."""
        df = self.df.copy()
        # Binning: Low < 45, Med 45-75, High > 75
        bins = [0, 45, 75, 100]
        labels = ['Sedentary', 'Active', 'Athlete']
        df['Activity Group'] = pd.cut(df['Physical Activity Level'], bins=bins, labels=labels)
        return df.groupby('Activity Group')['Quality of Sleep'].mean()

    def get_disorder_counts(self):
        """Returns counts of Sleep Disorders by Gender."""
        return self.df.groupby(['Gender', 'Sleep Disorder']).size().unstack(fill_value=0)

    def get_stress_sleep_distribution(self):
        """Returns data for boxplot: Sleep Durations grouped by Stress Level (Low/Med/High)."""
        df = self.df.copy()
        # Binning Stress: Low (1-4), Med (5-6), High (7-10)
        bins = [0, 4, 6, 10]
        labels = ['Low Stress', 'Med Stress', 'High Stress']
        df['Stress Group'] = pd.cut(df['Stress Level'], bins=bins, labels=labels)
        
        # Return a dictionary of lists for boxplotting
        data = {}
        for group in labels:
            data[group] = df[df['Stress Group'] == group]['Sleep Duration'].tolist()
        return data

    def get_bmi_disorder_data(self):
        """Returns counts of Sleep Disorders grouped by BMI Category."""
        # Normalize 'Normal Weight' to 'Normal' if present
        df = self.df.copy()
        df['BMI Category'] = df['BMI Category'].replace('Normal Weight', 'Normal')
        return df.groupby(['BMI Category', 'Sleep Disorder']).size().unstack(fill_value=0)

    def get_age_sleep_data(self):
        """Returns Age and Sleep Duration for scatter plot."""
        return self.df[['Age', 'Sleep Duration']]

    def get_gender_stress_data(self):
        """Returns average Stress Level by Gender."""
        return self.df.groupby('Gender')['Stress Level'].mean()

    def get_occupation_sleep_stats(self):
        """Returns average sleep duration and quality by occupation."""
        return self.df.groupby('Occupation')[['Sleep Duration', 'Quality of Sleep']].mean().sort_values('Sleep Duration')

    def get_sleep_vs_stress(self):
        """Returns data for plotting Sleep Duration vs Stress Level."""
        return self.df[['Sleep Duration', 'Stress Level', 'Quality of Sleep']]

    def get_bmi_sleep_stats(self):
        """Returns average sleep quality by BMI Category."""
        return self.df.groupby('BMI Category')['Quality of Sleep'].mean().sort_values()

    def get_age_sleep_trend(self):
        """Returns Age vs Sleep Duration data."""
        return self.df[['Age', 'Sleep Duration']]

    def get_gender_sleep_stats(self):
        """Returns average sleep duration by Gender."""
        return self.df.groupby('Gender')['Sleep Duration'].mean()

    def calculate_sleep_score(self, profile):
        """Calculates a 0-100 health score."""
        score = 80 # Base score
        
        # Sleep Duration (Ideal: 7-9 hours)
        sleep = profile['sleep_duration']
        if 7 <= sleep <= 9: score += 10
        elif sleep < 6: score -= 15
        elif sleep < 7: score -= 5
        
        # Stress (Ideal: < 5)
        stress = profile['stress_level']
        if stress <= 4: score += 10
        elif stress >= 7: score -= 15
        elif stress >= 5: score -= 5

        # Steps (Ideal: > 8000)
        steps = profile['daily_steps']
        if steps > 8000: score += 10
        elif steps < 4000: score -= 10
        
        # BMI Penalty
        if profile['bmi_category'] == "Obese": score -= 10
        elif profile['bmi_category'] == "Overweight": score -= 5
        
        return max(0, min(100, score))

    def find_sleep_persona(self, profile):
        """Finds the occupation that matches the user's sleep/stress usage."""
        # Calculate euclidean distance or simple difference to find closest match
        df_means = self.df.groupby('Occupation')[['Sleep Duration', 'Stress Level']].mean()
        
        min_dist = float('inf')
        persona = "Sıradan Vatandaş"
        
        for occupation, row in df_means.iterrows():
            dist = abs(profile['sleep_duration'] - row['Sleep Duration']) + \
                   abs(profile['stress_level'] - row['Stress Level']) * 0.5 # Weight stress less
            if dist < min_dist:
                min_dist = dist
                persona = occupation
                
        return persona

    def get_detailed_report(self, user_profile):
        """
        Returns a structured report with score, persona, and action plan.
        """
        score = self.calculate_sleep_score(user_profile)
        persona = self.find_sleep_persona(user_profile)
        
        occupation = user_profile.get('occupation', 'Other')
        avg_sleep_occ = self.df[self.df['Occupation'] == occupation]['Sleep Duration'].mean() if occupation != 'Other' else self.df['Sleep Duration'].mean()
        
        immediate_actions = []
        long_term_goals = []
        
        # Logic for actions
        if user_profile['sleep_duration'] < 7:
            immediate_actions.append("Yatmadan 30 dk önce telefon alarmı kurun.")
            long_term_goals.append("7.5 saati bulana kadar her hafta uyku saatinizi 15 dk geri çekin.")
        
        if user_profile['stress_level'] > 5:
            immediate_actions.append("Bunalmış hissettiğinizde 4-7-8 nefes tekniğini deneyin.")
            long_term_goals.append("Günlük 10 dk meditasyon veya yoga yapın.")
            
        if user_profile['daily_steps'] < 5000:
            immediate_actions.append("Öğle molasında 10 dakikalık bir yürüyüş yapın.")
            long_term_goals.append("Günlük ortalama 7.000 adımı hedefleyin.")
            
        if not immediate_actions:
            immediate_actions.append("Alışkanlıklarınız harika! Rutininizi koruyun.")
            
        return {
            'score': score,
            'persona': persona,
            'comparison': f"Siz {user_profile['sleep_duration']} saat uyuyorsunuz, {occupation} ortalaması ise {avg_sleep_occ:.1f} saat.",
            'immediate_actions': immediate_actions,
            'long_term_goals': long_term_goals
        }

    def get_occupations(self):
        return sorted(self.df['Occupation'].unique().tolist())

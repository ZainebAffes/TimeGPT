from nicegui import ui
from timegpt_medicaments import MedicamentPredictor
import asyncio
import plotly.graph_objects as go
import pandas as pd
import traceback

class PharmaPredictUI:    
    def __init__(self):
        self.predictor = MedicamentPredictor()
        self.selected_medicament = None
        self.medicaments_list = []
        
        # Éléments UI
        self.chart_container = None
        self.results_container = None
        self.medicament_select = None
        self.selected_info = None
        self.status_chip = None
        self.horizon_slider = None
        self.freq_select = None
        self.predict_button = None
        self.auto_predict = True  # Prédiction automatique
        self.dark_mode = False  # Pour toggle sombre/clair
    
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        self._setup_theme()
        self.setup_header()
        self.setup_main_layout()
        
        # Initialisation
        ui.timer(0.3, self.auto_initialize, once=True)
    
    def _setup_theme(self):
        ui.add_head_html('''
        <style>
        :root {
            --medical-primary: #1976d2;
            --medical-secondary: #2196f3;
            --medical-accent: #4caf50;
            --medical-warning: #ff9800;
            --medical-error: #f44336;
            --medical-surface: #ffffff;
            --medical-background: #f8fafc;
            --medical-on-surface: #1a1a1a;
            --medical-border: #e2e8f0;
            --medical-hover: #f1f5f9;
        }
        
        [data-theme="dark"] {
            --medical-surface: #1e1e1e;
            --medical-background: #121212;
            --medical-on-surface: #ffffff;
            --medical-border: #333333;
            --medical-hover: #2a2a2a;
        }
        
        body {
            background: var(--medical-background);
            font-family: 'Inter', 'Segoe UI', sans-serif;
            color: var(--medical-on-surface);
            line-height: 1.6;
            transition: background 0.3s ease;
        }
        
        /* Header */
        .medical-header {
            backdrop-filter: blur(20px);
            box-shadow: 0 4px 30px rgba(2, 132, 199, 0.15);
            border-bottom: 1px solid rgba(255, 255, 255, 0.2);
            top: 0;
            z-index: 100;
        }
        
        .header-logo {
            width: 100px;
            height: 100px;
            object-fit: cover;
        }
        
        /* Container principal */
        .main-container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 32px;
            min-height: calc(100vh - 80px);
        }
        
        /* Liste déroulante moderne */
        .select-container {
            background: var(--medical-surface);
            border: 1px solid var(--medical-border);
            border-radius: 16px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
            transition: all 0.3s ease;
            padding: 24px;
        }
        
        .select-container:focus-within {
            border-color: var(--medical-primary);
            box-shadow: 0 4px 20px rgba(25, 118, 210, 0.15);
        }
        
        /* Panel de prédiction */
        .prediction-panel {
            background: var(--medical-surface);
            border: 1px solid var(--medical-border);
            border-radius: 20px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
            margin-top: 32px;
            transition: all 0.3s ease;
        }
        
        .prediction-panel:hover {
            box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1);
        }
        
        /* Boutons modernes */
        .btn-primary {
            background: linear-gradient(135deg, var(--medical-primary) 0%, var(--medical-secondary) 100%);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 12px 24px;
            font-weight: 600;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.025em;
            box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(25, 118, 210, 0.4);
        }
        
        .btn-outline {
            background: transparent;
            color: var(--medical-primary);
            border: 2px solid var(--medical-primary);
            border-radius: 12px;
            padding: 10px 20px;
            font-weight: 600;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .btn-outline:hover {
            background: var(--medical-primary);
            color: white;
        }
        
        /* Bouton moderne style Image 1 */
        .btn-modern-primary {
            background: #3b82f6;
            color: white;
            border: none;
            border-radius: 12px;
            padding: 12px 24px;
            font-weight: 600;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.2s ease;
            box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
        }
        
        .btn-modern-primary:hover {
            background: #2563eb;
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
        }
        
        /* Section titles */
        .section-title {
            font-size: 24px;
            font-weight: 700;
            color: var(--medical-on-surface);
            margin: 32px 0 16px 0;
            position: relative;
            padding-left: 16px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .section-title::before {
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            width: 4px;
            height: 100%;
            background: var(--medical-primary);
            border-radius: 2px;
        }
        
        /* Loading states */
        .loading {
            opacity: 0.6;
            pointer-events: none;
            position: relative;
        }
        
        .loading::after {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            width: 20px;
            height: 20px;
            margin: -10px 0 0 -10px;
            border: 2px solid var(--medical-border);
            border-top: 2px solid var(--medical-primary);
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Improved result cards */
        .result-card {
            background: linear-gradient(145deg, var(--medical-surface) 0%, var(--medical-hover) 100%);
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.05);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .result-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
        }

        .stat-icon {
            background: rgba(25, 118, 210, 0.08);
            border-radius: 50%;
            padding: 12px;
            transition: background 0.3s ease;
        }

        /* Animation d'apparition */
        .fade-in {
            animation: fadeIn 0.6s ease-out;
        }

        @keyframes fadeIn {
            0% { opacity: 0; transform: translateY(20px); }
            100% { opacity: 1; transform: translateY(0); }
        }

        /* Insights narratifs */
        .insights-card {
            background: var(--medical-hover);
            border-left: 4px solid var(--medical-accent);
            padding: 16px;
            border-radius: 8px;
            margin-top: 16px;
            font-style: italic;
            color: var(--medical-on-surface);
        }

        /* Responsive */
        @media (max-width: 768px) {
            .main-container { padding: 16px; }
            .section-title { font-size: 20px; }
            .result-card { padding: 16px; }
            .grid { grid-template-columns: 1fr !important; }
        }
        </style>
        ''')
    
    def setup_header(self):
        with ui.header().classes('medical-header'):
            with ui.row().classes('w-full items-center justify-between px-8 py-4'):
                with ui.row().classes('items-center gap-4'):
                    ui.image('https://cdn3d.iconscout.com/3d/premium/thumb/medicament-13751114-11221786.png').classes('header-logo')
                    with ui.column().classes('gap-1'):
                        ui.label('PharmaPredict').classes('text-3xl font-bold text-white tracking-tight')
                        ui.label('Prédictions Pharmaceutiques ').classes('text-blue-100 opacity-90 text-sm font-medium')
                
                # Indicateurs de statut et toggle sombre
                with ui.row().classes('items-center gap-4'):
                    self.status_chip = ui.chip('Chargement...', icon='dataset').classes('bg-white bg-opacity-20 text-black border border-white border-opacity-30')
                    ui.switch('Mode Sombre', value=self.dark_mode, on_change=self.toggle_dark_mode).classes('text-white')
    
    def toggle_dark_mode(self, e):
        self.dark_mode = e.value
        ui.context.client.set_theme('dark' if self.dark_mode else 'light')
    
    def setup_main_layout(self):
        with ui.column().classes('main-container'):
            
            # Sélection de médicament avec liste déroulante
            with ui.card().classes('select-container fade-in'):
                with ui.column().classes('w-full gap-4'):
                    with ui.row().classes('items-center gap-2'):
                        ui.icon('search', size='md').classes('text-blue-600').props('aria-label="Recherche médicament"')
                        ui.label('Sélection du Médicament').classes('text-2xl font-bold text-slate-800')
                    ui.label('Choisissez un médicament pour analyser et prédire').classes('text-slate-600')
                    
                    with ui.row().classes('w-full items-end gap-6'):
                        with ui.column().classes('flex-1'):
                            self.medicament_select = ui.select(
                                label='Médicament',
                                options={},
                                with_input=True,
                                on_change=self.on_medicament_selected
                            ).classes('w-full').props('outlined use-input fill-input hide-selected input-debounce="300" aria-label="Sélectionner un médicament"')
                        
                        ui.button('Analyser', icon='analytics', on_click=self.analyze_selected).classes('btn-primary').props('aria-label="Analyser le médicament"')
            
            # Configuration de prédiction
            self.prediction_config = ui.column().classes('w-full')
            
            # Informations de sélection
            self.selected_info = ui.column().classes('w-full')
            
            # Résultats et graphiques
            self.results_container = ui.column().classes('w-full')
            self.chart_container = ui.column().classes('w-full')
    
    def on_medicament_selected(self, e):
        if not e.value:
            return
            
        self.selected_medicament = e.value
        print(f"Médicament sélectionné : {self.selected_medicament}")
        
        if self.auto_predict:
            ui.timer(0.5, self.auto_analyze_and_predict, once=True)
        else:
            self.show_selection_info()
            self.show_prediction_config()
    
    async def auto_analyze_and_predict(self):
        if not self.selected_medicament:
            return
            
        print(f"Auto-analyse pour {self.selected_medicament}")
        self.show_selection_info()
        self.show_prediction_config()
        
        await self.generate_prediction_auto()
    
    def analyze_selected(self):
        if not self.selected_medicament:
            ui.notify('Veuillez sélectionner un médicament', type='warning')
            return
        
        self.show_selection_info()
        self.show_prediction_config()
        ui.notify(f'Analyse de {self.selected_medicament} affichée', type='positive')
    
    def show_selection_info(self):
        print("Étape : Affichage des informations du médicament...")
        if not self.selected_medicament:
            return
        
        self.selected_info.clear()
        try:
            info = self.predictor.get_medicament_info(self.selected_medicament)
        except Exception as e:
            print(f"Erreur get_medicament_info : {e}")
            ui.notify(f"Erreur lors de la récupération des infos : {e}", type="negative")
            return
        
        with self.selected_info:
            with ui.card().classes('w-full bg-white shadow-lg rounded-2xl border-0 mb-6 p-6'):
                with ui.row().classes('w-full items-center justify-between'):
                    with ui.column().classes('flex-1'):
                        with ui.row().classes('items-center gap-3 mb-2'):
                            ui.icon('science', size='lg').classes('text-blue-600')
                            ui.label(f'Médicament {self.selected_medicament}').classes('text-2xl font-bold text-slate-800')
                        ui.label('Prêt pour l\'analyse prédictive').classes('text-blue-600 text-sm font-medium')
                    
                    ui.button('CHANGER', icon='swap_horiz', on_click=self.reset_selection).classes('btn-modern-primary')

                with ui.row().classes('w-full gap-4 mt-6'):
                    # Observations
                    self.create_modern_stat(
                        value=str(info['nb_observations']),
                        title='Observations',
                        subtitle='points de données collectés',
                        icon='assessment',
                        color='white'
                    )
                    
                    # Valeur Moyenne
                    self.create_modern_stat(
                        value=f"{info['valeur_moyenne']:.2f}",
                        title='Valeur Moyenne',
                        subtitle='moyenne historique',
                        icon='show_chart',
                        color='white'
                    )
                    
                    # Amplitude
                    range_val = info['valeur_max'] - info['valeur_min']
                    self.create_modern_stat(
                        value=f"{range_val:.1f}",
                        title='Amplitude',
                        subtitle='variation totale',
                        icon='height',
                        color='white'
                    )
                    
                    # Période
                    duration = (info['date_fin'] - info['date_debut']).days
                    self.create_modern_stat(
                        value=f"{duration} jours",
                        title='Période',
                        subtitle='durée de collecte',
                        icon='calendar_today',
                        color='white'
                    )

    def create_modern_stat(self, value, title, subtitle, icon, color):
    
        color_classes = {
            'blue': {'bg': 'bg-blue-50', 'text': 'text-blue-600', 'value': 'text-blue-700', 'icon': 'text-blue-500'},
            'green': {'bg': 'bg-green-50', 'text': 'text-green-600', 'value': 'text-green-700', 'icon': 'text-green-500'},
            'orange': {'bg': 'bg-orange-50', 'text': 'text-orange-600', 'value': 'text-orange-700', 'icon': 'text-orange-500'},
            'purple': {'bg': 'bg-purple-50', 'text': 'text-purple-600', 'value': 'text-purple-700', 'icon': 'text-purple-500'}
        }
        
        colors = color_classes.get(color, color_classes['blue'])
        
        with ui.column().classes(f'flex-1 p-6 {colors["bg"]} rounded-2xl border border-slate-100 hover:shadow-md transition-all duration-200'):
            # Icône en haut
            with ui.row().classes('w-full justify-center mb-4'):
                with ui.element('div').classes(f'p-3 bg-white rounded-xl shadow-sm'):
                    ui.icon(icon, size='lg').classes(colors['icon'])
            
            # Valeur principale 
            ui.label(value).classes(f'text-3xl font-bold {colors["value"]} text-center w-full mb-2')
            
            # Titre
            ui.label(title).classes(f'text-sm font-semibold {colors["text"]} text-center w-full mb-1')
            
            # Sous-titr descriptif
            ui.label(subtitle).classes('text-xs text-slate-500 text-center w-full leading-relaxed')
    
    def create_detailed_stat(self, title, value, icon, color, description):
        with ui.column().classes('items-center p-6 bg-slate-50 rounded-xl border border-slate-200 result-card fade-in'):
            with ui.element('div').classes('stat-icon'):
                ui.icon(icon, size='xl').classes(f'text-{color}-600').props(f'aria-label="{title}"')
            ui.label(str(value)).classes(f'text-2xl font-bold text-{color}-700 mb-2')
            ui.label(title).classes('text-sm font-semibold text-slate-700 mb-1')
            ui.label(description).classes('text-xs text-slate-500 text-center')
    
    def show_prediction_config(self):
        print("Étape : Affichage de la configuration de prédiction...")
        self.prediction_config.clear()
        
        with self.prediction_config:
            with ui.row().classes('items-center gap-2 mb-4'):
                ui.icon('settings', size='md').classes('text-blue-600').props('aria-label="Configuration prédiction"')
                ui.label('Configuration de la Prédiction').classes('section-title')
            
            with ui.card().classes('prediction-panel fade-in'):
                with ui.card_section().classes('p-8'):
                    with ui.row().classes('w-full items-end gap-8'):
                        with ui.column().classes('flex-1'):
                            ui.label('Horizon de Prédiction').classes('text-lg font-semibold text-slate-700 mb-4').props('aria-label="Horizon de prédiction"')
                            self.horizon_slider = ui.slider(min=1, max=30, value=7, step=1).classes('w-full').tooltip('Nombre de jours à prédire')
                            ui.label('jours').classes('text-sm text-slate-500 mt-2')
                        with ui.column().classes('flex-1'):
                            ui.label('Fréquence d\'Échantillonnage').classes('text-lg font-semibold text-slate-700 mb-4').props('aria-label="Fréquence d\'échantillonnage"')
                            self.freq_select = ui.select(
                                options={'D': 'Quotidien', 'W': 'Hebdomadaire', 'M': 'Mensuel'},
                                value='D'
                            ).classes('w-full').props('outlined').tooltip('Fréquence des données')
                        with ui.column().classes('items-center'):
                            self.predict_button = ui.button(
                                'GÉNÉRER PRÉDICTION',
                                icon='auto_graph',
                                on_click=self.generate_prediction
                            ).classes('btn-primary text-lg px-12 py-4').props('aria-label="Générer prédiction"')
    
    async def generate_prediction(self):
        print("Étape : Génération de la prédiction...")
        if not self.selected_medicament:
            ui.notify('Veuillez sélectionner un médicament', type='warning')
            return
        
        self.predict_button.props('loading')
        ui.notify('Génération de la prédiction en cours...', type='info', icon='hourglass_empty')
        
        try:
            horizon = int(self.horizon_slider.value or 7)
            freq = self.freq_select.value or 'D'
            
            await asyncio.sleep(0.1)  
            success, results = self.predictor.generate_forecast(
                self.selected_medicament, horizon=horizon, freq=freq
            )
            
            if success:
                results = self.remove_last_historical_value(results)
                self.display_prediction_results(results)
                ui.notify('Prédiction générée avec succès!', type='positive', icon='check_circle')
            else:
                error_msg = results.get("error", "Erreur inconnue")
                ui.notify(f'Erreur: {error_msg}', type='negative', icon='error')
        
        except Exception as e:
            print(f"Erreur generate_prediction : {e}")
            ui.notify(f'Erreur technique: {str(e)}', type='negative', icon='bug_report')
        
        finally:
            self.predict_button.props(remove='loading')
    
    async def generate_prediction_auto(self):
        if not self.selected_medicament:
            return
            
        try:
            success, results = self.predictor.generate_forecast(
                self.selected_medicament, horizon=7, freq='D'
            )
            
            if success:
                results = self.remove_last_historical_value(results)
                self.display_prediction_results(results)
            else:
                print(f"Erreur auto-prédiction: {results.get('error', 'Inconnue')}")
                
        except Exception as e:
            print(f"Erreur generate_prediction_auto: {e}")
    
    def remove_last_historical_value(self, results):
        if 'historical_data' in results and len(results['historical_data']) > 1:
            results['historical_data'] = results['historical_data'][:-1]
            print(f"Dernière valeur historique supprimée. Nouvelles données: {len(results['historical_data'])} points")
        else:
            print("Données historiques trop courtes, aucune suppression effectuée.")
        return results
    
    def display_prediction_results(self, results):
        print("Étape : Affichage des résultats de prédiction...")
        self.results_container.clear()
        self.chart_container.clear()
        
        summary = results['forecast_summary']
        
        with self.results_container:
            with ui.row().classes('items-center gap-2 mb-6'):
                ui.icon('insights', size='md').classes('text-green-600')
                ui.label('Résultats de la Prédiction').classes('text-2xl font-bold text-gray-900')
            
            with ui.card().classes('bg-white rounded-xl shadow-md p-6'):
                with ui.column().classes('gap-4'):
                    with ui.row().classes('justify-between items-center'):
                        ui.label(f'Valeur Prédite: {summary["forecast_mean"]:.2f}').classes('text-xl font-medium text-gray-700')
                        ui.label(f'Plage: {summary["forecast_min"]:.1f} - {summary["forecast_max"]:.1f}').classes('text-xl font-medium text-gray-700')
                    self.create_trend_analysis(results)
        
        self.create_chart_continuous(results)
    
    def create_narrative_insights(self, results):
        """Ajoute un résumé narratif pour data storytelling"""
        summary = results['forecast_summary']
        historical = results['historical_data']
        
        if not historical:
            return
        
        hist_mean = sum(item['y'] for item in historical) / len(historical)
        trend = ((summary["forecast_mean"] / hist_mean) - 1) * 100 if hist_mean > 0 else 0
        
        trend_text = "stable" if abs(trend) < 3 else "haussière" if trend > 3 else "baissière"
        narrative = f"Basé sur {len(historical)} observations historiques, les valeurs devraient rester {trend_text} avec une moyenne prédite de {summary['forecast_mean']:.2f}. Surveillez la plage {summary['forecast_min']:.1f}-{summary['forecast_max']:.1f} pour les variations potentielles."
        
        with ui.element('div').classes('insights-card fade-in'):
            ui.label(narrative).classes('text-slate-600 text-sm')
    
    def create_trend_analysis(self, results):
        summary = results['forecast_summary']
        historical = results['historical_data']
        
        if not historical:
            return
            
        hist_mean = sum(item['y'] for item in historical) / len(historical)
        trend = ((summary["forecast_mean"] / hist_mean) - 1) * 100 if hist_mean > 0 else 0
        
        with ui.row().classes('w-full items-center gap-6 p-6 bg-slate-50 rounded-xl border border-slate-200 mt-6 fade-in'):
            if abs(trend) < 3:
                icon_name, icon_color, trend_text, trend_color = 'trending_flat', 'text-slate-600', 'Tendance Stable', 'text-slate-700'
                trend_desc = f'Variation négligeable ({trend:+.1f}%)'
            elif trend > 3:
                icon_name, icon_color, trend_text, trend_color = 'trending_up', 'text-green-600', 'Tendance Haussière', 'text-green-700'
                trend_desc = f'Augmentation prévue de {trend:.1f}%'
            else:
                icon_name, icon_color, trend_text, trend_color = 'trending_down', 'text-red-600', 'Tendance Baissière', 'text-red-700'
                trend_desc = f'Diminution prévue de {abs(trend):.1f}%'
            
            ui.icon(icon_name, size='2xl').classes(f'{icon_color} mr-4').props('aria-label="Tendance"')
            with ui.column():
                ui.label(trend_text).classes(f'text-xl font-bold {trend_color}')
                ui.label(trend_desc).classes('text-sm text-slate-600')
    
    def create_chart_continuous(self, results):
        print("Étape : Création du graphique ...")
        self.chart_container.clear()
        
        try:
            historical = pd.DataFrame(results.get('historical_data', []))
            forecast = pd.DataFrame(results.get('forecast_data', []))
            
            if historical.empty or forecast.empty:
                print("Erreur : Données historiques ou de prédiction vides")
                ui.notify("Erreur : Données insuffisantes pour créer le graphique", type='negative')
                return
            
            historical['ds'] = pd.to_datetime(historical['ds'], errors='coerce').dt.strftime('%Y-%m-%d')
            forecast['ds'] = pd.to_datetime(forecast['ds'], errors='coerce').dt.strftime('%Y-%m-%d')
            historical['y'] = pd.to_numeric(historical['y'], errors='coerce')
            forecast['TimeGPT'] = pd.to_numeric(forecast['TimeGPT'], errors='coerce')
            
            historical = historical.dropna()
            forecast = forecast.dropna()
            
            print(f"Données historiques: {len(historical)} points")
            print(f"Données de prédiction: {len(forecast)} points")
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=historical['ds'],
                y=historical['y'],
                mode='lines+markers',
                name='Données Historiques',
                line=dict(color='#1976d2', width=3),
                marker=dict(size=6, color='#1976d2'),
                hovertemplate='<b>Date:</b> %{x}<br><b>Valeur:</b> %{y:.2f}<extra></extra>'
            ))
            
            if 'TimeGPT' in forecast.columns and len(historical) > 0:
                last_historical_date = historical['ds'].iloc[-1]
                last_historical_value = historical['y'].iloc[-1]
                
                connection_dates = [last_historical_date] + forecast['ds'].tolist()
                connection_values = [last_historical_value] + forecast['TimeGPT'].tolist()
                
                fig.add_trace(go.Scatter(
                    x=connection_dates,
                    y=connection_values,
                    mode='lines+markers',
                    name='Prédictions TimeGPT',
                    line=dict(color='#4caf50', width=3),
                    marker=dict(size=8, symbol='diamond', color='#4caf50'),
                    hovertemplate='<b>Date:</b> %{x}<br><b>Prédiction:</b> %{y:.2f}<extra></extra>'
                ))
                
                if 'TimeGPT-lo-90' in forecast.columns and 'TimeGPT-hi-90' in forecast.columns:
                    connection_lo = [last_historical_value] + forecast['TimeGPT-lo-90'].tolist()
                    connection_hi = [last_historical_value] + forecast['TimeGPT-hi-90'].tolist()
                    
                    fig.add_trace(go.Scatter(
                        x=connection_dates + connection_dates[::-1],
                        y=connection_hi + connection_lo[::-1],
                        fill='toself',
                        fillcolor='rgba(76, 175, 80, 0.2)',
                        line=dict(color='rgba(255,255,255,0)'),
                        name='Intervalle de Confiance 90%',
                        hoverinfo="skip",
                        showlegend=True
                    ))
            
            fig.update_layout(
                title={
                    'text': f'Analyse Prédictive - {self.selected_medicament}',
                    'x': 0.5,
                    'xanchor': 'center',
                    'font': {'size': 24, 'family': 'Inter'}
                },
                xaxis={
                    'title': 'Période',
                    'title_font': {'size': 14, 'family': 'Inter'},
                    'gridcolor': '#f1f5f9',
                    'linecolor': '#e2e8f0'
                },
                yaxis={
                    'title': 'Valeurs',
                    'title_font': {'size': 14, 'family': 'Inter'},
                    'gridcolor': '#f1f5f9',
                    'linecolor': '#e2e8f0'
                },
                width=1000,
                height=600,
                template='plotly_white',
                showlegend=True,
                legend={
                    'orientation': "h",'yanchor': "bottom",'y': 1.02,
                    'xanchor': "center",'x': 0.5,'font': {'family': 'Inter'}
                },
                hovermode='x unified',
                plot_bgcolor='white',
                paper_bgcolor='white'
            )
            
            with self.chart_container:
                with ui.row().classes('items-center gap-2 mb-4'):
                    ui.icon('show_chart', size='md').classes('text-purple-600').props('aria-label="Visualisation prédictions"')
                    ui.label('Visualisation des Prédictions').classes('section-title')
                with ui.card().classes('prediction-panel fade-in'):
                    with ui.card_section().classes('p-6'):
                        ui.plotly(fig).classes('w-full')
                        with ui.row().classes('w-full justify-center gap-8 mt-4 text-sm text-slate-600'):
                            with ui.row().classes('items-center gap-2'):
                                ui.element('div').style('width: 20px; height: 3px; background: #1976d2;')
                                ui.label('Données historiques').props('aria-label="Légende données historiques"')
                            with ui.row().classes('items-center gap-2'):
                                ui.element('div').style('width: 20px; height: 3px; background: #4caf50;')
                                ui.label('Prédictions continues').props('aria-label="Légende prédictions"')
                            with ui.row().classes('items-center gap-2'):
                                ui.element('div').style('width: 20px; height: 10px; background: rgba(76, 175, 80, 0.2); border: 1px solid #4caf50;')
                                ui.label('Intervalle de confiance').props('aria-label="Légende intervalle de confiance"')
        
        except Exception as e:
            print(f"Erreur create_chart_continuous : {e}")
            traceback.print_exc()
            ui.notify(f'Erreur lors de la création du graphique: {str(e)}', type='negative')
            with self.chart_container:
                ui.label('Erreur de visualisation').classes('text-center text-red-500 p-8')
    
    def reset_selection(self):
        print("Étape : Réinitialisation de la sélection...")
        self.selected_medicament = None
        self.medicament_select.value = None
        self.selected_info.clear()
        self.prediction_config.clear()
        self.results_container.clear()
        self.chart_container.clear()
        ui.notify('Sélection réinitialisée', type='info')
    
    async def update_medicament_options(self):
        print("Étape : Mise à jour des options de médicaments...")
        try:
            medicaments = self.predictor.get_available_medicaments()
            self.medicaments_list = medicaments
            print(f"Nombre de médicaments trouvés : {len(medicaments)}")
            
            if not medicaments:
                print("Aucun médicament disponible")
                ui.notify('Aucun médicament disponible', type='warning')
                return
            
            options = {}
            for i, med in enumerate(sorted(medicaments, key=lambda x: x['id'])):
                display_text = f"{med['id']} ({med['nb_observations']} obs, μ={med['valeur_moyenne']:.1f})"
                options[med['id']] = display_text
                if i < 5:
                    print(f"Médicament {i+1}: {med['id']} - {med['nb_observations']} obs")
            
            print(f"Dictionnaire options créé avec {len(options)} entrées")
            
            if not self.medicament_select:
                print("ERREUR: medicament_select est None!")
                return
                
            print("Mise à jour des options de la liste déroulante...")
            self.medicament_select.options.clear()
            self.medicament_select.options.update(options)
            
            self.medicament_select.set_options(options)
            
            await asyncio.sleep(0.1)
            self.medicament_select.update()
            
            print(f"Options finales : {len(self.medicament_select.options)} éléments")
            print(f"Exemple d'options : {list(options.keys())[:3]}")
            
            if self.status_chip:
                self.status_chip.text = f'{len(medicaments)} médicaments'
            
            ui.notify(f'{len(medicaments)} médicaments chargés avec succès!', type='positive')
            
        except Exception as e:
            print(f"Erreur update_medicament_options : {e}")
            traceback.print_exc()
            ui.notify(f'Erreur lors du chargement des médicaments: {str(e)}', type='negative')
    
    async def auto_initialize(self):
        """Initialisation automatique de l'interface au démarrage"""
        print("Initialisation automatique de l'interface...")
        ui.notify('Initialisation de PharmaPredict...', type='info', icon='rocket_launch')
        
        try:
            ui.notify('Connexion à TimeGPT...', type='info', icon='cloud')
            success = self.predictor.initialize_timegpt()
            if not success:                                               
                print("Échec de connexion à TimeGPT")
                ui.notify('Échec de connexion à TimeGPT', type='negative', icon='cloud_off')
                return
            
            ui.notify('Chargement des données pharmaceutiques...', type='info', icon='download')
            success, message = self.predictor.load_and_prepare_data()
            if success:
                await self.update_medicament_options()
                ui.notify('PharmaPredict est prêt!', type='positive', icon='check_circle', timeout=3000)
            else:
                print(f"Erreur chargement des données : {message}")
                ui.notify(f'Erreur de chargement: {message}', type='negative', icon='error')
        
        except Exception as e:
            print(f"Erreur auto_initialize : {e}")
            ui.notify(f'Erreur d\'initialisation: {str(e)}', type='negative', icon='error')

def main():
    print("Étape : Lancement de l'application...")
    ui.page_title = 'PharmaPredict - Plateforme de Prédiction Pharmaceutique'
    app_ui = PharmaPredictUI()
    app_ui.setup_ui()
    ui.run(
        title='PharmaPredict',
        port=8081, 
        host='0.0.0.0',
        show=True,
        favicon='💊',
        dark=False,
        reload=False
    )

if __name__ in {"__main__", "__mp_main__"}:
    main()
import pandas as pd
from nixtla import NixtlaClient
import os
import logging
from typing import Tuple, List, Optional

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MedicamentPredictor:    
    def __init__(self, api_key: Optional[str] = None):
        """Initialise le prédicteur de médicaments"""
        self.api_key = api_key or os.getenv("TIME_GPT_TOKEN") or "nixak-ojfhDMzoCFvGk70ZwyuqDHJTucLgy4WcrtPDPnHXbx43Ie8hGxDUHPp149ipbETEAThkDmHUSYxQRsca"
        self.timegpt = None
        self.df = None
        self.valid_ids = []
        
    def initialize_timegpt(self) -> bool:
        try:
            logger.info("Initialisation de TimeGPT...")
            self.timegpt = NixtlaClient(api_key=self.api_key)
            logger.info("TimeGPT initialisé avec succès")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de TimeGPT: {e}")
            return False
    
    def load_and_prepare_data(self, file_path: str = "AVC.csv") -> Tuple[bool, str]:
        try:
            logger.info(f"Chargement des données depuis {file_path}...")
            
            # Vérifier l'existence du fichier
            if not os.path.exists(file_path):
                return False, f"Le fichier {file_path} n'existe pas dans {os.getcwd()}"
            
            # Charger les données
            df = pd.read_csv(file_path, sep=";", header=None)
            logger.info(f"Fichier chargé: {df.shape[0]} lignes, {df.shape[1]} colonnes")
            
            # Vérifier les colonnes nécessaires
            if len(df.columns) < 14:
                return False, f"Le fichier CSV a {len(df.columns)} colonnes, mais 14 sont nécessaires"
            
            df = df.iloc[:, [13, 3, 7]].copy()  
            df.columns = ["id", "ds", "y"]
            
            # Nettoyer les données
            original_size = len(df)
            df["ds"] = pd.to_datetime(df["ds"], errors="coerce")
            df["y"] = pd.to_numeric(df["y"], errors="coerce")
            df = df.dropna()
            
            # Identifier les IDs valides (avec au moins 5 points temporels)
            id_counts = df.groupby("id")["ds"].nunique()
            self.valid_ids = id_counts[id_counts >= 5].index.tolist()
            
            if not self.valid_ids:
                return False, "Aucun médicament avec suffisamment de données historiques"
            
            self.df = df
            logger.info(f" {len(self.valid_ids)} médicaments valides identifiés")
            return True, f"Données chargées avec succès: {len(self.valid_ids)} médicaments"
            
        except Exception as e:
            logger.error(f" Erreur lors du chargement: {e}")
            return False, str(e)
    
    def get_medicament_info(self, medicament_id: str) -> dict:
        if self.df is None or medicament_id not in self.valid_ids:
            return {}
        
        med_data = self.df[self.df["id"] == medicament_id]
        return {
            "id": medicament_id,
            "nb_observations": len(med_data),
            "date_debut": med_data["ds"].min(),
            "date_fin": med_data["ds"].max(),
            "valeur_moyenne": med_data["y"].mean(),
            "valeur_max": med_data["y"].max(),
            "valeur_min": med_data["y"].min()
        }
    
    def generate_forecast(self, medicament_id: str, horizon: int = 7, freq: str = "D") -> Tuple[bool, dict]:
        """
        Génère une prévision pour un médicament spécifique
        
        Args:
            medicament_id: ID du médicament
            horizon: Nombre de périodes à prévoir
            freq: Fréquence (D=jour, W=semaine, M=mois)
        
        Returns:
            Tuple[bool, dict]: (succès, résultats)
        """
        try:
            if not self.timegpt:
                return False, {"error": "TimeGPT non initialisé"}
            
            if medicament_id not in self.valid_ids:
                return False, {"error": f"Médicament {medicament_id} non valide"}
            
            logger.info(f"Génération des prévisions pour {medicament_id}...")
            
            # Préparer les données temporelles
            ts_df = self.df[self.df["id"] == medicament_id].copy()
            ts_df = ts_df.sort_values("ds").drop_duplicates(subset=["ds"])
            
            # Resampling si nécessaire
            ts_df = ts_df.set_index("ds").resample(freq).agg({"y": "sum"}).reset_index()
            ts_df["id"] = medicament_id
            
            logger.info(f"Données historiques préparées: {len(ts_df)} points")
            
            # Générer les prévisions
            forecast_df = self.timegpt.forecast(
                df=ts_df, 
                h=horizon, 
                time_col="ds", 
                target_col="y", 
                id_col="id"
            )
            
            # Préparer les résultats
            results = {
                "historical_data": ts_df.to_dict('records'),
                "forecast_data": forecast_df.to_dict('records'),
                "medicament_info": self.get_medicament_info(medicament_id),
                "forecast_summary": {
                    "horizon": horizon,
                    "frequency": freq,
                    "forecast_mean": forecast_df["TimeGPT"].mean() if "TimeGPT" in forecast_df.columns else 0,
                    "forecast_max": forecast_df["TimeGPT"].max() if "TimeGPT" in forecast_df.columns else 0,
                    "forecast_min": forecast_df["TimeGPT"].min() if "TimeGPT" in forecast_df.columns else 0
                }
            }
            
            logger.info(" Prévisions générées avec succès")
            return True, results
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération des prévisions: {e}")
            return False, {"error": str(e)}
    
    def get_available_medicaments(self) -> List[dict]:
        """Retourne la liste des médicaments dispo avec leurs info"""
        if not self.valid_ids:
            return []
        
        medicaments = []
        for med_id in self.valid_ids:
            info = self.get_medicament_info(med_id)
            medicaments.append(info)
        
        return medicaments

# Fonction de test
def test_predictor():
    """Fonction de test du prédicteur"""
    predictor = MedicamentPredictor()
    
    # Test d'initialisation
    if not predictor.initialize_timegpt():
        print("Échec de l'initialisation de TimeGPT")
        return
    
    # Test de chargement des données
    success, message = predictor.load_and_prepare_data()
    if not success:
        print(f" Échec du chargement des données: {message}")
        return
    
    print(f"{message}")
    
    # Afficher les médicaments disponibles
    medicaments = predictor.get_available_medicaments()
    print(f"\n Médicaments disponibles ({len(medicaments)}):")
    for i, med in enumerate(medicaments[:5]):  # Afficher les 5 premiers
        print(f"  {i+1}. ID: {med['id']} - {med['nb_observations']} observations")
    
    # Test de prévision sur le premier médicament
    if medicaments:
        first_med = medicaments[0]["id"]
        print(f"\n Test de prévision pour le médicament {first_med}...")
        
        success, results = predictor.generate_forecast(first_med, horizon=5)
        if success:
            summary = results["forecast_summary"]
            print(f"Prévision réussie!")
            print(f"   - Horizon: {summary['horizon']} périodes")
            print(f"   - Moyenne prévue: {summary['forecast_mean']:.2f}")
            print(f"   - Min-Max: {summary['forecast_min']:.2f} - {summary['forecast_max']:.2f}")
        else:
            print(f" Échec de la prévision: {results.get('error', 'Erreur inconnue')}")

if __name__ == "__main__":
    test_predictor()
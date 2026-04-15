import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import numpy as np

class CarRecommender:
    def __init__(self, data_path='cars_dataset.csv'):
        self.df = pd.read_csv(data_path)
        self.prepare_data()

    def prepare_data(self):
        # We need a matrix for content-based filtering.
        # Categorical: brand, fuel_type, transmission, body_type
        # Numerical: price, mileage
        
        categorical_features = ['brand', 'fuel_type', 'transmission', 'body_type']
        numerical_features = ['price', 'mileage']

        # Preprocessor setup
        self.preprocessor = ColumnTransformer(
            transformers=[
                ('num', MinMaxScaler(), numerical_features),
                ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
            ])
        
        # Fit and transform the main dataset to build feature matrix
        self.feature_matrix = self.preprocessor.fit_transform(self.df)

    def rule_based_filter(self, filters):
        """
        Filters dictionary can contain:
        {'budget_min': int, 'budget_max': int, 'fuel_type': str, 'transmission': str, 'body_type': str, 'brand': str}
        """
        filtered_df = self.df.copy()
        
        if 'budget_min' in filters and filters['budget_min']:
            filtered_df = filtered_df[filtered_df['price'] >= float(filters['budget_min'])]
        
        if 'budget_max' in filters and filters['budget_max']:
            filtered_df = filtered_df[filtered_df['price'] <= float(filters['budget_max'])]
            
        if 'fuel_type' in filters and filters['fuel_type'] != 'All':
            filtered_df = filtered_df[filtered_df['fuel_type'] == filters['fuel_type']]
            
        if 'transmission' in filters and filters['transmission'] != 'All':
            filtered_df = filtered_df[filtered_df['transmission'] == filters['transmission']]
            
        if 'body_type' in filters and filters['body_type'] != 'All':
            filtered_df = filtered_df[filtered_df['body_type'] == filters['body_type']]
            
        if 'brand' in filters and filters['brand'] != 'All':
            filtered_df = filtered_df[filtered_df['brand'] == filters['brand']]
            
        # Search query filter
        if 'search' in filters and filters['search']:
            query = filters['search'].lower()
            filtered_df = filtered_df[
                filtered_df['car_name'].str.lower().str.contains(query) |
                filtered_df['brand'].str.lower().str.contains(query) |
                filtered_df['model'].str.lower().str.contains(query)
            ]

        return filtered_df

    def get_similar_cars(self, car_id, top_n=5):
        try:
            target_idx = self.df.index[self.df['id'] == car_id].tolist()[0]
        except IndexError:
            return []

        target_vector = self.feature_matrix[target_idx]
        
        # Calculate cosine similarity with all other cars
        similarities = cosine_similarity(target_vector, self.feature_matrix).flatten()
        
        # Get indices of top similar cars (excluding itself)
        similar_indices = similarities.argsort()[-(top_n+1):-1][::-1]
        
        # Build the result
        similar_cars = self.df.iloc[similar_indices].copy()
        similar_cars['similarity_score'] = similarities[similar_indices]
        
        return similar_cars.to_dict(orient='records')

    def get_recommendations(self, filters, top_n=10):
        # 1. First apply hard filters (Rule-Based)
        filtered_df = self.rule_based_filter(filters)
        
        if filtered_df.empty:
            return []

        # If too many, we can rank them based on popularity or randomness if we don't have user history.
        # But for now, returning sorted by some logical order (e.g., price ascending or mileage descending)
        # Let's sort by price closest to budget_max, or just price descending
        if 'budget_max' in filters and filters['budget_max']:
            budget = float(filters['budget_max'])
            filtered_df['price_diff'] = abs(filtered_df['price'] - budget)
            filtered_df = filtered_df.sort_values(by='price_diff').head(top_n)
        else:
            filtered_df = filtered_df.head(top_n)
            
        return filtered_df.to_dict(orient='records')
        
    def get_car_by_id(self, car_id):
        car = self.df[self.df['id'] == car_id]
        if not car.empty:
            return car.iloc[0].to_dict()
        return None
        
    def get_all_brands(self):
        return sorted(self.df['brand'].unique().tolist())
        
    def get_all_body_types(self):
        return sorted(self.df['body_type'].unique().tolist())

    def get_all_models(self):
        return sorted(self.df['model'].unique().tolist())

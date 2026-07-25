# Import required libraries
import pandas as pd
import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.preprocessing import StandardScaler
import os
import urllib.request
import warnings

# Define paths
TTC_DIR = r"C:/Users/snaga/Downloads/TTC Routes and Schedules Data"
NEIGHBORHOOD_CSV = r"C:/Users/snaga/Downloads/neighbourhood-profiles-2016-140-model.csv"
NEIGHBORHOOD_GEOJSON = r"C:/Users/snaga/Downloads/Neighbourhoods.geojson"

# Verify data files exist
if not os.path.exists(TTC_DIR):
    print(f"ERROR: Folder not found at: {TTC_DIR}")
    print("Check if these files exist in your Downloads:", os.listdir(os.path.dirname(TTC_DIR)))
else:
    print(f"Found TTC data in: {TTC_DIR}")
    print("Files available:", os.listdir(TTC_DIR))


def load_ttc_data(gtfs_dir):
    """Load and process GTFS data from the specified directory"""
    # Load the key GTFS files
    stops = pd.read_csv(os.path.join(gtfs_dir, 'stops.txt'))
    routes = pd.read_csv(os.path.join(gtfs_dir, 'routes.txt'))
    trips = pd.read_csv(os.path.join(gtfs_dir, 'trips.txt'))
    stop_times = pd.read_csv(os.path.join(gtfs_dir, 'stop_times.txt'))

    # Merge the data to get complete stop information
    stop_times_with_trips = stop_times.merge(trips, on='trip_id')
    complete_stops = stops.merge(
        stop_times_with_trips[['stop_id', 'route_id']].drop_duplicates(),
        on='stop_id'
    ).merge(routes, on='route_id')

    # Standardize column names
    ttc_stops = complete_stops.rename(columns={
        'stop_lat': 'latitude',
        'stop_lon': 'longitude'
    })

    # Map GTFS route types (0=tram/streetcar, 1=subway, 3=bus)
    route_type_map = {
        0: 'streetcar',
        1: 'subway',
        3: 'bus'
    }

    # Add route_type information
    ttc_stops['route_type'] = ttc_stops['route_type'].map(route_type_map)

    return ttc_stops


def clean_ttc_data(ttc_stops):
    """Clean and filter TTC stops data"""
    # Select relevant columns
    keep_columns = {
        'stop_id': 'stop_id',
        'stop_name': 'stop_name',
        'latitude': 'latitude',
        'longitude': 'longitude',
        'route_type': 'route_type'
    }

    # Filter for only subway and streetcar stops
    filtered_stops = ttc_stops[
        ttc_stops['route_type'].isin(['subway', 'streetcar'])
    ].copy()

    # Standardize column names
    filtered_stops = filtered_stops.rename(columns=keep_columns)

    # Convert coordinates to numeric and drop missing values
    for coord in ['latitude', 'longitude']:
        filtered_stops[coord] = pd.to_numeric(filtered_stops[coord], errors='coerce')
    filtered_stops = filtered_stops.dropna(subset=['latitude', 'longitude'])

    return filtered_stops[list(keep_columns.values())]


def clean_neighborhood_data(neighborhoods):
    """Clean and standardize neighborhood profiles data"""
    print("\nRaw neighborhood columns:", neighborhoods.columns.tolist())

    # Map expected columns to likely columns in Toronto neighborhood data
    column_mapping = {
        'neighborhood_id': 'Neighbourhood Number',
        'neighborhood_name': 'Neighbourhood Name',
        'population': 'Population 2016',
        'area_sq_km': 'Area (sq km)',
        'median_income': 'After-tax income in 2015 among recipients (median) ($)',
        'education_index': 'Postsecondary certificate, diploma or degree in 2016 (%)'
    }

    # Keep only columns that exist in the data
    available_cols = {k: v for k, v in column_mapping.items()
                      if v in neighborhoods.columns}

    # Rename columns
    neighborhoods = neighborhoods.rename(columns={v: k for k, v in available_cols.items()})

    # Convert numeric columns
    numeric_cols = ['population', 'area_sq_km', 'median_income', 'education_index']
    for col in numeric_cols:
        if col in neighborhoods:
            # Remove % signs and commas before conversion
            if col == 'education_index':
                neighborhoods[col] = neighborhoods[col].astype(str).str.replace('%', '')
            neighborhoods[col] = pd.to_numeric(neighborhoods[col].astype(str).str.replace(',', ''), errors='coerce')

    # Calculate population density if we have both population and area
    if 'population' in neighborhoods and 'area_sq_km' in neighborhoods:
        neighborhoods['population_density'] = neighborhoods['population'] / neighborhoods['area_sq_km']

    return neighborhoods


def load_data():
    """Load all required datasets"""
    # 1. Load TTC data
    ttc_stops = load_ttc_data(TTC_DIR)
    ttc_stops = clean_ttc_data(ttc_stops)

    # 2. Load neighborhood profiles
    if not os.path.exists(NEIGHBORHOOD_CSV):
        raise FileNotFoundError(f"Neighborhood data not found at {NEIGHBORHOOD_CSV}")
    neighborhoods = pd.read_csv(NEIGHBORHOOD_CSV)
    neighborhoods = clean_neighborhood_data(neighborhoods)

    # 3. Load Toronto boundaries
    toronto_boundaries = None
    try:
        if os.path.exists(NEIGHBORHOOD_GEOJSON):
            toronto_boundaries = gpd.read_file(NEIGHBORHOOD_GEOJSON)
        else:
            print(f"\nWarning: Boundary file not found at {NEIGHBORHOOD_GEOJSON}")
            print("Attempting to download from Toronto Open Data...")
            try:
                url = "https://ckan0.cf.opendata.inter.prod-toronto.ca/download_resource/5e7a8234-f731-4385-8a07-5b1577f1e0c9"
                urllib.request.urlretrieve(url, "Neighbourhoods.geojson")
                toronto_boundaries = gpd.read_file("Neighbourhoods.geojson")
                print("Successfully downloaded neighborhood boundaries")
            except Exception as e:
                print(f"Could not download boundaries: {str(e)}")
    except Exception as e:
        print(f"Error loading boundary data: {str(e)}")

    return ttc_stops, neighborhoods, toronto_boundaries


def spatial_join_stops_to_neighborhoods(ttc_stops, toronto_boundaries):
    """Join TTC stops to neighborhoods using spatial join"""
    # Convert stops to GeoDataFrame
    geometry = gpd.points_from_xy(ttc_stops.longitude, ttc_stops.latitude)
    stops_gdf = gpd.GeoDataFrame(ttc_stops, geometry=geometry, crs="EPSG:4326")

    # Ensure same coordinate reference system
    stops_gdf = stops_gdf.to_crs(toronto_boundaries.crs)

    # Perform spatial join
    stops_with_neighborhoods = gpd.sjoin(stops_gdf, toronto_boundaries, how="left", op="within")
    return stops_with_neighborhoods


def calculate_stop_density(stops_with_neighborhoods, neighborhoods):
    """Calculate transit stop density per neighborhood"""
    # Count stops per neighborhood
    stops_per_neighborhood = stops_with_neighborhoods.groupby('neighborhood_id').size().reset_index(name='stop_count')

    # Merge with neighborhood data
    neighborhoods_with_stops = neighborhoods.merge(stops_per_neighborhood, on='neighborhood_id', how='left')

    # Calculate stop density (stops per sq km)
    neighborhoods_with_stops['stop_density'] = neighborhoods_with_stops['stop_count'] / neighborhoods_with_stops[
        'area_sq_km']

    # Fill NA values (neighborhoods with no stops)
    neighborhoods_with_stops['stop_density'] = neighborhoods_with_stops['stop_density'].fillna(0)

    return neighborhoods_with_stops


def run_regression_analysis(data):
    """Perform linear regression analysis"""
    # Dynamically select available features
    possible_features = ['population', 'population_density', 'median_income', 'education_index']
    features = [f for f in possible_features if f in data.columns]

    if not features:
        raise ValueError("No valid features found for regression")

    X = data[features]
    y = data['stop_density']

    # Handle missing values
    X = X.fillna(X.mean())

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

    # Train model
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)

    # Print results
    print("\nRegression Results:")
    print(f"R-squared: {r2:.3f}")
    print(f"Mean Squared Error: {mse:.3f}")
    print("\nFeature Coefficients:")
    for feature, coef in zip(features, model.coef_):
        print(f"{feature}: {coef:.4f}")

    return model, r2, mse


def run_random_forest_analysis(data):
    """Perform Random Forest analysis"""
    # Dynamically select available features
    possible_features = ['population', 'population_density', 'median_income', 'education_index']
    features = [f for f in possible_features if f in data.columns]

    if not features:
        raise ValueError("No valid features found for random forest")

    X = data[features]
    y = data['stop_density']

    # Handle missing values
    X = X.fillna(X.mean())

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)

    # Feature importance
    importance = pd.DataFrame({
        'Feature': features,
        'Importance': model.feature_importances_
    }).sort_values('Importance', ascending=False)

    # Print results
    print("\nRandom Forest Results:")
    print(f"R-squared: {r2:.3f}")
    print(f"Mean Squared Error: {mse:.3f}")
    print("\nFeature Importance:")
    print(importance)

    return model, importance


def visualize_results(data, model=None):
    """Create visualizations of the results"""
    # Scatter plot of income vs stop density
    if 'median_income' in data.columns and 'stop_density' in data.columns:
        plt.figure(figsize=(10, 6))
        sns.scatterplot(x='median_income', y='stop_density', data=data)
        plt.title('Transit Stop Density vs Median Income')
        plt.xlabel('Median Income ($)')
        plt.ylabel('Stops per sq km')
        plt.savefig('income_vs_density.png')
        plt.close()

    # Feature importance plot if model is provided
    if model and hasattr(model, 'feature_importances_'):
        importance = pd.DataFrame({
            'Feature': model.feature_names_in_,
            'Importance': model.feature_importances_
        }).sort_values('Importance', ascending=False)

        plt.figure(figsize=(10, 6))
        sns.barplot(x='Importance', y='Feature', data=importance)
        plt.title('Feature Importance for Predicting Transit Stop Density')
        plt.savefig('feature_importance.png')
        plt.close()


def main():
    # 1. Load and clean data
    ttc_stops, neighborhoods, toronto_boundaries = load_data()

    # 2. Spatial analysis
    if toronto_boundaries is not None:
        try:
            stops_with_neighborhoods = spatial_join_stops_to_neighborhoods(ttc_stops, toronto_boundaries)
            analysis_data = calculate_stop_density(stops_with_neighborhoods, neighborhoods)
        except Exception as e:
            print(f"\nSpatial analysis failed: {str(e)}")
            print("Proceeding with basic analysis")
            analysis_data = neighborhoods.copy()
            analysis_data['stop_density'] = 0
    else:
        print("\nProceeding with analysis without spatial mapping")
        analysis_data = neighborhoods.copy()
        analysis_data['stop_density'] = 0

    # Ensure we have the required columns
    required_columns = {'stop_density', 'median_income'}  # minimum required
    missing_cols = required_columns - set(analysis_data.columns)
    if missing_cols:
        print(f"\nWarning: Missing critical columns {missing_cols}")
        print("Available columns:", analysis_data.columns.tolist())
        return

    # 3. Statistical analysis
    try:
        print("\n=== Linear Regression Analysis ===")
        regression_model, r2, mse = run_regression_analysis(analysis_data)
    except Exception as e:
        print(f"Regression failed: {str(e)}")

    try:
        print("\n=== Random Forest Analysis ===")
        rf_model, importance = run_random_forest_analysis(analysis_data)
    except Exception as e:
        print(f"Random Forest failed: {str(e)}")

    # 4. Visualization
    visualize_results(analysis_data, rf_model if 'rf_model' in locals() else None)

    # 5. Save analysis results
    analysis_data.to_csv("neighborhoods_with_stop_density.csv", index=False)
    print("\nAnalysis complete! Results saved to CSV files.")


if __name__ == "__main__":
    warnings.filterwarnings('ignore', message='Could not detect GDAL data')
    main()
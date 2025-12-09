{{
    config(
        materialized='table',
        partition_by={
            'field': 'observation_timestamp',
            'data_type': 'timestamp',
            'granularity': 'day'
        },
        cluster_by=['city_name'],
        tags=['marts', 'current', 'weather']
    )
}}

with current_weather as (
    select * from {{ ref('int_weather_metrics') }}
    where is_current = true
)

select
    observation_id,
    city_name,
    latitude,
    longitude,
    
    -- Temperature
    temperature_celsius,
    temperature_fahrenheit,
    feels_like_celsius,
    feels_like_fahrenheit,
    heat_index_celsius,
    temperature_category,
    
    -- Humidity
    humidity_pct,
    humidity_category,
    
    -- Pressure
    pressure_hpa,
    pressure_category,
    
    -- Wind
    wind_speed_ms,
    wind_speed_kmh,
    wind_direction_degrees,
    wind_direction_cardinal,
    wind_category,
    
    -- Visibility
    visibility_meters,
    visibility_km,
    visibility_category,
    
    -- Clouds
    cloudiness_pct,
    cloud_category,
    
    -- Weather
    weather_condition,
    weather_description,
    
    -- Metrics
    comfort_score,
    
    -- Timestamps
    observation_timestamp,
    extracted_timestamp,
    current_timestamp() as dbt_updated_at

from current_weather


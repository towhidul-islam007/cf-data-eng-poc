{{
    config(
        materialized='incremental',
        unique_key='observation_id',
        partition_by={
            'field': 'observation_timestamp',
            'data_type': 'timestamp',
            'granularity': 'day'
        },
        cluster_by=['city_name', 'observation_timestamp'],
        tags=['marts', 'history', 'weather']
    )
}}

with all_observations as (
    select * from {{ ref('int_weather_metrics') }}
    
    {% if is_incremental() %}
    -- Only process new data
    where extracted_timestamp > (select max(extracted_timestamp) from {{ this }})
    {% endif %}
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

from all_observations


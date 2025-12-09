{{
    config(
        materialized='table',
        tags=['marts', 'aggregates', 'summary']
    )
}}

with city_stats as (
    select
        city_name,
        
        -- Location (take most recent)
        any_value(latitude) as latitude,
        any_value(longitude) as longitude,
        
        -- Temperature statistics (all-time)
        round(avg(temperature_celsius), 2) as avg_temperature_celsius,
        round(min(temperature_celsius), 2) as min_temperature_celsius,
        round(max(temperature_celsius), 2) as max_temperature_celsius,
        round(stddev(temperature_celsius), 2) as stddev_temperature_celsius,
        
        -- Humidity statistics
        round(avg(humidity_pct), 2) as avg_humidity_pct,
        round(min(humidity_pct), 2) as min_humidity_pct,
        round(max(humidity_pct), 2) as max_humidity_pct,
        
        -- Pressure statistics
        round(avg(pressure_hpa), 2) as avg_pressure_hpa,
        
        -- Wind statistics
        round(avg(wind_speed_kmh), 2) as avg_wind_speed_kmh,
        round(max(wind_speed_kmh), 2) as max_wind_speed_kmh,
        
        -- Weather patterns
        approx_top_count(weather_condition, 1)[offset(0)].value as most_common_weather,
        approx_top_count(weather_condition, 1)[offset(0)].count as most_common_weather_count,
        
        -- Comfort
        round(avg(comfort_score), 0) as avg_comfort_score,
        
        -- Data coverage
        count(*) as total_observations,
        count(distinct date(observation_timestamp)) as days_observed,
        min(observation_timestamp) as first_observation,
        max(observation_timestamp) as last_observation,
        
        -- Current data
        max(case when is_current then temperature_celsius end) as current_temperature_celsius,
        max(case when is_current then weather_condition end) as current_weather_condition,
        max(case when is_current then observation_timestamp end) as latest_observation_time
        
    from {{ ref('int_weather_metrics') }}
    group by city_name
)

select
    *,
    -- Calculate observation frequency
    round(
        total_observations / 
        nullif(timestamp_diff(last_observation, first_observation, hour), 0), 
        2
    ) as observations_per_hour,
    
    -- Data freshness
    timestamp_diff(current_timestamp(), latest_observation_time, hour) as hours_since_last_update,
    
    current_timestamp() as dbt_updated_at

from city_stats


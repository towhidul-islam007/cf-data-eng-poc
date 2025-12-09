{{
    config(
        materialized='table',
        partition_by={
            'field': 'observation_date',
            'data_type': 'date',
            'granularity': 'month'
        },
        cluster_by=['city_name'],
        tags=['marts', 'aggregates', 'daily']
    )
}}

with daily_observations as (
    select
        city_name,
        date(observation_timestamp) as observation_date,
        
        -- Temperature statistics
        round(avg(temperature_celsius), 2) as avg_temperature_celsius,
        round(min(temperature_celsius), 2) as min_temperature_celsius,
        round(max(temperature_celsius), 2) as max_temperature_celsius,
        round(stddev(temperature_celsius), 2) as stddev_temperature_celsius,
        
        -- Feels like statistics
        round(avg(feels_like_celsius), 2) as avg_feels_like_celsius,
        
        -- Humidity statistics
        round(avg(humidity_pct), 2) as avg_humidity_pct,
        round(min(humidity_pct), 2) as min_humidity_pct,
        round(max(humidity_pct), 2) as max_humidity_pct,
        
        -- Pressure statistics
        round(avg(pressure_hpa), 2) as avg_pressure_hpa,
        round(min(pressure_hpa), 2) as min_pressure_hpa,
        round(max(pressure_hpa), 2) as max_pressure_hpa,
        
        -- Wind statistics
        round(avg(wind_speed_kmh), 2) as avg_wind_speed_kmh,
        round(max(wind_speed_kmh), 2) as max_wind_speed_kmh,
        
        -- Visibility statistics
        round(avg(visibility_km), 2) as avg_visibility_km,
        
        -- Cloud coverage
        round(avg(cloudiness_pct), 2) as avg_cloudiness_pct,
        
        -- Comfort score
        round(avg(comfort_score), 0) as avg_comfort_score,
        
        -- Most common weather condition
        array_agg(weather_condition order by observation_timestamp desc limit 1)[offset(0)] as dominant_weather_condition,
        
        -- Counts
        count(*) as observation_count,
        count(distinct weather_condition) as unique_weather_conditions,
        
        -- Time range
        min(observation_timestamp) as first_observation,
        max(observation_timestamp) as last_observation
        
    from {{ ref('int_weather_metrics') }}
    group by 1, 2
)

select
    *,
    -- Temperature range
    max_temperature_celsius - min_temperature_celsius as temperature_range_celsius,
    
    -- Data quality indicator
    case
        when observation_count >= 24 then 'COMPLETE'
        when observation_count >= 12 then 'PARTIAL'
        else 'LIMITED'
    end as data_quality,
    
    current_timestamp() as dbt_updated_at

from daily_observations


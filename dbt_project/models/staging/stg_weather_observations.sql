{{
    config(
        materialized='view',
        tags=['staging', 'weather']
    )
}}

with source_data as (
    select * from {{ source('raw', 'weather_data') }}
),

cleaned as (
    select
        -- Generate unique ID
        {{ dbt_utils.generate_surrogate_key(['city_name', 'timestamp']) }} as observation_id,
        
        -- Location information
        trim(upper(city_name)) as city_name,
        latitude,
        longitude,
        
        -- Temperature conversions
        temperature as temperature_celsius,
        round((temperature * 9/5) + 32, 2) as temperature_fahrenheit,
        feels_like as feels_like_celsius,
        round((feels_like * 9/5) + 32, 2) as feels_like_fahrenheit,
        temp_min as temp_min_celsius,
        temp_max as temp_max_celsius,
        
        -- Atmospheric conditions
        pressure as pressure_hpa,
        humidity as humidity_pct,
        visibility as visibility_meters,
        round(visibility / 1000.0, 2) as visibility_km,
        
        -- Wind information
        wind_speed as wind_speed_ms,
        round(wind_speed * 3.6, 2) as wind_speed_kmh,
        wind_direction as wind_direction_degrees,
        
        -- Cloud coverage
        cloudiness as cloudiness_pct,
        
        -- Weather conditions
        trim(weather_main) as weather_condition,
        trim(weather_description) as weather_description,
        
        -- Timestamps
        timestamp(timestamp) as observation_timestamp,
        timestamp(extracted_at) as extracted_timestamp,
        
        -- Metadata
        extraction_source as data_source
        
    from source_data
    where
        -- Data quality filters
        temperature is not null
        and humidity is not null
        and timestamp is not null
        and city_name is not null
),

with_freshness as (
    select
        *,
        -- Flag most recent observation per city
        row_number() over (
            partition by city_name 
            order by observation_timestamp desc
        ) = 1 as is_current,
        
        -- Calculate data freshness
        timestamp_diff(
            current_timestamp(), 
            extracted_timestamp, 
            hour
        ) as hours_since_extraction
        
    from cleaned
)

select * from with_freshness

{# -- Add data quality check
{{ dbt_utils.dbt_expectations.expect_column_values_to_be_in_set(
    column_name='weather_condition',
    value_set=['CLEAR', 'CLOUDS', 'RAIN', 'SNOW', 'DRIZZLE', 'THUNDERSTORM', 'MIST', 'SMOKE', 'HAZE', 'DUST', 'FOG'],
    row_condition='weather_condition is not null'
) if target.name == 'dev' else '' }}
 #}

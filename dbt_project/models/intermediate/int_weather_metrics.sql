{{
    config(
        materialized='view',
        tags=['intermediate', 'metrics']
    )
}}

with observations as (
    select * from {{ ref('stg_weather_observations') }}
),

calculate_metrics as (
    select
        observation_id,
        city_name,
        latitude,
        longitude,
        observation_timestamp,
        
        -- Temperature metrics
        temperature_celsius,
        temperature_fahrenheit,
        feels_like_celsius,
        feels_like_fahrenheit,
        
        -- Calculate heat index (simplified)
        case
            when temperature_celsius >= 27 and humidity_pct >= 40
            then round(temperature_celsius + (0.5 * humidity_pct / 10), 1)
            else temperature_celsius
        end as heat_index_celsius,
        
        -- Temperature comfort categories
        case
            when temperature_celsius < 0 then 'FREEZING'
            when temperature_celsius < 10 then 'COLD'
            when temperature_celsius < 20 then 'COOL'
            when temperature_celsius < 25 then 'COMFORTABLE'
            when temperature_celsius < 30 then 'WARM'
            else 'HOT'
        end as temperature_category,
        
        -- Humidity metrics
        humidity_pct,
        case
            when humidity_pct < 30 then 'DRY'
            when humidity_pct < 60 then 'COMFORTABLE'
            else 'HUMID'
        end as humidity_category,
        
        -- Pressure metrics
        pressure_hpa,
        case
            when pressure_hpa < 1000 then 'LOW'
            when pressure_hpa < 1020 then 'NORMAL'
            else 'HIGH'
        end as pressure_category,
        
        -- Wind metrics
        wind_speed_ms,
        wind_speed_kmh,
        wind_direction_degrees,
        case
            when wind_direction_degrees < 45 or wind_direction_degrees >= 315 then 'N'
            when wind_direction_degrees < 90 then 'NE'
            when wind_direction_degrees < 135 then 'E'
            when wind_direction_degrees < 180 then 'SE'
            when wind_direction_degrees < 225 then 'S'
            when wind_direction_degrees < 270 then 'SW'
            when wind_direction_degrees < 315 then 'W'
        end as wind_direction_cardinal,
        
        case
            when wind_speed_kmh < 1 then 'CALM'
            when wind_speed_kmh < 12 then 'LIGHT'
            when wind_speed_kmh < 39 then 'MODERATE'
            when wind_speed_kmh < 62 then 'STRONG'
            else 'GALE'
        end as wind_category,
        
        -- Visibility metrics
        visibility_meters,
        visibility_km,
        case
            when visibility_km < 1 then 'POOR'
            when visibility_km < 5 then 'MODERATE'
            when visibility_km < 10 then 'GOOD'
            else 'EXCELLENT'
        end as visibility_category,
        
        -- Cloud coverage
        cloudiness_pct,
        case
            when cloudiness_pct < 25 then 'CLEAR'
            when cloudiness_pct < 50 then 'PARTLY_CLOUDY'
            when cloudiness_pct < 75 then 'MOSTLY_CLOUDY'
            else 'OVERCAST'
        end as cloud_category,
        
        -- Weather conditions
        weather_condition,
        weather_description,
        
        -- Overall comfort score (0-100)
        round(
            (
                -- Temperature component (40 points)
                case
                    when temperature_celsius between 18 and 24 then 40
                    when temperature_celsius between 15 and 27 then 30
                    when temperature_celsius between 10 and 30 then 20
                    else 10
                end +
                -- Humidity component (30 points)
                case
                    when humidity_pct between 30 and 60 then 30
                    when humidity_pct between 20 and 70 then 20
                    else 10
                end +
                -- Weather condition component (20 points)
                case
                    when weather_condition = 'CLEAR' then 20
                    when weather_condition = 'CLOUDS' then 15
                    when weather_condition in ('RAIN', 'DRIZZLE') then 5
                    else 0
                end +
                -- Wind component (10 points)
                case
                    when wind_speed_kmh < 20 then 10
                    when wind_speed_kmh < 40 then 5
                    else 0
                end
            ), 0
        ) as comfort_score,
        
        -- Flags
        is_current,
        extracted_timestamp
        
    from observations
)

select * from calculate_metrics


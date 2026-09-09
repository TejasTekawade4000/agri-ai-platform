import app.models

from app.db.session import SessionLocal

from scripts.rule_helpers import (

    create_rule,

    create_condition,

    create_action
)


db = SessionLocal()


# =====================================================
# SECTION 1
# WEATHER & SAFETY PROTECTION RULES
# =====================================================


# =====================================================
# GW-01
# SAFE WIND GATE
# =====================================================

rule = create_rule(

    db=db,

    name="Safe Wind Gate",

    rule_code="GW-01",

    description=(
        "Safe wind conditions "
        "for spraying operations"
    ),

    category_name="weather_safety",

    severity_name="info"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="wind_speed",

    operator="between",

    value_1=0,

    value_2=10
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="spray_status",

    action_message=(
        "ALLOWED: Safe spraying conditions"
    )
)


# =====================================================
# GW-02
# DRIFT CAUTION GATE
# =====================================================

rule = create_rule(

    db=db,

    name="Drift Caution Gate",

    rule_code="GW-02",

    description=(
        "Moderate wind drift risk detected"
    ),

    category_name="weather_safety",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="wind_speed",

    operator="between",

    value_1=10,

    value_2=15
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="spray_status",

    action_message=(
        "LIMITED: Use low-drift nozzle "
        "and reduce boom height"
    )
)


# =====================================================
# GW-03
# HARD WIND BLOCK
# =====================================================

rule = create_rule(

    db=db,

    name="Hard Wind Block",

    rule_code="GW-03",

    description=(
        "Unsafe heavy wind conditions"
    ),

    category_name="weather_safety",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="wind_speed",

    operator=">",

    threshold_value=15
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="spray_status",

    action_message=(
        "BLOCKED: Heavy drift risk detected. "
        "Cancel spraying operations"
    )
)


# =====================================================
# GW-05
# DAY HEAT STRESS
# =====================================================

rule = create_rule(

    db=db,

    name="Heat Stress Warning",

    rule_code="GW-05",

    description=(
        "Critical daytime heat stress"
    ),

    category_name="weather_safety",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="temperature",

    operator=">",

    threshold_value=38
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="alert",

    action_message=(
        "HEAT STRESS WARNING: "
        "Potential tonnage loss risk"
    )
)


# =====================================================
# GW-06
# EVAPORATION BLOCK
# =====================================================

rule = create_rule(

    db=db,

    name="Evaporation Block",

    rule_code="GW-06",

    description=(
        "Low humidity evaporation risk"
    ),

    category_name="weather_safety",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="humidity",

    operator="<",

    threshold_value=40
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="spray_status",

    action_message=(
        "BLOCKED: Low humidity causing "
        "chemical evaporation risk"
    )
)


# =====================================================
# GW-08
# PHOTODEGRADATION CONTROL
# =====================================================

rule = create_rule(

    db=db,

    name="Photodegradation Control",

    rule_code="GW-08",

    description=(
        "Extreme UV or sunlight exposure"
    ),

    category_name="weather_safety",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="uv_light",

    operator=">",

    threshold_value=8,

    condition_group="OR"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="temperature",

    operator=">",

    threshold_value=40,

    condition_group="OR"
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="spray_status",

    action_message=(
        "LIMITED: Avoid noon spraying "
        "due to UV degradation risk"
    )
)


print("SECTION 1 RULES SEEDED SUCCESSFULLY")

# =====================================================
# SECTION 2
# FOUNDATIONAL SOIL HEALTH & CORRECTION MATRIX
# =====================================================

# =====================================================
# SOIL-pH-01
# ACIDIC STRESS
# =====================================================

rule = create_rule(

    db=db,

    name="Acidic Stress",

    rule_code="SOIL-pH-01",

    description=(
        "Critical acidic soil stress"
    ),

    category_name="soil_health",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_ph",

    operator="<",

    threshold_value=6.0
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="soil_status",

    action_message=(
        "ACIDIC NUTRIENT LOCKUP: "
        "Apply agricultural lime "
        "to stabilize soil pH"
    )
)

# =====================================================
# SOIL-pH-02
# ALKALINE STRESS
# =====================================================

rule = create_rule(

    db=db,

    name="Alkaline Stress",

    rule_code="SOIL-pH-02",

    description=(
        "Critical alkaline soil stress"
    ),

    category_name="soil_health",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_ph",

    operator=">",

    threshold_value=7.5
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="soil_status",

    action_message=(
        "ALKALINE MICRONUTRIENT FIXATION: "
        "Apply gypsum treatment"
    )
)

# =====================================================
# SOIL-EC-01
# NUTRIENT DEFICIENCY RISK
# =====================================================

rule = create_rule(

    db=db,

    name="Nutrient Deficiency Risk",

    rule_code="SOIL-EC-01",

    description=(
        "Low soil EC causing "
        "nutrient leaching risk"
    ),

    category_name="soil_health",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_ec",

    operator="<",

    threshold_value=800
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="soil_status",

    action_message=(
        "NUTRIENT LEACHING RISK: "
        "Optimize baseline NPK application"
    )
)

# =====================================================
# SOIL-EC-02
# SALT OSMOTIC STRESS
# =====================================================

rule = create_rule(

    db=db,

    name="Salt Osmotic Stress",

    rule_code="SOIL-EC-02",

    description=(
        "Moderate salt osmotic stress"
    ),

    category_name="soil_health",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_ec",

    operator="between",

    value_1=2000,

    value_2=2500
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="soil_status",

    action_message=(
        "SALT STRESS DETECTED: "
        "Trigger freshwater irrigation flush"
    )
)

# =====================================================
# SOIL-EC-03
# CRITICAL ROOT TOXICITY
# =====================================================

rule = create_rule(

    db=db,

    name="Critical Root Toxicity",

    rule_code="SOIL-EC-03",

    description=(
        "Critical soil salinity toxicity"
    ),

    category_name="soil_health",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_ec",

    operator=">",

    threshold_value=2500
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="soil_status",

    action_message=(
        "CRITICAL ROOT BURN RISK: "
        "Open drainage and flush immediately"
    )
)

# =====================================================
# SOIL-MOIS-01
# DROUGHT DROP
# =====================================================

rule = create_rule(

    db=db,

    name="Drought Drop",

    rule_code="SOIL-MOIS-01",

    description=(
        "Critical low soil moisture"
    ),

    category_name="irrigation_management",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_moisture",

    operator="<",

    threshold_value=60
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="irrigation_status",

    action_message=(
        "CRITICAL WATER STRESS: "
        "Activate priority irrigation"
    )
)

# =====================================================
# SOIL-MOIS-02
# ROOT ROT SUFFOCATION
# =====================================================

rule = create_rule(

    db=db,

    name="Root Rot Suffocation",

    rule_code="SOIL-MOIS-02",

    description=(
        "Excessive soil moisture "
        "causing root oxygen deficiency"
    ),

    category_name="irrigation_management",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_moisture",

    operator=">",

    threshold_value=80
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="irrigation_status",

    action_message=(
        "ANAEROBIC ROOT ROT RISK: "
        "Stop irrigation and open drainage"
    )
)

# =====================================================
# SECTION 3
# IRRIGATION WATER QUALITY COMPLIANCE RULES
# =====================================================


# =====================================================
# WATER-pH-01
# CRITICAL LOW ACIDIC WATER
# =====================================================

rule = create_rule(

    db=db,

    name="Critical Low Acidic Water",

    rule_code="WATER-pH-01",

    description=(
        "Critical acidic irrigation water"
    ),

    category_name="irrigation_quality",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="water_ph",

    operator="<",

    threshold_value=6.5
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="water_quality",

    action_message=(
        "ACIDIC WATER INJECTION WARNING: "
        "Avoid mixing acidifying fertilizers"
    )
)


# =====================================================
# WATER-pH-02
# OPTIMAL WATER COMPLIANCE
# =====================================================

rule = create_rule(

    db=db,

    name="Optimal Water pH Compliance",

    rule_code="WATER-pH-02",

    description=(
        "Optimal irrigation water pH"
    ),

    category_name="irrigation_quality",

    severity_name="info"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="water_ph",

    operator="between",

    value_1=6.5,

    value_2=7.5
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="water_quality",

    action_message=(
        "OPTIMAL WATER pH COMPLIANCE"
    )
)


# =====================================================
# WATER-pH-03
# CRITICAL HIGH ALKALINE WATER
# =====================================================

rule = create_rule(

    db=db,

    name="Critical High Alkaline Water",

    rule_code="WATER-pH-03",

    description=(
        "Critical alkaline irrigation water"
    ),

    category_name="irrigation_quality",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="water_ph",

    operator=">",

    threshold_value=7.5
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="water_quality",

    action_message=(
        "ALKALINE WATER LOCKUP RISK: "
        "Apply water conditioning treatment"
    )
)


# =====================================================
# WATER-EC-01
# OPTIMAL WATER SALINITY
# =====================================================

rule = create_rule(

    db=db,

    name="Optimal Water Salinity",

    rule_code="WATER-EC-01",

    description=(
        "Optimal irrigation water EC"
    ),

    category_name="irrigation_quality",

    severity_name="info"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="water_ec",

    operator="between",

    value_1=500,

    value_2=1200
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="water_quality",

    action_message=(
        "OPTIMAL WATER EC COMPLIANCE"
    )
)


# =====================================================
# WATER-EC-02
# MARGINAL WATER QUALITY
# =====================================================

rule = create_rule(

    db=db,

    name="Marginal Water Quality",

    rule_code="WATER-EC-02",

    description=(
        "Marginal irrigation water salinity"
    ),

    category_name="irrigation_quality",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="water_ec",

    operator="between",

    value_1=1200,

    value_2=2000
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="water_quality",

    action_message=(
        "MARGINAL WATER QUALITY WARNING: "
        "Increase leaching irrigation by 15%"
    )
)


# =====================================================
# WATER-EC-03
# CRITICAL HIGH WATER SALINITY BLOCK
# =====================================================

rule = create_rule(

    db=db,

    name="Critical High Water Salinity",

    rule_code="WATER-EC-03",

    description=(
        "Critical irrigation water salinity"
    ),

    category_name="irrigation_quality",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="water_ec",

    operator=">",

    threshold_value=2000
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="water_quality",

    action_message=(
        "CRITICAL SALINE INJECTION BLOCKED: "
        "Stop using this water source immediately"
    )
)

# =====================================================
# SECTION 4
# NIGHT-SPECIFIC METABOLISM & GROWTH CONDITIONS
# =====================================================


create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="is_night",

    operator="==",

    text_value="True"
)

# =====================================================
# NIGHT-ENV-01
# OPTIMAL NIGHT CELL ELONGATION
# =====================================================

rule = create_rule(

    db=db,

    name="Night Elongation Threshold",

    rule_code="NIGHT-ENV-01",

    description=(
        "Optimal nighttime elongation "
        "conditions for internode growth"
    ),

    category_name="night_metabolism",

    severity_name="info"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="is_night",

    operator="between",

    value_1=20,

    value_2=26
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="night_humidity",

    operator="between",

    value_1=75,

    value_2=85
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="night_growth",

    action_message=(
        "OPTIMAL NIGHT CELL ELONGATION: "
        "Maximum internode growth and "
        "weight addition conditions detected."
    )
)

# =====================================================
# NIGHT-ENV-02
# HIGH RESPIRATION LOSS
# =====================================================

rule = create_rule(

    db=db,

    name="Night High Heat Internode Stalling",

    rule_code="NIGHT-ENV-02",

    description=(
        "High nighttime respiration stress"
    ),

    category_name="night_metabolism",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="is_night",

    operator=">",

    threshold_value=28
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="night_growth",

    action_message=(
        "HIGH RESPIRATION LOSS: "
        "The plant burns daytime photosynthetic "
        "energy in dark respiration. "
        "Run a light drip irrigation cycle "
        "to lower canopy micro-temperatures "
        "via evaporative cooling."
    )
)

# =====================================================
# NIGHT-ENV-03
# GROWTH STAGNATION
# =====================================================

rule = create_rule(

    db=db,

    name="Night Chill Shock",

    rule_code="NIGHT-ENV-03",

    description=(
        "Cold night metabolic slowdown"
    ),

    category_name="night_metabolism",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="is_night",

    operator="<",

    threshold_value=14
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="night_growth",

    action_message=(
        "GROWTH STAGNATION: "
        "Plant metabolism slows significantly. "
        "Maintain soil moisture near 75% "
        "to provide thermal buffering "
        "against cold shock."
    )
)

# =====================================================
# NIGHT-SOIL-01
# ROOT TRANSPIRATION BLOCK
# =====================================================

rule = create_rule(

    db=db,

    name="Night Oxygen Lock",

    rule_code="NIGHT-SOIL-01",

    description=(
        "Waterlogged cold-night root stress"
    ),

    category_name="night_metabolism",

    severity_name="critical"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="is_night",

    operator=">",

    threshold_value=80
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="night_soil_temperature",

    operator="<",

    threshold_value=18
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="night_growth",

    action_message=(
        "ROOT TRANSPIRATION BLOCK: "
        "Roots are restricted from absorbing "
        "basic elements under dark, "
        "waterlogged conditions. "
        "Enforce absolute night drainage compliance."
    )
)

from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.rule_engine.evaluator import (
    run_rule_engine
)

from app.rule_engine.context_engine import (
    build_sensor_context
)



# =====================================================
# STG1-ADV-02
# LOW LIGHT FUNGAL OUTBREAK
# =====================================================

rule = create_rule(

    db=db,

    name="Low Light Fungal Outbreak",

    rule_code="STG1-ADV-02",

    description=(
        "Low light and high humidity fungal outbreak risk"
    ),

    category_name="disease_risk",

    severity_name="warning",

    applicable_stage="Germination",

    min_day=0,

    max_day=45
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="humidity",

    operator=">",

    threshold_value=85
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="light_intensity",

    operator="<",

    threshold_value=20000
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="low_light_days",

    operator=">=",

    threshold_value=3
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="disease_management",

    action_message=(
        "Fungal Disease Probability = HIGH. "
        "Action: Schedule preventative foliar spray "
        "of Mancozeb 75 WP @ 2.5 g/L water "
        "(strictly during 5 AM – 9 AM window)."
    )
)


# =====================================================
# STG1-ADV-03
# EARLY SHOOT BORER KILL
# =====================================================

rule = create_rule(

    db=db,

    name="Early Shoot Borer Kill",

    rule_code="STG1-ADV-03",

    description=(
        "Early shoot borer attack risk"
    ),

    category_name="pest_risk",

    severity_name="critical",

    applicable_stage="Germination",

    min_day=0,

    max_day=45
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="current_day",

    operator="<=",

    threshold_value=45
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="temperature",

    operator="between",

    value_1=26,

    value_2=34
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="dead_hearts",

    operator="==",

    text_value="True"
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="pest_management",

    action_message=(
        "Pest Threat = CRITICAL "
        "(Early Shoot Borer Attack). "
        "Action: Apply Chlorantraniliprole "
        "18.5 SC @ 0.4 ml/L water "
        "at the plant base."
    )
)


# =====================================================
# STG1-ADV-04
# TERMITE GROUND CONTROL
# =====================================================

rule = create_rule(

    db=db,

    name="Termite Ground Control",

    rule_code="STG1-ADV-04",

    description=(
        "Termite attack risk during dry soil conditions"
    ),

    category_name="pest_risk",

    severity_name="warning",

    applicable_stage="Germination",

    min_day=0,

    max_day=45
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_moisture",

    operator="<",

    threshold_value=60
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_tem",

    operator=">",

    threshold_value=28
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="pest_management",

    action_message=(
        "Pest Threat = HIGH RISK "
        "(Termites). "
        "Action: Inject Fipronil 5 SC "
        "@ 2 ml/L water into rows "
        "to protect young roots."
    )
)


# =====================================================
# STG1-ADV-05
# PLANT POPULATION CORRECTION
# =====================================================

rule = create_rule(

    db=db,

    name="Plant Population Correction",

    rule_code="STG1-ADV-05",

    description=(
        "Poor germination population correction"
    ),

    category_name="crop_management",

    severity_name="warning",

    applicable_stage="Germination",

    min_day=15,

    max_day=15
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="current_day",

    operator="==",

    threshold_value=15
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="germination_count",

    operator="<",

    threshold_value=85
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="crop_management",

    action_message=(
        "Management Action = MANDATORY GAP FILLING. "
        "Fill blank spaces within next 7 days "
        "to maintain optimum tillering nodes per acre."
    )
)


# =====================================================
# HIST-HUM-01
# PROLONGED HIGH HUMIDITY DISEASE RISK
# =====================================================

rule = create_rule(

    db=db,

    name="Prolonged High Humidity Disease Risk",

    rule_code="HIST-HUM-01",

    description=(
        "Humidity remained above 85 percent "
        "for 48 continuous hours"
    ),

    category_name="weather_safety",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="humidity",

    operator="DURATION_ABOVE",

    threshold_value=85,

    duration_hours=48
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="disease_risk",

    action_message=(
        "HIGH FUNGAL PRESSURE: "
        "Humidity remained above 85% "
        "for 48 continuous hours."
    )
)


# =====================================================
# HIST-SM-01
# WATERLOGGING TREND
# =====================================================

rule = create_rule(

    db=db,

    name="Waterlogging Trend",

    rule_code="HIST-SM-01",

    description=(
        "Average soil moisture "
        "above safe threshold"
    ),

    category_name="irrigation_management",

    severity_name="warning"
)

create_condition(

    db=db,

    rule_id=rule.id,

    parameter_name="soil_moisture_avg_24h",

    operator="AVERAGE_ABOVE",

    threshold_value=90
)

create_action(

    db=db,

    rule_id=rule.id,

    action_type="irrigation_status",

    action_message=(
        "WATERLOGGING TREND DETECTED: "
        "Average soil moisture remained high "
        "over the last 24 hours."
    )
)


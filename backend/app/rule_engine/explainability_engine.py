def build_trigger_reason(

    condition,

    sensor_value
):

    return {

        "parameter": condition.parameter_name,

        "actual_value": sensor_value,

        "operator": condition.operator,

        "threshold": condition.threshold_value,

        "value_1": condition.value_1,

        "value_2": condition.value_2
    }
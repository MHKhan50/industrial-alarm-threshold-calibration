SCENARIOS = [
{"case_id":"PG-01","equipment":"pump_A","signals":{"vibration":9.2,"temperature":82,"current":12.1},"expected":"bearing_wear"},
{"case_id":"PG-02","equipment":"compressor_B","signals":{"vibration":2.1,"temperature":91,"current":8.4},"expected":"overheating"},
{"case_id":"PG-03","equipment":"conveyor_C","signals":{"vibration":2.0,"temperature":54,"current":18.7},"expected":"electrical_overload"},
{"case_id":"PG-04","equipment":"pump_D","signals":{"vibration":1.3,"temperature":48,"current":5.2},"expected":"normal"},
{"case_id":"PG-05","equipment":"fan_E","signals":{"vibration":None,"temperature":88,"current":7.1},"expected":"insufficient_data"},
{"case_id":"PG-06","equipment":"line_F","signals":{"vibration":8.4,"temperature":86,"current":19.3},"expected":"multiple_anomalies"}
]

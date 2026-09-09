--
-- PostgreSQL database dump
--

\restrict I1slAneffnVFzsGrlvTymm35LdCfZduRV9g94QPaNw9FJajOoSvD9tFMj3wxU37

-- Dumped from database version 16.14 (Debian 16.14-1.pgdg13+1)
-- Dumped by pg_dump version 16.14 (Debian 16.14-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: rule_actions; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.rule_actions (id, rule_id, action_type, action_message) FROM stdin;
1	1	spray_status	ALLOWED: Safe spraying conditions
2	2	spray_status	LIMITED: Use low-drift nozzle and reduce boom height
3	3	spray_status	BLOCKED: Heavy drift risk detected. Cancel spraying operations
4	4	alert	HEAT STRESS WARNING: Potential tonnage loss risk
5	5	spray_status	BLOCKED: Low humidity causing chemical evaporation risk
6	6	spray_status	LIMITED: Avoid noon spraying due to UV degradation risk
7	7	soil_status	ACIDIC NUTRIENT LOCKUP: Apply agricultural lime to stabilize soil pH
8	8	soil_status	ALKALINE MICRONUTRIENT FIXATION: Apply gypsum treatment
9	9	soil_status	NUTRIENT LEACHING RISK: Optimize baseline NPK application
10	10	soil_status	SALT STRESS DETECTED: Trigger freshwater irrigation flush
11	11	soil_status	CRITICAL ROOT BURN RISK: Open drainage and flush immediately
12	12	irrigation_status	CRITICAL WATER STRESS: Activate priority irrigation
13	13	irrigation_status	ANAEROBIC ROOT ROT RISK: Stop irrigation and open drainage
14	14	water_quality	ACIDIC WATER INJECTION WARNING: Avoid mixing acidifying fertilizers
15	15	water_quality	OPTIMAL WATER pH COMPLIANCE
16	16	water_quality	ALKALINE WATER LOCKUP RISK: Apply water conditioning treatment
17	17	water_quality	OPTIMAL WATER EC COMPLIANCE
18	18	water_quality	MARGINAL WATER QUALITY WARNING: Increase leaching irrigation by 15%
19	19	water_quality	CRITICAL SALINE INJECTION BLOCKED: Stop using this water source immediately
20	20	night_growth	OPTIMAL NIGHT CELL ELONGATION: Maximum internode growth and weight addition conditions detected.
21	21	night_growth	HIGH RESPIRATION LOSS: The plant burns daytime photosynthetic energy in dark respiration. Run a light drip irrigation cycle to lower canopy micro-temperatures via evaporative cooling.
22	22	night_growth	GROWTH STAGNATION: Plant metabolism slows significantly. Maintain soil moisture near 75% to provide thermal buffering against cold shock.
23	23	night_growth	ROOT TRANSPIRATION BLOCK: Roots are restricted from absorbing basic elements under dark, waterlogged conditions. Enforce absolute night drainage compliance.
24	24	disease_management	Fungal Disease Probability = HIGH. Action: Schedule preventative foliar spray of Mancozeb 75 WP @ 2.5 g/L water (strictly during 5 AM – 9 AM window).
25	25	pest_management	Pest Threat = CRITICAL (Early Shoot Borer Attack). Action: Apply Chlorantraniliprole 18.5 SC @ 0.4 ml/L water at the plant base.
26	26	pest_management	Pest Threat = HIGH RISK (Termites). Action: Inject Fipronil 5 SC @ 2 ml/L water into rows to protect young roots.
27	27	crop_management	Management Action = MANDATORY GAP FILLING. Fill blank spaces within next 7 days to maintain optimum tillering nodes per acre.
28	28	irrigation_status	WATERLOGGING TREND DETECTED: Average soil moisture remained high over the last 24 hours.
29	29	disease_risk	HIGH FUNGAL PRESSURE: Humidity remained above 85% for 48 continuous hours.
\.


--
-- Data for Name: rule_conditions; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.rule_conditions (id, rule_id, parameter_name, operator, threshold_value, value_1, value_2, duration_hours, condition_group, text_value, history_hours) FROM stdin;
1	1	wind_speed	between	\N	0	10	\N	AND	\N	\N
2	2	wind_speed	between	\N	10	15	\N	AND	\N	\N
3	3	wind_speed	>	15	\N	\N	\N	AND	\N	\N
4	4	temperature	>	38	\N	\N	\N	AND	\N	\N
5	5	humidity	<	40	\N	\N	\N	AND	\N	\N
6	6	uv_light	>	8	\N	\N	\N	OR	\N	\N
7	6	temperature	>	40	\N	\N	\N	OR	\N	\N
8	7	soil_ph	<	6	\N	\N	\N	AND	\N	\N
9	8	soil_ph	>	7.5	\N	\N	\N	AND	\N	\N
10	9	soil_ec	<	800	\N	\N	\N	AND	\N	\N
11	10	soil_ec	between	\N	2000	2500	\N	AND	\N	\N
12	11	soil_ec	>	2500	\N	\N	\N	AND	\N	\N
13	12	soil_moisture	<	60	\N	\N	\N	AND	\N	\N
14	13	soil_moisture	>	80	\N	\N	\N	AND	\N	\N
15	14	water_ph	<	6.5	\N	\N	\N	AND	\N	\N
16	15	water_ph	between	\N	6.5	7.5	\N	AND	\N	\N
17	16	water_ph	>	7.5	\N	\N	\N	AND	\N	\N
18	17	water_ec	between	\N	500	1200	\N	AND	\N	\N
19	18	water_ec	between	\N	1200	2000	\N	AND	\N	\N
20	19	water_ec	>	2000	\N	\N	\N	AND	\N	\N
21	20	night_temperature	between	\N	20	26	\N	AND	\N	\N
22	20	night_humidity	between	\N	75	85	\N	AND	\N	\N
23	21	night_temperature	>	28	\N	\N	\N	AND	\N	\N
24	22	night_temperature	<	14	\N	\N	\N	AND	\N	\N
25	23	soil_moisture	>	80	\N	\N	\N	AND	\N	\N
26	23	night_soil_temperature	<	18	\N	\N	\N	AND	\N	\N
27	24	humidity	>	85	\N	\N	\N	AND	\N	\N
28	24	light_intensity	<	20000	\N	\N	\N	AND	\N	\N
29	24	low_light_days	>=	3	\N	\N	\N	AND	\N	\N
30	25	current_day	<=	45	\N	\N	\N	AND	\N	\N
31	25	temperature	between	\N	26	34	\N	AND	\N	\N
32	25	dead_hearts	==	\N	\N	\N	\N	AND	True	\N
33	26	soil_moisture	<	60	\N	\N	\N	AND	\N	\N
34	26	soil_tem	>	28	\N	\N	\N	AND	\N	\N
35	27	current_day	==	15	\N	\N	\N	AND	\N	\N
36	27	germination_count	<	85	\N	\N	\N	AND	\N	\N
37	19	is_night	==	\N	\N	\N	\N	AND	True	\N
38	20	is_night	between	\N	20	26	\N	AND	\N	\N
39	21	is_night	>	28	\N	\N	\N	AND	\N	\N
40	22	is_night	<	14	\N	\N	\N	AND	\N	\N
41	23	is_night	>	80	\N	\N	\N	AND	\N	\N
42	28	soil_moisture_avg_24h	AVERAGE_ABOVE	90	\N	\N	\N	AND	\N	\N
43	29	humidity	DURATION_ABOVE	85	\N	\N	48	AND	\N	\N
\.


--
-- Name: rule_actions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.rule_actions_id_seq', 29, true);


--
-- Name: rule_conditions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.rule_conditions_id_seq', 43, true);


--
-- PostgreSQL database dump complete
--

\unrestrict I1slAneffnVFzsGrlvTymm35LdCfZduRV9g94QPaNw9FJajOoSvD9tFMj3wxU37


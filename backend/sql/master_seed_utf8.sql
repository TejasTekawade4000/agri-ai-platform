--
-- PostgreSQL database dump
--

\restrict cFcmk3unGLmVdToXia1NQdybdwzyQMcY0Sv5GHxZiXEm3sn2zCBpQR3z4SWPFec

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
-- Data for Name: advisory_templates; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.advisory_templates (id, event_type, title_template, message_template) FROM stdin;
1	disease_risk	High Red Rot Risk	Humidity and temperature conditions are favorable for red rot disease. Recommended action: Apply fungicide before 9 AM.
\.


--
-- Data for Name: crops; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.crops (id, name, scientific_name, description, is_active) FROM stdin;
1	Sugarcane	\N	\N	\N
\.


--
-- Data for Name: crop_stage_templates; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.crop_stage_templates (id, crop_id, stage_name, start_day, end_day) FROM stdin;
\.


--
-- Data for Name: parameter_master; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.parameter_master (id, parameter_name, unit, description) FROM stdin;
1	temperature	┬░C	Atmospheric Temperature
2	humidity	%	Atmospheric Humidity
3	nitrogen	mg/kg	Nitrogen
4	phosphorus	mg/kg	Phosphorus
5	potassium	mg/kg	Potassium
6	soil_tem	┬░C	Soil Temperature
7	soil_moisture	%	Soil Moisture
8	soil_ec	uS/cm	Soil Electrical Conductivity
9	soil_ph	pH	Soil pH
10	wind_speed	km/h	Wind Speed
11	wind_angle	degree	Wind Angle
12	wind_direction	text	Wind Direction
13	rain_gauge	mm	Rainfall
14	uv_light	index	UV Light
\.


--
-- Data for Name: rule_categories; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.rule_categories (id, name, description) FROM stdin;
2	weather_safety	\N
3	soil_health	\N
4	irrigation_quality	\N
5	night_metabolism	\N
6	disease_risk	\N
7	pest_risk	\N
8	nutrient_management	\N
9	irrigation_management	\N
10	crop_management	Crop management rules
\.


--
-- Data for Name: severity_levels; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.severity_levels (id, level, description) FROM stdin;
2	info	\N
3	warning	\N
4	critical	\N
5	emergency	\N
\.


--
-- Name: advisory_templates_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.advisory_templates_id_seq', 1, true);


--
-- Name: crop_stage_templates_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.crop_stage_templates_id_seq', 1, false);


--
-- Name: crops_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.crops_id_seq', 1, true);


--
-- Name: parameter_master_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.parameter_master_id_seq', 14, true);


--
-- Name: rule_categories_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.rule_categories_id_seq', 10, true);


--
-- Name: severity_levels_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.severity_levels_id_seq', 5, true);


--
-- PostgreSQL database dump complete
--

\unrestrict cFcmk3unGLmVdToXia1NQdybdwzyQMcY0Sv5GHxZiXEm3sn2zCBpQR3z4SWPFec


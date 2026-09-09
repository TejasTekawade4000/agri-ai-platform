--
-- PostgreSQL database dump
--

\restrict LnVBNZ4okIqi25RAGdtMDgHhH5wefL26tJq2fLHGrJNF287a6K9yTU0Mtd2t6gf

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
-- Data for Name: rules; Type: TABLE DATA; Schema: public; Owner: agri_user
--

COPY public.rules (id, name, description, crop_id, category_id, severity_id, is_active, rule_code, stage_name, min_day, max_day, applicable_stage) FROM stdin;
1	Safe Wind Gate	Safe wind conditions for spraying operations	\N	2	2	t	GW-01	\N	\N	\N	\N
2	Drift Caution Gate	Moderate wind drift risk detected	\N	2	3	t	GW-02	\N	\N	\N	\N
3	Hard Wind Block	Unsafe heavy wind conditions	\N	2	4	t	GW-03	\N	\N	\N	\N
4	Heat Stress Warning	Critical daytime heat stress	\N	2	4	t	GW-05	\N	\N	\N	\N
5	Evaporation Block	Low humidity evaporation risk	\N	2	3	t	GW-06	\N	\N	\N	\N
6	Photodegradation Control	Extreme UV or sunlight exposure	\N	2	3	t	GW-08	\N	\N	\N	\N
7	Acidic Stress	Critical acidic soil stress	\N	3	3	t	SOIL-pH-01	\N	\N	\N	\N
8	Alkaline Stress	Critical alkaline soil stress	\N	3	3	t	SOIL-pH-02	\N	\N	\N	\N
9	Nutrient Deficiency Risk	Low soil EC causing nutrient leaching risk	\N	3	3	t	SOIL-EC-01	\N	\N	\N	\N
10	Salt Osmotic Stress	Moderate salt osmotic stress	\N	3	4	t	SOIL-EC-02	\N	\N	\N	\N
11	Critical Root Toxicity	Critical soil salinity toxicity	\N	3	4	t	SOIL-EC-03	\N	\N	\N	\N
12	Drought Drop	Critical low soil moisture	\N	9	4	t	SOIL-MOIS-01	\N	\N	\N	\N
13	Root Rot Suffocation	Excessive soil moisture causing root oxygen deficiency	\N	9	4	t	SOIL-MOIS-02	\N	\N	\N	\N
14	Critical Low Acidic Water	Critical acidic irrigation water	\N	4	3	t	WATER-pH-01	\N	\N	\N	\N
15	Optimal Water pH Compliance	Optimal irrigation water pH	\N	4	2	t	WATER-pH-02	\N	\N	\N	\N
16	Critical High Alkaline Water	Critical alkaline irrigation water	\N	4	3	t	WATER-pH-03	\N	\N	\N	\N
17	Optimal Water Salinity	Optimal irrigation water EC	\N	4	2	t	WATER-EC-01	\N	\N	\N	\N
18	Marginal Water Quality	Marginal irrigation water salinity	\N	4	3	t	WATER-EC-02	\N	\N	\N	\N
19	Critical High Water Salinity	Critical irrigation water salinity	\N	4	4	t	WATER-EC-03	\N	\N	\N	\N
20	Night Elongation Threshold	Optimal nighttime elongation conditions for internode growth	\N	5	2	t	NIGHT-ENV-01	\N	\N	\N	\N
21	Night High Heat Internode Stalling	High nighttime respiration stress	\N	5	3	t	NIGHT-ENV-02	\N	\N	\N	\N
22	Night Chill Shock	Cold night metabolic slowdown	\N	5	3	t	NIGHT-ENV-03	\N	\N	\N	\N
23	Night Oxygen Lock	Waterlogged cold-night root stress	\N	5	4	t	NIGHT-SOIL-01	\N	\N	\N	\N
24	Low Light Fungal Outbreak	Low light and high humidity fungal outbreak risk	\N	6	3	t	STG1-ADV-02	\N	0	45	Germination
25	Early Shoot Borer Kill	Early shoot borer attack risk	\N	7	4	t	STG1-ADV-03	\N	0	45	Germination
26	Termite Ground Control	Termite attack risk during dry soil conditions	\N	7	3	t	STG1-ADV-04	\N	0	45	Germination
27	Plant Population Correction	Poor germination population correction	\N	10	3	t	STG1-ADV-05	\N	15	15	Germination
28	Waterlogging Trend	Average soil moisture above safe threshold	\N	9	3	t	HIST-SM-01	\N	\N	\N	\N
29	Prolonged High Humidity Disease Risk	Humidity remained above 85 percent for 48 continuous hours	\N	2	3	t	HIST-HUM-01	\N	\N	\N	\N
\.


--
-- Name: rules_id_seq; Type: SEQUENCE SET; Schema: public; Owner: agri_user
--

SELECT pg_catalog.setval('public.rules_id_seq', 29, true);


--
-- PostgreSQL database dump complete
--

\unrestrict LnVBNZ4okIqi25RAGdtMDgHhH5wefL26tJq2fLHGrJNF287a6K9yTU0Mtd2t6gf


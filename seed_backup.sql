--
-- PostgreSQL database dump
--

-- Dumped from database version 17.5 (Ubuntu 17.5-0ubuntu0.25.04.1)
-- Dumped by pg_dump version 17.5 (Ubuntu 17.5-0ubuntu0.25.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: compras; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.compras (
    id integer NOT NULL,
    producto character varying(255) NOT NULL,
    proveedor character varying(250) NOT NULL,
    cantidad integer NOT NULL,
    precio numeric(10,2) NOT NULL,
    total numeric(10,2) GENERATED ALWAYS AS (((cantidad)::numeric * precio)) STORED,
    fecha_compra timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.compras OWNER TO postgres;

--
-- Name: compras_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.compras_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.compras_id_seq OWNER TO postgres;

--
-- Name: compras_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.compras_id_seq OWNED BY public.compras.id;


--
-- Name: devoluciones; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.devoluciones (
    id_devolucion integer NOT NULL,
    id_venta character varying(50) NOT NULL,
    nombre_cliente character varying(100) NOT NULL,
    producto_devuelto character varying(50) NOT NULL,
    cantidad_devuelta integer NOT NULL,
    razon_devolucion character varying(50) NOT NULL,
    detalles_adicionales text,
    fecha_devolucion date NOT NULL,
    fecha_registro timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.devoluciones OWNER TO postgres;

--
-- Name: devoluciones_id_devolucion_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.devoluciones_id_devolucion_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.devoluciones_id_devolucion_seq OWNER TO postgres;

--
-- Name: devoluciones_id_devolucion_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.devoluciones_id_devolucion_seq OWNED BY public.devoluciones.id_devolucion;


--
-- Name: productoss; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.productoss (
    id_producto integer NOT NULL,
    nombre character varying(100) NOT NULL,
    precio numeric(10,2) NOT NULL,
    caducidad date NOT NULL,
    stock integer NOT NULL,
    ubicacion character varying(100) NOT NULL
);


ALTER TABLE public.productoss OWNER TO postgres;

--
-- Name: productoss_id_producto_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.productoss_id_producto_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.productoss_id_producto_seq OWNER TO postgres;

--
-- Name: productoss_id_producto_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.productoss_id_producto_seq OWNED BY public.productoss.id_producto;


--
-- Name: proveedores; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.proveedores (
    id_proveedor integer NOT NULL,
    nombre character varying(255) NOT NULL,
    telefono character varying(20) NOT NULL,
    empresa character varying(255) NOT NULL
);


ALTER TABLE public.proveedores OWNER TO postgres;

--
-- Name: proveedores_id_proveedor_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.proveedores_id_proveedor_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.proveedores_id_proveedor_seq OWNER TO postgres;

--
-- Name: proveedores_id_proveedor_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.proveedores_id_proveedor_seq OWNED BY public.proveedores.id_proveedor;


--
-- Name: soporte_tecnico; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.soporte_tecnico (
    id_soporte integer NOT NULL,
    nombre_cliente character varying(100) NOT NULL,
    correo_electronico character varying(100) NOT NULL,
    numero_telefono character varying(20),
    descripcion_problema text NOT NULL,
    categoria_problema character varying(50) NOT NULL,
    urgencia character varying(10) NOT NULL,
    archivo_adjunto bytea,
    nombre_archivo character varying(255),
    fecha_registro timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    estado character varying(20) DEFAULT 'Pendiente'::character varying
);


ALTER TABLE public.soporte_tecnico OWNER TO postgres;

--
-- Name: soporte_tecnico_id_soporte_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.soporte_tecnico_id_soporte_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.soporte_tecnico_id_soporte_seq OWNER TO postgres;

--
-- Name: soporte_tecnico_id_soporte_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.soporte_tecnico_id_soporte_seq OWNED BY public.soporte_tecnico.id_soporte;


--
-- Name: vendedores; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.vendedores (
    id_vendedor integer NOT NULL,
    nombre character varying(100) NOT NULL,
    correo character varying(100) NOT NULL,
    "contraseña" character varying(100) NOT NULL,
    rol character varying(20) DEFAULT 'vendedor'::character varying NOT NULL
);


ALTER TABLE public.vendedores OWNER TO postgres;

--
-- Name: vendedores_id_vendedor_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.vendedores_id_vendedor_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.vendedores_id_vendedor_seq OWNER TO postgres;

--
-- Name: vendedores_id_vendedor_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.vendedores_id_vendedor_seq OWNED BY public.vendedores.id_vendedor;


--
-- Name: ventas; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.ventas (
    id_venta integer NOT NULL,
    vendedor character varying(100) NOT NULL,
    fechayhora timestamp without time zone DEFAULT now(),
    productos text NOT NULL,
    total numeric(10,2) DEFAULT 0 NOT NULL,
    estado character varying(20) DEFAULT 'completada'::character varying,
    CONSTRAINT check_estado_valid CHECK (((estado)::text = ANY ((ARRAY['completada'::character varying, 'cancelada'::character varying, 'pendiente'::character varying])::text[]))),
    CONSTRAINT check_total_positive CHECK ((total >= (0)::numeric))
);


ALTER TABLE public.ventas OWNER TO postgres;

--
-- Name: ventas_id_venta_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.ventas_id_venta_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.ventas_id_venta_seq OWNER TO postgres;

--
-- Name: ventas_id_venta_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.ventas_id_venta_seq OWNED BY public.ventas.id_venta;


--
-- Name: compras id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.compras ALTER COLUMN id SET DEFAULT nextval('public.compras_id_seq'::regclass);


--
-- Name: devoluciones id_devolucion; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.devoluciones ALTER COLUMN id_devolucion SET DEFAULT nextval('public.devoluciones_id_devolucion_seq'::regclass);


--
-- Name: productoss id_producto; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productoss ALTER COLUMN id_producto SET DEFAULT nextval('public.productoss_id_producto_seq'::regclass);


--
-- Name: proveedores id_proveedor; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.proveedores ALTER COLUMN id_proveedor SET DEFAULT nextval('public.proveedores_id_proveedor_seq'::regclass);


--
-- Name: soporte_tecnico id_soporte; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.soporte_tecnico ALTER COLUMN id_soporte SET DEFAULT nextval('public.soporte_tecnico_id_soporte_seq'::regclass);


--
-- Name: vendedores id_vendedor; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vendedores ALTER COLUMN id_vendedor SET DEFAULT nextval('public.vendedores_id_vendedor_seq'::regclass);


--
-- Name: ventas id_venta; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ventas ALTER COLUMN id_venta SET DEFAULT nextval('public.ventas_id_venta_seq'::regclass);


--
-- Data for Name: compras; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.compras (id, producto, proveedor, cantidad, precio, fecha_compra) FROM stdin;
1	Manzana Orgánica	AgroFrescura S.A.	50	0.90	2025-08-26 19:49:42.091462
2	Pera D'Or	Fruticola del Norte	40	1.10	2025-08-26 19:49:42.091462
3	Plátano Cavendish	Alimentos Naturales Ltda.	80	0.60	2025-08-26 19:49:42.091462
4	Naranja Valencia	Directo del Campo	60	0.85	2025-08-26 19:49:42.091462
5	Limón Tahití	Farms y Frutas	35	0.70	2025-08-26 19:49:42.091462
6	Melón Galia	Verde y Vivo	20	3.00	2025-08-26 19:49:42.091462
7	Sandía Crimson	El Huerto Orgánico	15	3.50	2025-08-26 19:49:42.091462
8	Uva Thompson	Sabor Campestre	45	1.90	2025-08-26 19:49:42.091462
9	Fresa de Jardín	Distribuidora Agro	55	2.70	2025-08-26 19:49:42.091462
10	Mango Ataulfo	La Frutería Moderna	30	2.40	2025-08-26 19:49:42.091462
11	Kiwi Verde	Campo y Vida	25	1.50	2025-08-26 19:49:42.091462
12	Papaya Maradol	Delicias Naturales	30	2.10	2025-08-26 19:49:42.091462
13	Piña Gold	Finca Orgánica	40	2.70	2025-08-26 19:49:42.091462
14	Coco Fresco	Productos del Valle	50	1.90	2025-08-26 19:49:42.091462
15	Granada Hassan	Agro Suministros	20	2.30	2025-08-26 19:49:42.091462
\.


--
-- Data for Name: devoluciones; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.devoluciones (id_devolucion, id_venta, nombre_cliente, producto_devuelto, cantidad_devuelta, razon_devolucion, detalles_adicionales, fecha_devolucion, fecha_registro) FROM stdin;
1	1	Luis Ramírez	Manzana Orgánica	2	Daño en el producto	Manzanas con golpes	2025-08-02	2025-08-26 19:49:22.468593
2	3	Carolina Suárez	Naranja Valencia	1	Producto defectuoso	Naranja con corteza dañada	2025-08-04	2025-08-26 19:49:22.468593
3	5	Jorge Martínez	Sandía Crimson	1	Empaque en mal estado	Una sandía presentaba rasgaduras en la cáscara	2025-08-06	2025-08-26 19:49:22.468593
4	7	Ana Gómez	Fresa de Jardín	3	Producto deteriorado	Fresas con manchas negras	2025-08-08	2025-08-26 19:49:22.468593
5	8	María López	Mango Ataulfo	1	Problema de calidad	Mango con mal color	2025-08-09	2025-08-26 19:49:22.468593
6	9	Diego Pereira	Papaya Maradol	2	Falta de madurez	Se recibieron papayas poco maduras	2025-08-10	2025-08-26 19:49:22.468593
7	10	Laura Herrera	Piña Gold	1	Daño en tránsito	Piña con golpes por mal manejo	2025-08-11	2025-08-26 19:49:22.468593
8	11	Carlos Ruiz	Coco Fresco	2	Error en el pedido	Cocos con cáscara partida	2025-08-12	2025-08-26 19:49:22.468593
9	12	Sofía Delgado	Granada Hassan	1	Producto defectuoso	Granada con semillas dañadas	2025-08-13	2025-08-26 19:49:22.468593
10	13	Miguel Sánchez	Plátano Cavendish	4	Demora en entrega	Plátanos se deterioraron por la tardanza	2025-08-14	2025-08-26 19:49:22.468593
11	2	Sara Espinoza	Plátano Cavendish	5	Cambio de opinión	Cliente decidió cambiar por otra fruta	2025-08-03	2025-08-26 19:49:22.468593
12	4	Ricardo Morales	Melón Galia	1	Error en empaque	Melón con empaque incorrecto	2025-08-05	2025-08-26 19:49:22.468593
13	14	Patricia Vega	Uva Thompson	2	Falla en refrigeración	Uvas expuestas a temperaturas altas	2025-08-15	2025-08-26 19:49:22.468593
14	15	Andrés Ibáñez	Kiwi Verde	1	Transporte inadecuado	Kiwi con moretones	2025-08-16	2025-08-26 19:49:22.468593
15	6	Valeria Cruz	Uva Thompson	1	Producto no fresco	Se notó baja calidad en el lote	2025-08-07	2025-08-26 19:49:22.468593
\.


--
-- Data for Name: productoss; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.productoss (id_producto, nombre, precio, caducidad, stock, ubicacion) FROM stdin;
2	Pera D'Or	1.50	2025-11-01	150	Estante A2
3	Plátano Cavendish	0.80	2025-09-30	300	Estante A3
4	Naranja Valencia	1.00	2025-10-05	250	Estante B1
5	Limón Tahití	0.90	2025-10-20	180	Estante B2
6	Melón Galia	3.50	2025-12-01	100	Estante B3
7	Sandía Crimson	4.00	2025-09-25	90	Estante C1
8	Uva Thompson	2.20	2025-11-15	220	Estante C2
9	Fresa de Jardín	3.00	2025-09-28	160	Estante C3
10	Mango Ataulfo	2.80	2025-10-10	140	Estante D1
11	Kiwi Verde	1.80	2025-11-20	130	Estante D2
12	Papaya Maradol	2.50	2025-12-05	110	Estante D3
13	Piña Gold	3.00	2025-10-25	170	Estante E1
14	Coco Fresco	2.20	2025-11-05	190	Estante E2
15	Granada Hassan	2.70	2025-12-15	120	Estante E3
1	Manzana Orgánica	1.20	2025-10-15	199	Estante A1
\.


--
-- Data for Name: proveedores; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.proveedores (id_proveedor, nombre, telefono, empresa) FROM stdin;
1	Carlos Pérez	3101112233	AgroFrescura S.A.
2	María Rodríguez	3122223344	Fruticola del Norte
3	Juan Martínez	3133334455	Alimentos Naturales Ltda.
4	Laura García	3144445566	Directo del Campo
5	Andrés López	3155556677	Farms y Frutas
6	Patricia González	3166667788	Verde y Vivo
7	Sergio Ramírez	3177778899	El Huerto Orgánico
8	Natalia Torres	3188889900	Sabor Campestre
9	Jorge Sánchez	3199990011	Distribuidora Agro
10	Elena Castro	3101213141	La Frutería Moderna
11	Miguel Moreno	3121314151	Campo y Vida
12	Claudia Soto	3131415161	Delicias Naturales
13	Ricardo Vega	3141516171	Finca Orgánica
14	Silvia Peña	3151617181	Productos del Valle
15	Fernando Cruz	3161718191	Agro Suministros
\.


--
-- Data for Name: soporte_tecnico; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.soporte_tecnico (id_soporte, nombre_cliente, correo_electronico, numero_telefono, descripcion_problema, categoria_problema, urgencia, archivo_adjunto, nombre_archivo, fecha_registro, estado) FROM stdin;
1	Esteban Morales	esteban.morales@gmail.com	3151234567	No se pudo realizar el pedido en la plataforma	Pedido	Alta	\N	\N	2025-08-26 19:49:31.29259	Pendiente
2	Daniela Rojas	daniela.rojas@hotmail.com	3147654321	El ticket enviado no contiene los datos correctos	Ticket	Media	\N	\N	2025-08-26 19:49:31.29259	Pendiente
3	Gabriel Torres	gabriel.torres@gmail.com	3109876543	Problemas con la conexión al servidor	Conexión	Alta	\N	\N	2025-08-26 19:49:31.29259	Pendiente
4	Sofía Méndez	sofia.mendez@yahoo.com	3123456789	Error al enviar el correo electrónico	Email	Baja	\N	\N	2025-08-26 19:49:31.29259	Pendiente
5	Mariana Pinto	mariana.pinto@gmail.com	3181122334	La actualización del stock no se refleja	Inventario	Alta	\N	\N	2025-08-26 19:49:31.29259	Pendiente
6	Fernando Salas	fernando.salas@hotmail.com	3192233445	Problemas al generar el ticket de compra	Ticket	Media	\N	\N	2025-08-26 19:49:31.29259	Pendiente
7	Juliana Cruz	juliana.cruz@gmail.com	3155566778	La plataforma muestra error 500 al iniciar sesión	Autenticación	Alta	\N	\N	2025-08-26 19:49:31.29259	Pendiente
8	Ricardo Gómez	ricardo.gomez@yahoo.com	3166677889	El sistema no envía notificaciones	Notificaciones	Media	\N	\N	2025-08-26 19:49:31.29259	Pendiente
9	Isabel Romero	isabel.romero@gmail.com	3129988776	No se puede acceder a la sección de devoluciones	Acceso	Baja	\N	\N	2025-08-26 19:49:31.29259	Pendiente
10	Luis Figueroa	luis.figueroa@hotmail.com	3198877665	Retraso en la carga de productos	Rendimiento	Media	\N	\N	2025-08-26 19:49:31.29259	Pendiente
11	Cecilia Herrera	cecilia.herrera@gmail.com	3153344556	La información de la compra está incompleta	Datos	Alta	\N	\N	2025-08-26 19:49:31.29259	Pendiente
12	Oscar Jiménez	oscar.jimenez@yahoo.com	3112233445	Error al actualizar proveedor	Proveedor	Media	\N	\N	2025-08-26 19:49:31.29259	Pendiente
13	Verónica Díaz	veronica.diaz@gmail.com	3125566778	Problemas al registrar devoluciones	Devolución	Alta	\N	\N	2025-08-26 19:49:31.29259	Pendiente
14	Miguel Ángel	miguel.angel@hotmail.com	3136677889	El sistema se cuelga al generar reportes	Reporte	Alta	\N	\N	2025-08-26 19:49:31.29259	Pendiente
15	Andrea Castro	andrea.castro@gmail.com	3147788990	No se visualizan los datos en el dashboard	Interfaz	Media	\N	\N	2025-08-26 19:49:31.29259	Pendiente
\.


--
-- Data for Name: vendedores; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.vendedores (id_vendedor, nombre, correo, "contraseña", rol) FROM stdin;
1	Admin User	admin@example.com	0426	admin
2	Seller User	seller@example.com	0426	vendedor
\.


--
-- Data for Name: ventas; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.ventas (id_venta, vendedor, fechayhora, productos, total, estado) FROM stdin;
1	Seller User	2025-08-01 10:15:00	Manzana Orgánica (10), Pera D'Or (5)	19.50	completada
2	Seller User	2025-08-02 11:20:00	Plátano Cavendish (15)	12.00	completada
3	Seller User	2025-08-03 09:05:00	Naranja Valencia (8), Limón Tahití (4)	11.60	completada
4	Seller User	2025-08-04 14:30:00	Melón Galia (3)	10.50	cancelada
5	Seller User	2025-08-05 16:00:00	Sandía Crimson (2)	8.00	completada
6	Seller User	2025-08-06 12:45:00	Uva Thompson (7)	15.40	completada
7	Seller User	2025-08-07 15:10:00	Fresa de Jardín (9)	27.00	pendiente
8	Seller User	2025-08-08 10:30:00	Mango Ataulfo (6), Kiwi Verde (4)	24.00	completada
9	Seller User	2025-08-09 13:00:00	Papaya Maradol (5)	12.50	completada
10	Seller User	2025-08-10 11:50:00	Piña Gold (4)	12.00	completada
11	Seller User	2025-08-11 08:40:00	Coco Fresco (10)	22.00	cancelada
12	Seller User	2025-08-12 17:25:00	Granada Hassan (3)	8.10	completada
13	Seller User	2025-08-13 09:55:00	Manzana Orgánica (5), Plátano Cavendish (10)	14.00	completada
14	Seller User	2025-08-14 14:05:00	Fresa de Jardín (8), Uva Thompson (6)	37.20	pendiente
15	Seller User	2025-08-15 16:35:00	Mango Ataulfo (7), Kiwi Verde (5)	28.60	completada
16	Seller User	2025-08-26 20:06:34.608364	Manzana Orgánica (1)	1.20	completada
\.


--
-- Name: compras_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.compras_id_seq', 15, true);


--
-- Name: devoluciones_id_devolucion_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.devoluciones_id_devolucion_seq', 15, true);


--
-- Name: productoss_id_producto_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.productoss_id_producto_seq', 15, true);


--
-- Name: proveedores_id_proveedor_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.proveedores_id_proveedor_seq', 15, true);


--
-- Name: soporte_tecnico_id_soporte_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.soporte_tecnico_id_soporte_seq', 15, true);


--
-- Name: vendedores_id_vendedor_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.vendedores_id_vendedor_seq', 2, true);


--
-- Name: ventas_id_venta_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.ventas_id_venta_seq', 16, true);


--
-- Name: compras compras_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_pkey PRIMARY KEY (id);


--
-- Name: devoluciones devoluciones_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.devoluciones
    ADD CONSTRAINT devoluciones_pkey PRIMARY KEY (id_devolucion);


--
-- Name: productoss productoss_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productoss
    ADD CONSTRAINT productoss_pkey PRIMARY KEY (id_producto);


--
-- Name: proveedores proveedores_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.proveedores
    ADD CONSTRAINT proveedores_pkey PRIMARY KEY (id_proveedor);


--
-- Name: soporte_tecnico soporte_tecnico_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.soporte_tecnico
    ADD CONSTRAINT soporte_tecnico_pkey PRIMARY KEY (id_soporte);


--
-- Name: vendedores vendedores_correo_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vendedores
    ADD CONSTRAINT vendedores_correo_key UNIQUE (correo);


--
-- Name: vendedores vendedores_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vendedores
    ADD CONSTRAINT vendedores_pkey PRIMARY KEY (id_vendedor);


--
-- Name: ventas ventas_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_pkey PRIMARY KEY (id_venta);


--
-- Name: TABLE compras; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.compras TO admin;


--
-- Name: TABLE devoluciones; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.devoluciones TO admin;


--
-- Name: TABLE productoss; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.productoss TO admin;


--
-- Name: TABLE proveedores; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.proveedores TO admin;


--
-- Name: TABLE soporte_tecnico; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.soporte_tecnico TO admin;


--
-- Name: TABLE vendedores; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.vendedores TO admin;


--
-- Name: TABLE ventas; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.ventas TO admin;


--
-- Name: SEQUENCE ventas_id_venta_seq; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT,USAGE ON SEQUENCE public.ventas_id_venta_seq TO admin;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: public; Owner: postgres
--

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public GRANT ALL ON TABLES TO admin;


--
-- PostgreSQL database dump complete
--


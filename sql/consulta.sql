use diabetes;

--Consultas por demografico específico de taxa de óbito

--consulta de taxa de óbito geral
SELECT
    COUNT(*) AS total_notificacoes,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n;

--consulta de taxa de óbito por diabetes
SELECT
    diabetes.descricao AS diabetes,
    COUNT(*) AS total_notificacoes,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n
JOIN dim_sim_nao_ignorado AS diabetes
    ON diabetes.id_codigo = n.diabetes
WHERE diabetes.id_codigo = '1'
GROUP BY diabetes.descricao;

--consulta de taxa de óbito por hipertensão

SELECT
    hipertensao.descricao AS hipertensao,
    COUNT(*) AS total_notificacoes,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n
JOIN dim_sim_nao_ignorado AS hipertensao
    ON hipertensao.id_codigo = n.hipertensa
WHERE hipertensao.id_codigo = '1'
GROUP BY hipertensao.descricao;

--Consulta de taxa de óbito sexo


SELECT
    sexo.descricao AS sexo,
    COUNT(*) AS total_notificacoes,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n
JOIN dim_sexo AS sexo
    ON sexo.id_sexo = n.cs_sexo
GROUP BY sexo.descricao
ORDER BY total_notificacoes DESC;

--Consuta por taxa de óbito por faixa etária

SELECT
    CASE
    WHEN idade_anos < 1 THEN '0-1 ano'
    WHEN idade_anos BETWEEN 1 AND 4 THEN '1-4 anos'
    WHEN idade_anos BETWEEN 5 AND 9 THEN '5-9 anos'
    WHEN idade_anos BETWEEN 10 AND 14 THEN '10-14 anos'
    WHEN idade_anos BETWEEN 15 AND 19 THEN '15-19 anos'
    WHEN idade_anos BETWEEN 20 AND 29 THEN '20-29 anos'
    WHEN idade_anos BETWEEN 30 AND 39 THEN '30-39 anos'
    WHEN idade_anos BETWEEN 40 AND 49 THEN '40-49 anos'
    WHEN idade_anos BETWEEN 50 AND 59 THEN '50-59 anos'
    WHEN idade_anos >= 60 THEN '60+ anos'
    ELSE 'Idade desconhecida'
    END AS faixa_etaria,
    COUNT(*) AS total_notificacoes,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n
GROUP BY faixa_etaria
ORDER BY MIN(idade_anos);

--Consulta de taxa de óbito por idade/sexos

SELECT
    CASE
    WHEN idade_anos < 1 THEN '0-1 ano'
    WHEN idade_anos BETWEEN 1 AND 4 THEN '1-4 anos'
    WHEN idade_anos BETWEEN 5 AND 9 THEN '5-9 anos'
    WHEN idade_anos BETWEEN 10 AND 14 THEN '10-14 anos'
    WHEN idade_anos BETWEEN 15 AND 19 THEN '15-19 anos'
    WHEN idade_anos BETWEEN 20 AND 29 THEN '20-29 anos'
    WHEN idade_anos BETWEEN 30 AND 39 THEN '30-39 anos'
    WHEN idade_anos BETWEEN 40 AND 49 THEN '40-49 anos'
    WHEN idade_anos BETWEEN 50 AND 59 THEN '50-59 anos'
    WHEN idade_anos >= 60 THEN '60+ anos'
    ELSE 'Idade desconhecida'
    END AS faixa_etaria,
    sexo.descricao AS sexo,
    COUNT(*) AS total_notificacoes,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n
JOIN dim_sexo AS sexo
    ON sexo.id_sexo = n.cs_sexo
WHERE n.idade_anos IS NOT NULL
GROUP BY faixa_etaria, sexo.descricao
ORDER BY MIN(n.idade_anos), sexo.descricao;

--Consulta de taxa de óbito por diabetes e hipertensão

SELECT
    hipertensao.descricao AS hipertensao,
    diabetes.descricao AS diabetes,
    COUNT(*) AS total_notificacoes,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n
JOIN dim_sim_nao_ignorado AS hipertensao
    ON hipertensao.id_codigo = n.hipertensa
JOIN dim_sim_nao_ignorado AS diabetes
    ON diabetes.id_codigo = n.diabetes
WHERE hipertensao.id_codigo = '1' and diabetes.id_codigo = '1'
GROUP BY hipertensao.descricao;

--Consulta de casos por mes

SELECT
    strftime('%Y', n.dt_notific) AS ano,
    CAST(strftime('%m', n.dt_notific) AS INTEGER) AS mes,
    COUNT(*) AS total_notificacoes
FROM notificacoes_dengue AS n
WHERE n.dt_notific IS NOT NULL
GROUP BY ano, mes
ORDER BY ano, mes;

--Consulta de casos por municipio

SELECT
    n.sg_uf_not AS uf_codigo,
    n.id_municip AS municipio_codigo_ibge,
    COUNT(*) AS total_casos,
    SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) AS obitos_pelo_agravo,
    ROUND(
        100.0 * SUM(CASE WHEN n.evolucao = '2' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS taxa_obito_pct
FROM notificacoes_dengue AS n
WHERE n.id_municip IS NOT NULL
  AND (n.classi_fin IS NULL OR n.classi_fin <> '5')
GROUP BY n.sg_uf_not, n.id_municip
ORDER BY total_casos DESC
LIMIT 20;
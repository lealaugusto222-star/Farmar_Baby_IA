-- ============================================================================
-- Farmar Baby - Script MySQL para Demonstração (MySQL Workbench)
-- Banco simplificado para demonstração (sem login, usuário ou senha).
-- ============================================================================

CREATE DATABASE IF NOT EXISTS farmar_baby_demo
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE farmar_baby_demo;

-- ----------------------------------------------------------------------------
-- 1. Locais de Atendimento
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS locais_atendimento (
    id_local INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    tipo ENUM('UBS', 'Maternidade', 'Clínica', 'Hospital') NOT NULL DEFAULT 'UBS',
    endereco VARCHAR(255) NOT NULL,
    telefone VARCHAR(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 2. Profissionais de Saúde
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS profissionais (
    id_profissional INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    especialidade VARCHAR(100) NOT NULL,
    registro_profissional VARCHAR(40) NOT NULL,
    id_local INT NULL,
    CONSTRAINT fk_profissional_local
        FOREIGN KEY (id_local) REFERENCES locais_atendimento(id_local)
        ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 3. Gestantes (Pacientes)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS gestantes (
    id_gestante INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    idade INT NOT NULL,
    telefone VARCHAR(30) NOT NULL,
    semanas_gestacao INT NOT NULL,
    risco ENUM('Baixo', 'Médio', 'Alto') NOT NULL DEFAULT 'Baixo',
    pressao_arterial VARCHAR(30) NOT NULL DEFAULT '110/70 mmHg',
    peso_kg DECIMAL(5,2) NOT NULL DEFAULT 65.00,
    id_profissional_responsavel INT NULL,
    observacoes TEXT NULL,
    CONSTRAINT fk_gestante_profissional
        FOREIGN KEY (id_profissional_responsavel) REFERENCES profissionais(id_profissional)
        ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 4. Consultas e Agenda
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS consultas (
    id_consulta INT AUTO_INCREMENT PRIMARY KEY,
    id_gestante INT NOT NULL,
    id_profissional INT NULL,
    id_local INT NULL,
    data_consulta DATE NOT NULL,
    horario TIME NOT NULL,
    tipo_consulta VARCHAR(120) NOT NULL,
    status ENUM('Agendada', 'Confirmada', 'Concluída', 'Cancelada') NOT NULL DEFAULT 'Agendada',
    CONSTRAINT fk_consulta_gestante
        FOREIGN KEY (id_gestante) REFERENCES gestantes(id_gestante)
        ON DELETE CASCADE,
    CONSTRAINT fk_consulta_profissional
        FOREIGN KEY (id_profissional) REFERENCES profissionais(id_profissional)
        ON DELETE SET NULL,
    CONSTRAINT fk_consulta_local
        FOREIGN KEY (id_local) REFERENCES locais_atendimento(id_local)
        ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 5. Alertas Clínicos
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS alertas (
    id_alerta INT AUTO_INCREMENT PRIMARY KEY,
    id_gestante INT NOT NULL,
    titulo VARCHAR(150) NOT NULL,
    descricao TEXT NOT NULL,
    prioridade ENUM('Baixa', 'Média', 'Alta') NOT NULL DEFAULT 'Média',
    criado_em DATE NOT NULL,
    resolvido TINYINT(1) NOT NULL DEFAULT 0,
    CONSTRAINT fk_alerta_gestante
        FOREIGN KEY (id_gestante) REFERENCES gestantes(id_gestante)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 6. Diário Gestacional (Registros de Acompanhamento)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS diario_gestacional (
    id_registro INT AUTO_INCREMENT PRIMARY KEY,
    id_gestante INT NOT NULL,
    data_registro DATE NOT NULL,
    humor VARCHAR(60) NOT NULL,
    sintomas VARCHAR(255) NULL,
    peso_kg DECIMAL(5,2) NULL,
    pressao_arterial VARCHAR(30) NULL,
    anotacoes TEXT NULL,
    CONSTRAINT fk_diario_gestante
        FOREIGN KEY (id_gestante) REFERENCES gestantes(id_gestante)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- DADOS DE DEMONSTRAÇÃO
-- ============================================================================

INSERT INTO locais_atendimento (nome, tipo, endereco, telefone) VALUES
('UBS Central Materno-Infantil', 'UBS', 'Av. Brasil, 450 - Centro', '(11) 3321-1001'),
('Hospital Maternidade Vida', 'Maternidade', 'Rua das Flores, 120 - Jardim', '(11) 3321-2002'),
('Clínica Cuidar Gestante', 'Clínica', 'Av. Paulista, 980 - Bela Vista', '(11) 3321-3003'),
('UBS Vila Esperança', 'UBS', 'Rua da Paz, 88 - Vila Esperança', '(11) 3321-4004');

INSERT INTO profissionais (nome, especialidade, registro_profissional, id_local) VALUES
('Dra. Mariana Costa', 'Obstetrícia', 'CRM-SP 145820', 2),
('Dr. Rafael Almeida', 'Ginecologia e Obstetrícia', 'CRM-SP 198432', 3),
('Enf. Camila Rocha', 'Enfermagem Obstétrica', 'COREN-SP 441290', 1);

INSERT INTO gestantes (nome, idade, telefone, semanas_gestacao, risco, pressao_arterial, peso_kg, id_profissional_responsavel, observacoes) VALUES
('Ana Paula Silva', 27, '(11) 98765-1101', 24, 'Baixo', '110/70 mmHg', 64.50, 1, 'Pré-natal em dia, sem intercorrências.'),
('Beatriz Santos', 31, '(11) 98765-1102', 32, 'Médio', '130/85 mmHg', 72.30, 1, 'Monitoramento semanal de pressão arterial.'),
('Camila Oliveira', 24, '(11) 98765-1103', 16, 'Baixo', '115/75 mmHg', 59.80, 3, 'Suplementação de ácido fólico e ferro.'),
('Daniela Souza', 35, '(11) 98765-1104', 36, 'Alto', '140/90 mmHg', 78.40, 2, 'Acompanhamento intensivo por hipertensão gestacional.'),
('Eduarda Pereira', 29, '(11) 98765-1105', 20, 'Baixo', '110/70 mmHg', 63.00, 3, 'Ultrassonografia morfológica agendada.');

INSERT INTO consultas (id_gestante, id_profissional, id_local, data_consulta, horario, tipo_consulta, status) VALUES
(1, 1, 2, CURDATE(), '09:00:00', 'Pré-natal de Rotina', 'Confirmada'),
(2, 1, 2, CURDATE(), '10:30:00', 'Avaliação de Pressão Arterial', 'Agendada'),
(3, 3, 1, DATE_ADD(CURDATE(), INTERVAL 2 DAY), '14:00:00', 'Consulta de Enfermagem Obstétrica', 'Agendada'),
(4, 2, 3, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '08:30:00', 'Retorno Alto Risco', 'Confirmada'),
(5, 3, 1, DATE_ADD(CURDATE(), INTERVAL 5 DAY), '15:30:00', 'Ultrassonografia Morfológica', 'Agendada');

INSERT INTO alertas (id_gestante, titulo, descricao, prioridade, criado_em, resolvido) VALUES
(4, 'Pressão arterial elevada', 'Medição de 140/90 mmHg registrada no acompanhamento.', 'Alta', CURDATE(), 0),
(2, 'Monitoramento de pressão', 'Pressão limítrofe (130/85 mmHg) — acompanhar evolução.', 'Média', CURDATE(), 0),
(5, 'Exame morfológico próximo', 'Confirmar preparo e horário da ultrassonografia.', 'Baixa', DATE_SUB(CURDATE(), INTERVAL 1 DAY), 0);

INSERT INTO diario_gestacional (id_gestante, data_registro, humor, sintomas, peso_kg, pressao_arterial, anotacoes) VALUES
(1, CURDATE(), 'Disposta', 'Nenhum sintoma relevante', 64.50, '110/70 mmHg', 'Caminhada leve pela manhã.'),
(2, CURDATE(), 'Cansada', 'Leve inchaço nos pés', 72.30, '130/85 mmHg', 'Repouso com pernas elevadas à noite.'),
(4, CURDATE(), 'Preocupada', 'Dor de cabeça leve', 78.40, '140/90 mmHg', 'Orientada a manter medição diária.');

-- ============================================================================
-- AMOSTRA AMPLIADA DE DEMONSTRAÇÃO
-- Os 98 registros pré-natais e os 19 pares mãe/bebê abaixo são sintéticos.
-- Não representam pessoas, medições ou recomendações clínicas reais.
-- ============================================================================

CREATE TABLE IF NOT EXISTS pacientes_pos_parto_demo (
    id_mae INT AUTO_INCREMENT PRIMARY KEY,
    codigo_demo VARCHAR(30) NOT NULL UNIQUE,
    nome VARCHAR(150) NOT NULL,
    idade INT NOT NULL,
    telefone VARCHAR(30) NOT NULL,
    data_parto DATE NOT NULL,
    risco_acompanhamento ENUM('Baixo', 'Médio', 'Alto') NOT NULL DEFAULT 'Baixo',
    observacoes TEXT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS bebes_demo (
    id_bebe INT AUTO_INCREMENT PRIMARY KEY,
    codigo_demo VARCHAR(30) NOT NULL UNIQUE,
    id_mae INT NOT NULL,
    nome_referencia VARCHAR(160) NOT NULL,
    data_nascimento DATE NOT NULL,
    sexo ENUM('Feminino', 'Masculino', 'Não informado') NOT NULL,
    peso_nascimento_kg DECIMAL(4,2) NOT NULL,
    semanas_gestacao_nascimento TINYINT UNSIGNED NOT NULL,
    alimentacao_declarada VARCHAR(120) NOT NULL,
    observacoes TEXT NULL,
    CONSTRAINT fk_bebe_demo_mae
        FOREIGN KEY (id_mae) REFERENCES pacientes_pos_parto_demo(id_mae)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS alertas_neonatais_demo (
    id_alerta INT AUTO_INCREMENT PRIMARY KEY,
    codigo_demo VARCHAR(40) NOT NULL UNIQUE,
    id_bebe INT NOT NULL,
    titulo VARCHAR(150) NOT NULL,
    descricao TEXT NOT NULL,
    prioridade ENUM('Baixa', 'Média', 'Alta') NOT NULL DEFAULT 'Baixa',
    criado_em DATE NOT NULL,
    resolvido TINYINT(1) NOT NULL DEFAULT 0,
    CONSTRAINT fk_alerta_neonatal_demo_bebe
        FOREIGN KEY (id_bebe) REFERENCES bebes_demo(id_bebe)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS conteudos_educativos_demo (
    id_conteudo INT AUTO_INCREMENT PRIMARY KEY,
    codigo_conteudo VARCHAR(40) NOT NULL UNIQUE,
    publico ENUM('Gestação', 'Pós-parto', 'Bebê') NOT NULL,
    trimestre_alvo TINYINT UNSIGNED NULL,
    risco_alvo VARCHAR(12) NULL,
    dias_min SMALLINT UNSIGNED NULL,
    dias_max SMALLINT UNSIGNED NULL,
    titulo VARCHAR(180) NOT NULL,
    orientacao TEXT NOT NULL,
    fonte VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS recursos_organizacoes_demo (
    id_recurso INT AUTO_INCREMENT PRIMARY KEY,
    codigo_recurso VARCHAR(40) NOT NULL UNIQUE,
    organizacao VARCHAR(180) NOT NULL,
    publico ENUM('Gestação', 'Pós-parto', 'Bebê', 'Todos') NOT NULL,
    finalidade TEXT NOT NULL,
    contato VARCHAR(180) NOT NULL,
    fonte VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Uma sequência temporária permite gerar amostras sem depender de IDs fixos.
DROP TEMPORARY TABLE IF EXISTS tmp_demo_numeros;
CREATE TEMPORARY TABLE tmp_demo_numeros (
    n INT NOT NULL PRIMARY KEY
);

INSERT INTO tmp_demo_numeros (n)
SELECT dezenas.d * 10 + unidades.d + 1
FROM (
    SELECT 0 AS d UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL
    SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL
    SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9
) AS dezenas
CROSS JOIN (
    SELECT 0 AS d UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL
    SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL
    SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9
) AS unidades
WHERE dezenas.d * 10 + unidades.d < 98;

DROP TEMPORARY TABLE IF EXISTS tmp_demo_prenatal;
CREATE TEMPORARY TABLE tmp_demo_prenatal AS
SELECT
    perfil.*,
    CASE
        WHEN perfil.n <= 33 THEN 5 + MOD(perfil.n - 1, 9)
        WHEN perfil.n <= 66 THEN 14 + MOD(perfil.n - 34, 14)
        ELSE 28 + MOD(perfil.n - 67, 13)
    END AS semanas_gestacao
FROM (
    SELECT
        n,
        CONCAT('DEMO-PRE-', LPAD(n, 3, '0')) AS codigo_demo,
        CONCAT(
            CASE MOD(FLOOR((n - 1) / 7), 14)
                WHEN 0 THEN 'Ana Clara'
                WHEN 1 THEN 'Beatriz'
                WHEN 2 THEN 'Camila'
                WHEN 3 THEN 'Daniela'
                WHEN 4 THEN 'Eduarda'
                WHEN 5 THEN 'Fernanda'
                WHEN 6 THEN 'Gabriela'
                WHEN 7 THEN 'Helena'
                WHEN 8 THEN 'Isabela'
                WHEN 9 THEN 'Júlia'
                WHEN 10 THEN 'Larissa'
                WHEN 11 THEN 'Mariana'
                WHEN 12 THEN 'Natália'
                ELSE 'Rafaela'
            END,
            ' ',
            CASE MOD(n - 1, 7)
                WHEN 0 THEN 'Alves'
                WHEN 1 THEN 'Batista'
                WHEN 2 THEN 'Carvalho'
                WHEN 3 THEN 'Dias'
                WHEN 4 THEN 'Freitas'
                WHEN 5 THEN 'Gomes'
                ELSE 'Lima'
            END
        ) AS nome,
        18 + MOD(n * 7, 25) AS idade,
        CONCAT(
            '(11) 9', LPAD(1000 + n, 4, '0'), '-',
            LPAD(1000 + MOD(n * 37, 8999), 4, '0')
        ) AS telefone,
        CASE
            WHEN MOD(n, 19) = 0 THEN 'Alto'
            WHEN MOD(n, 4) = 0 THEN 'Médio'
            ELSE 'Baixo'
        END AS risco,
        CASE
            WHEN MOD(n, 19) = 0 THEN CONCAT(
                140 + MOD(n, 11), '/', 90 + MOD(n, 7), ' mmHg'
            )
            WHEN MOD(n, 4) = 0 THEN CONCAT(
                125 + MOD(n, 11), '/', 80 + MOD(n, 9), ' mmHg'
            )
            ELSE CONCAT(
                105 + MOD(n, 16), '/', 65 + MOD(n, 12), ' mmHg'
            )
        END AS pressao_arterial,
        ROUND(50 + MOD(n * 137, 420) / 10, 1) AS peso_kg,
        MOD(n - 1, 3) + 1 AS id_profissional_responsavel
    FROM tmp_demo_numeros
) AS perfil;

INSERT INTO gestantes (
    nome,
    idade,
    telefone,
    semanas_gestacao,
    risco,
    pressao_arterial,
    peso_kg,
    id_profissional_responsavel,
    observacoes
)
SELECT
    amostra.nome,
    amostra.idade,
    amostra.telefone,
    amostra.semanas_gestacao,
    amostra.risco,
    amostra.pressao_arterial,
    amostra.peso_kg,
    amostra.id_profissional_responsavel,
    CONCAT(
        '[', amostra.codigo_demo, '] Registro sintético para demonstração. ',
        CASE
            WHEN amostra.semanas_gestacao <= 13 THEN
                'Primeiro trimestre: organizar dúvidas e próximos passos do pré-natal.'
            WHEN amostra.semanas_gestacao <= 27 THEN
                'Segundo trimestre: revisar com a equipe o calendário individual de consultas e exames.'
            ELSE
                'Terceiro trimestre: conversar com a equipe sobre plano de parto e maternidade de referência.'
        END,
        CASE
            WHEN amostra.risco = 'Alto' THEN
                ' Perfil demonstrativo sinalizado para revisão profissional.'
            WHEN amostra.risco = 'Médio' THEN
                ' Confirmar com a equipe o acompanhamento combinado.'
            ELSE
                ' Manter as consultas de pré-natal conforme orientação da equipe.'
        END
    )
FROM tmp_demo_prenatal AS amostra
WHERE NOT EXISTS (
    SELECT 1
    FROM gestantes AS existente
    WHERE existente.observacoes LIKE CONCAT('[', amostra.codigo_demo, ']%')
);

-- Consultas e diários sintéticos diversificam a agenda e os indicadores.
INSERT INTO consultas (
    id_gestante,
    id_profissional,
    id_local,
    data_consulta,
    horario,
    tipo_consulta,
    status
)
SELECT
    g.id_gestante,
    g.id_profissional_responsavel,
    COALESCE(p.id_local, 1),
    DATE_ADD(CURDATE(), INTERVAL MOD(amostra.n, 21) DAY),
    SEC_TO_TIME(28800 + MOD(amostra.n, 16) * 1800),
    CONCAT('Pré-natal demo ', amostra.codigo_demo),
    CASE WHEN MOD(amostra.n, 4) = 0 THEN 'Confirmada' ELSE 'Agendada' END
FROM tmp_demo_prenatal AS amostra
JOIN gestantes AS g
    ON g.observacoes LIKE CONCAT('[', amostra.codigo_demo, ']%')
LEFT JOIN profissionais AS p
    ON p.id_profissional = g.id_profissional_responsavel
WHERE NOT EXISTS (
    SELECT 1
    FROM consultas AS existente
    WHERE existente.id_gestante = g.id_gestante
      AND existente.tipo_consulta = CONCAT('Pré-natal demo ', amostra.codigo_demo)
);

INSERT INTO diario_gestacional (
    id_gestante,
    data_registro,
    humor,
    sintomas,
    peso_kg,
    pressao_arterial,
    anotacoes
)
SELECT
    g.id_gestante,
    DATE_SUB(CURDATE(), INTERVAL MOD(amostra.n, 15) DAY),
    CASE MOD(amostra.n, 5)
        WHEN 0 THEN 'Disposta'
        WHEN 1 THEN 'Tranquila'
        WHEN 2 THEN 'Cansada'
        WHEN 3 THEN 'Ansiosa'
        ELSE 'Bem'
    END,
    CASE
        WHEN amostra.semanas_gestacao <= 13 THEN
            CASE MOD(amostra.n, 3)
                WHEN 0 THEN 'Náusea leve (dado de demonstração)'
                WHEN 1 THEN 'Cansaço (dado de demonstração)'
                ELSE 'Sem sintoma informado (dado de demonstração)'
            END
        WHEN amostra.semanas_gestacao <= 27 THEN
            CASE MOD(amostra.n, 3)
                WHEN 0 THEN 'Azia (dado de demonstração)'
                WHEN 1 THEN 'Desconforto nas costas (dado de demonstração)'
                ELSE 'Sem sintoma informado (dado de demonstração)'
            END
        ELSE
            CASE MOD(amostra.n, 3)
                WHEN 0 THEN 'Sono irregular (dado de demonstração)'
                WHEN 1 THEN 'Inchaço relatado (dado de demonstração)'
                ELSE 'Sem sintoma informado (dado de demonstração)'
            END
    END,
    amostra.peso_kg,
    amostra.pressao_arterial,
    CONCAT(
        amostra.codigo_demo,
        ': registro inteiramente sintético; validar qualquer informação clínica com a equipe.'
    )
FROM tmp_demo_prenatal AS amostra
JOIN gestantes AS g
    ON g.observacoes LIKE CONCAT('[', amostra.codigo_demo, ']%')
WHERE NOT EXISTS (
    SELECT 1
    FROM diario_gestacional AS existente
    WHERE existente.id_gestante = g.id_gestante
      AND existente.anotacoes LIKE CONCAT(amostra.codigo_demo, ':%')
);

INSERT INTO alertas (
    id_gestante,
    titulo,
    descricao,
    prioridade,
    criado_em,
    resolvido
)
SELECT
    g.id_gestante,
    CONCAT('Revisão de acompanhamento ', amostra.codigo_demo),
    CONCAT(
        'Sinalização criada por dados sintéticos de demonstração. ',
        CASE
            WHEN amostra.risco = 'Alto' THEN
                'Revisar o plano de acompanhamento com o profissional responsável.'
            ELSE
                'Confirmar com a equipe o acompanhamento combinado para este perfil.'
        END,
        ' Não é diagnóstico nem substitui avaliação profissional.'
    ),
    CASE WHEN amostra.risco = 'Alto' THEN 'Alta' ELSE 'Média' END,
    CURDATE(),
    0
FROM tmp_demo_prenatal AS amostra
JOIN gestantes AS g
    ON g.observacoes LIKE CONCAT('[', amostra.codigo_demo, ']%')
WHERE amostra.risco IN ('Alto', 'Médio')
  AND NOT EXISTS (
      SELECT 1
      FROM alertas AS existente
      WHERE existente.id_gestante = g.id_gestante
        AND existente.titulo = CONCAT(
            'Revisão de acompanhamento ', amostra.codigo_demo
        )
  );

DROP TEMPORARY TABLE IF EXISTS tmp_demo_posparto;
CREATE TEMPORARY TABLE tmp_demo_posparto AS
SELECT
    n,
    CONCAT('DEMO-PUER-', LPAD(n, 3, '0')) AS codigo_mae,
    CONCAT('DEMO-BEBE-', LPAD(n, 3, '0')) AS codigo_bebe,
    CONCAT(
        CASE MOD(n - 1, 10)
            WHEN 0 THEN 'Aline'
            WHEN 1 THEN 'Bruna'
            WHEN 2 THEN 'Carolina'
            WHEN 3 THEN 'Débora'
            WHEN 4 THEN 'Elisa'
            WHEN 5 THEN 'Flávia'
            WHEN 6 THEN 'Joana'
            WHEN 7 THEN 'Luana'
            WHEN 8 THEN 'Mônica'
            ELSE 'Patrícia'
        END,
        ' ',
        CASE WHEN n <= 10 THEN 'Mendes' ELSE 'Nogueira' END
    ) AS nome,
    18 + MOD(n * 5, 20) AS idade,
    CONCAT(
        '(11) 92', LPAD(1000 + n, 4, '0'), '-',
        LPAD(1000 + MOD(n * 43, 8999), 4, '0')
    ) AS telefone,
    FLOOR((n - 1) * 29 / 18) + 1 AS dias_desde_parto,
    CASE
        WHEN MOD(n, 11) = 0 THEN 'Alto'
        WHEN MOD(n, 3) = 0 THEN 'Médio'
        ELSE 'Baixo'
    END AS risco_acompanhamento
FROM tmp_demo_numeros
WHERE n <= 19;

INSERT INTO pacientes_pos_parto_demo (
    codigo_demo,
    nome,
    idade,
    telefone,
    data_parto,
    risco_acompanhamento,
    observacoes
)
SELECT
    amostra.codigo_mae,
    amostra.nome,
    amostra.idade,
    amostra.telefone,
    DATE_SUB(CURDATE(), INTERVAL amostra.dias_desde_parto DAY),
    amostra.risco_acompanhamento,
    CONCAT(
        '[', amostra.codigo_mae,
        '] Mãe fictícia no primeiro mês após o parto; dado de demonstração. ',
        'Confirmar necessidades e rede de apoio diretamente com a família e a equipe.'
    )
FROM tmp_demo_posparto AS amostra
WHERE NOT EXISTS (
    SELECT 1
    FROM pacientes_pos_parto_demo AS existente
    WHERE existente.codigo_demo = amostra.codigo_mae
);

INSERT INTO bebes_demo (
    codigo_demo,
    id_mae,
    nome_referencia,
    data_nascimento,
    sexo,
    peso_nascimento_kg,
    semanas_gestacao_nascimento,
    alimentacao_declarada,
    observacoes
)
SELECT
    amostra.codigo_bebe,
    mae.id_mae,
    CONCAT('Bebê de ', amostra.nome),
    DATE_SUB(CURDATE(), INTERVAL amostra.dias_desde_parto DAY),
    CASE
        WHEN MOD(amostra.n, 3) = 0 THEN 'Não informado'
        WHEN MOD(amostra.n, 2) = 0 THEN 'Feminino'
        ELSE 'Masculino'
    END,
    ROUND(2.45 + MOD(amostra.n * 19, 150) / 100, 2),
    36 + MOD(amostra.n * 7, 6),
    CASE MOD(amostra.n, 3)
        WHEN 0 THEN 'Registro fictício — confirmar com a família'
        WHEN 1 THEN 'Registro fictício — aleitamento declarado'
        ELSE 'Registro fictício — alimentação acompanhada pela equipe'
    END,
    CONCAT(
        amostra.codigo_bebe,
        ': dados sintéticos; acompanhar consultas conforme calendário local.'
    )
FROM tmp_demo_posparto AS amostra
JOIN pacientes_pos_parto_demo AS mae
    ON mae.codigo_demo = amostra.codigo_mae
WHERE NOT EXISTS (
    SELECT 1
    FROM bebes_demo AS existente
    WHERE existente.codigo_demo = amostra.codigo_bebe
);

INSERT INTO alertas_neonatais_demo (
    codigo_demo,
    id_bebe,
    titulo,
    descricao,
    prioridade,
    criado_em,
    resolvido
)
SELECT
    CONCAT('DEMO-ALERTA-', amostra.codigo_bebe),
    bebe.id_bebe,
    'Lembrete de acompanhamento de rotina',
    'Lembrete sintético: confirmar com a família e a equipe se o acompanhamento de rotina foi organizado. Não indica problema de saúde.',
    'Baixa',
    CURDATE(),
    0
FROM tmp_demo_posparto AS amostra
JOIN bebes_demo AS bebe
    ON bebe.codigo_demo = amostra.codigo_bebe
WHERE NOT EXISTS (
    SELECT 1
    FROM alertas_neonatais_demo AS existente
    WHERE existente.codigo_demo = CONCAT('DEMO-ALERTA-', amostra.codigo_bebe)
);

INSERT IGNORE INTO conteudos_educativos_demo (
    codigo_conteudo,
    publico,
    trimestre_alvo,
    risco_alvo,
    dias_min,
    dias_max,
    titulo,
    orientacao,
    fonte
) VALUES
('PRE-T1-BAIXO', 'Gestação', 1, 'Baixo', NULL, NULL,
 'Primeiro trimestre: organize o pré-natal',
 'Leve suas dúvidas e a lista de medicamentos e suplementos à consulta. Combine com a equipe os próximos passos; não inicie nem suspenda medicamentos por conta própria.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T1-MEDIO', 'Gestação', 1, 'Médio', NULL, NULL,
 'Primeiro trimestre: plano individual de acompanhamento',
 'Converse com a equipe sobre o plano individual, as consultas e os exames indicados para você. Anote dúvidas e procure sua unidade se não souber como seguir o plano.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T1-ALTO', 'Gestação', 1, 'Alto', NULL, NULL,
 'Primeiro trimestre: alinhe o acompanhamento com a equipe',
 'Confirme com o profissional responsável como será seu acompanhamento e quem procurar em caso de dúvida. A classificação demonstrativa não é diagnóstico.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T2-BAIXO', 'Gestação', 2, 'Baixo', NULL, NULL,
 'Segundo trimestre: prepare suas consultas',
 'Registre dúvidas, sintomas e medicamentos para conversar na consulta. Confirme com a equipe o calendário de exames e vacinas indicado para sua situação.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T2-MEDIO', 'Gestação', 2, 'Médio', NULL, NULL,
 'Segundo trimestre: acompanhe seu plano individual',
 'Use o plano combinado com a equipe para organizar consultas e exames. Se alguma orientação não estiver clara ou acessível, converse com sua unidade de referência.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T2-ALTO', 'Gestação', 2, 'Alto', NULL, NULL,
 'Segundo trimestre: mantenha contato com a equipe responsável',
 'Confirme as datas e o local dos atendimentos definidos pela equipe. Não altere tratamentos com base neste registro demonstrativo; leve dúvidas ao profissional responsável.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T3-BAIXO', 'Gestação', 3, 'Baixo', NULL, NULL,
 'Terceiro trimestre: planeje o nascimento',
 'Converse sobre plano de parto, maternidade de referência, transporte e pessoa acompanhante. Peça à equipe que explique quando e onde procurar atendimento.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T3-MEDIO', 'Gestação', 3, 'Médio', NULL, NULL,
 'Terceiro trimestre: revise o plano com sua equipe',
 'Revise com a equipe as consultas previstas, a maternidade de referência e o plano de chegada ao serviço. Confirme contatos e leve seus registros às consultas.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PRE-T3-ALTO', 'Gestação', 3, 'Alto', NULL, NULL,
 'Terceiro trimestre: confirme a rede de atendimento',
 'Confirme com o profissional responsável onde será o acompanhamento e qual serviço procurar. Em situação de emergência, procure atendimento de urgência; este conteúdo não substitui avaliação.',
 'Ministério da Saúde — Caderneta da Gestante'),
('PUER-0-7', 'Pós-parto', NULL, 'Todos', 0, 7,
 'Pós-parto: organize apoio e retorno',
 'Combine apoio para o descanso e os cuidados cotidianos. Confirme com a maternidade ou unidade de saúde como organizar o retorno pós-parto e onde tirar dúvidas.',
 'Ministério da Saúde — Atenção à Saúde da Mulher'),
('PUER-8-14', 'Pós-parto', NULL, 'Todos', 8, 14,
 'Pós-parto: acolha sua recuperação',
 'Compartilhe com a equipe como está se sentindo física e emocionalmente. Peça apoio se estiver sobrecarregada; dúvidas ou sofrimento merecem acolhimento profissional.',
 'Ministério da Saúde — Atenção à Saúde da Mulher'),
('PUER-15-30', 'Pós-parto', NULL, 'Todos', 15, 30,
 'Pós-parto: mantenha a rede de cuidado',
 'Confirme os acompanhamentos da mãe e do bebê com a unidade de referência. Procure apoio da equipe para dúvidas sobre recuperação, amamentação ou bem-estar emocional.',
 'Ministério da Saúde — Atenção à Saúde da Mulher'),
('BEBE-0-7', 'Bebê', NULL, NULL, 0, 7,
 'Recém-nascido: sono seguro',
 'Para o sono, coloque o bebê de barriga para cima, em superfície firme e livre de objetos soltos. Converse com a equipe sobre cuidados seguros e sobre dúvidas específicas.',
 'Ministério da Saúde — Caderneta da Criança'),
('BEBE-8-14', 'Bebê', NULL, NULL, 8, 14,
 'Recém-nascido: alimentação e apoio',
 'Procure a equipe de saúde para apoio à alimentação do bebê e para esclarecer dificuldades. Evite oferecer produtos ou medicamentos sem orientação profissional.',
 'Ministério da Saúde — Caderneta da Criança; Rede Brasileira de Bancos de Leite Humano'),
('BEBE-15-30', 'Bebê', NULL, NULL, 15, 30,
 'Recém-nascido: organize o acompanhamento',
 'Confirme com a unidade de saúde as consultas e cuidados preventivos previstos para o bebê. Leve a caderneta e registre suas dúvidas para conversar com a equipe.',
 'Ministério da Saúde — Caderneta da Criança');

INSERT IGNORE INTO recursos_organizacoes_demo (
    codigo_recurso,
    organizacao,
    publico,
    finalidade,
    contato,
    fonte
) VALUES
('REDE-UBS', 'UBS / Equipe de Saúde da Família do território', 'Todos',
 'Referência local para organizar pré-natal, cuidado pós-parto, vacinação e acompanhamento infantil.',
 'Confirmar endereço, telefone e horário diretamente com a Secretaria Municipal de Saúde.',
 'Ministério da Saúde — Atenção Primária à Saúde'),
('REDE-MATERNIDADE', 'Maternidade de referência do município', 'Gestação',
 'Confirmar previamente fluxo de atendimento, localização e documentos necessários com a equipe de pré-natal.',
 'Serviço e contato dependem da rede municipal; confirmar com a UBS.',
 'Ministério da Saúde — Rede de Atenção Materna e Infantil'),
('REDE-DISQUE-136', 'Disque Saúde 136 — Ministério da Saúde', 'Todos',
 'Canal público de informações e orientações gerais sobre serviços e saúde.',
 'Telefone 136; confirme horários e escopo do serviço em fonte oficial.',
 'Ministério da Saúde — gov.br/saude'),
('REDE-SAMU-192', 'SAMU 192', 'Todos',
 'Atendimento móvel de urgência em situações que necessitam resposta emergencial.',
 'Telefone 192; usar em emergência. Confirmar disponibilidade regional.',
 'Ministério da Saúde — SAMU 192'),
('REDE-BANCO-LEITE', 'Rede Brasileira de Bancos de Leite Humano — Fiocruz', 'Pós-parto',
 'Localizar serviço de apoio à amamentação e banco de leite na região.',
 'Consultar a unidade mais próxima e seus canais no portal oficial da Rede.',
 'Rede Brasileira de Bancos de Leite Humano — rblh.fiocruz.br'),
('REDE-CRAS', 'CRAS do município', 'Todos',
 'Buscar orientação sobre serviços socioassistenciais e apoio a famílias no território.',
 'Consultar endereço e critérios de atendimento na Secretaria Municipal de Assistência Social.',
 'Ministério do Desenvolvimento e Assistência Social — SUAS');

CREATE OR REPLACE VIEW v_orientacoes_personalizadas_demo AS
SELECT
    'Gestação' AS publico,
    g.id_gestante,
    CAST(NULL AS UNSIGNED) AS id_mae,
    CAST(NULL AS UNSIGNED) AS id_bebe,
    SUBSTRING_INDEX(SUBSTRING(g.observacoes, 2), ']', 1) AS codigo_demo,
    g.nome AS nome_referencia,
    CONCAT(
        'Trimestre ',
        CASE
            WHEN g.semanas_gestacao <= 13 THEN 1
            WHEN g.semanas_gestacao <= 27 THEN 2
            ELSE 3
        END,
        ' — risco ', g.risco
    ) AS fase,
    c.titulo,
    c.orientacao,
    c.fonte
FROM gestantes AS g
JOIN conteudos_educativos_demo AS c
    ON c.publico = 'Gestação'
   AND c.trimestre_alvo = CASE
       WHEN g.semanas_gestacao <= 13 THEN 1
       WHEN g.semanas_gestacao <= 27 THEN 2
       ELSE 3
   END
   AND c.risco_alvo = g.risco
WHERE g.observacoes LIKE '[DEMO-PRE-%'

UNION ALL

SELECT
    'Pós-parto' AS publico,
    CAST(NULL AS UNSIGNED) AS id_gestante,
    mae.id_mae,
    CAST(NULL AS UNSIGNED) AS id_bebe,
    mae.codigo_demo,
    mae.nome AS nome_referencia,
    CONCAT('Pós-parto — ', DATEDIFF(CURDATE(), mae.data_parto), ' dias') AS fase,
    c.titulo,
    c.orientacao,
    c.fonte
FROM pacientes_pos_parto_demo AS mae
JOIN conteudos_educativos_demo AS c
    ON c.publico = 'Pós-parto'
   AND DATEDIFF(CURDATE(), mae.data_parto)
       BETWEEN c.dias_min AND c.dias_max

UNION ALL

SELECT
    'Bebê' AS publico,
    CAST(NULL AS UNSIGNED) AS id_gestante,
    bebe.id_mae,
    bebe.id_bebe,
    bebe.codigo_demo,
    bebe.nome_referencia,
    CONCAT('Recém-nascido — ', DATEDIFF(CURDATE(), bebe.data_nascimento), ' dias') AS fase,
    c.titulo,
    c.orientacao,
    c.fonte
FROM bebes_demo AS bebe
JOIN conteudos_educativos_demo AS c
    ON c.publico = 'Bebê'
   AND DATEDIFF(CURDATE(), bebe.data_nascimento)
       BETWEEN c.dias_min AND c.dias_max;

CREATE OR REPLACE VIEW v_indicadores_prenatal_demo AS
SELECT
    CASE
        WHEN g.semanas_gestacao <= 13 THEN 1
        WHEN g.semanas_gestacao <= 27 THEN 2
        ELSE 3
    END AS trimestre,
    COUNT(*) AS total_gestantes,
    SUM(g.risco = 'Baixo') AS risco_baixo,
    SUM(g.risco = 'Médio') AS risco_medio,
    SUM(g.risco = 'Alto') AS risco_alto,
    ROUND(AVG(g.semanas_gestacao), 1) AS media_semanas_gestacao,
    SUM(COALESCE(alertas.abertos, 0)) AS alertas_abertos,
    SUM(COALESCE(consultas.pendentes, 0)) AS consultas_pendentes
FROM gestantes AS g
LEFT JOIN (
    SELECT id_gestante, COUNT(*) AS abertos
    FROM alertas
    WHERE resolvido = 0
    GROUP BY id_gestante
) AS alertas
    ON alertas.id_gestante = g.id_gestante
LEFT JOIN (
    SELECT id_gestante, COUNT(*) AS pendentes
    FROM consultas
    WHERE status IN ('Agendada', 'Confirmada')
    GROUP BY id_gestante
) AS consultas
    ON consultas.id_gestante = g.id_gestante
WHERE g.observacoes LIKE '[DEMO-PRE-%'
GROUP BY trimestre;

CREATE OR REPLACE VIEW v_indicadores_neonatais_demo AS
SELECT
    CASE
        WHEN DATEDIFF(CURDATE(), bebe.data_nascimento) <= 7 THEN '0-7 dias'
        WHEN DATEDIFF(CURDATE(), bebe.data_nascimento) <= 14 THEN '8-14 dias'
        ELSE '15-30 dias'
    END AS faixa_etaria,
    COUNT(*) AS total_bebes,
    ROUND(AVG(bebe.peso_nascimento_kg), 2) AS media_peso_ao_nascer_kg,
    SUM(COALESCE(alertas.abertos, 0)) AS lembretes_abertos
FROM bebes_demo AS bebe
LEFT JOIN (
    SELECT id_bebe, COUNT(*) AS abertos
    FROM alertas_neonatais_demo
    WHERE resolvido = 0
    GROUP BY id_bebe
) AS alertas
    ON alertas.id_bebe = bebe.id_bebe
WHERE bebe.codigo_demo LIKE 'DEMO-BEBE-%'
GROUP BY faixa_etaria;

DROP TEMPORARY TABLE IF EXISTS tmp_demo_posparto;
DROP TEMPORARY TABLE IF EXISTS tmp_demo_prenatal;
DROP TEMPORARY TABLE IF EXISTS tmp_demo_numeros;

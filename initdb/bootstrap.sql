CREATE DATABASE IF NOT EXISTS xpressatec;
USE xpressatec;

CREATE TABLE IF NOT EXISTS Personas (
    id_persona INT AUTO_INCREMENT,
    nombre CHAR(31) NOT NULL,
    fecha_nacimiento DATE NOT NULL,
    ruta_imagen CHAR(255),
    correo VARCHAR(100) NOT NULL UNIQUE,
    contraseña TEXT NOT NULL,
    rol ENUM('Paciente','Terapeuta','Tutor') NOT NULL,
    cedula_profesional VARCHAR(50) DEFAULT NULL,
    UUID VARCHAR(50) NOT NULL,
    PRIMARY KEY(id_persona)
);

CREATE TABLE IF NOT EXISTS Terapeutas (
    id_persona INT,
    cedula_profesional CHAR(31),
    especialidad VARCHAR (63),
    tipo_sector CHAR(2) COMMENT 'PR=privado, PU=público, AM=ambos',
    FOREIGN KEY (id_persona) REFERENCES Personas(id_persona),
    PRIMARY KEY(cedula_profesional)
);

CREATE TABLE IF NOT EXISTS r_tutor_terapeuta (
    id_tutor INT NOT NULL,
    id_terapeuta INT NOT NULL,
    match_date DATETIME DEFAULT NOW(),
    estado ENUM('Activa','Rechazado','Concluida','Espera') DEFAULT 'Espera',
    FOREIGN KEY (id_tutor) REFERENCES Personas(id_persona),
    FOREIGN KEY (id_terapeuta) REFERENCES Personas(id_persona),
    PRIMARY KEY (id_tutor, id_terapeuta)
);

CREATE TABLE IF NOT EXISTS r_tutor_paciente (
    id_tutor INT NOT NULL,
    id_paciente INT NOT NULL,
    match_date DATETIME DEFAULT NOW(),
    estado ENUM('Asignado','No asignado','Espera') DEFAULT 'Espera',
    FOREIGN KEY (id_tutor) REFERENCES Personas(id_persona),
    FOREIGN KEY (id_paciente) REFERENCES Personas(id_persona),
    PRIMARY KEY (id_tutor, id_paciente)
);

CREATE TABLE IF NOT EXISTS Agenda (
    id_cita INT AUTO_INCREMENT,
    id_paciente INT NOT NULL,
    id_terapeuta INT NOT NULL,
    cita DATETIME NOT NULL,
    estado ENUM('Pendiente','Completada','Cancelada') DEFAULT 'Pendiente',
    FOREIGN KEY (id_paciente) REFERENCES Personas(id_persona),
    FOREIGN KEY (id_terapeuta) REFERENCES Personas(id_persona),
    PRIMARY KEY(id_cita)
);

CREATE TABLE IF NOT EXISTS tarjetas (
   id_tarjeta INT AUTO_INCREMENT,
   nom_tarjeta CHAR(63),
   id_categoria INT,
   color CHAR(15),
   icono CHAR(255),
   texto VARCHAR(63),
   componente_gramatical ENUM('articulo','sustantivo','adjetivo','verbo','adverbio') DEFAULT 'articulo',
   PRIMARY KEY (id_tarjeta)
);

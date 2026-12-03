CREATE DATABASE IF NOT EXISTS pet_tutores;
USE pet_tutores;

CREATE TABLE IF NOT EXISTS tutores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    telefone VARCHAR(20),
    email VARCHAR(150)
);

CREATE TABLE IF NOT EXISTS pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    especie VARCHAR(50) NOT NULL,
    raca VARCHAR(80),
    idade INT,
    tutor_id INT NOT NULL,
    CONSTRAINT fk_pets_tutores
        FOREIGN KEY (tutor_id) REFERENCES tutores(id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

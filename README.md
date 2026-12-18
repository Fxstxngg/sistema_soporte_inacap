# Sistema de Gestión de Solicitudes de Soporte Técnico
Solución en Python con arquitectura orientada a objetos en capas y persistencia relacional en SQLite3 para centralizar solicitudes de soporte técnico, control de acceso por perfiles (Administrador / Operador) y trazabilidad de estados.

## Requisitos previos

* Python 3.10 o superior (`py --version` o `python --version`)
* `pip`

## Instalación y ejecución

1. Clonar el repositorio y entrar a la carpeta del proyecto:

   ```bash
   git clone https://github.com/Fxstxngg/sistema_soporte_inacap.git
   cd sistema_soporte_inacap

2. Instalar dependencias:

    pip install -r requirements.txt

3. Copiar la plantilla de configuración local:(Opcional, en caso de que no se cree el .env)

    copy .env.example .env

4. Inicializar la base de datos con datos ficticios de prueba (opcional, main.py también lo ejecuta al iniciar):

    python -m database.init_db
    
5. Ejecutar la aplicación:

    python main.py

6. Ejecutar las pruebas automatizadas (QA):

   ```bash
   python -m unittest discover -s tests -v


7. Usuarios ficticios de prueba

   | Perfil        | Usuario   | Contraseña |
   | ------------- | --------- | ---------- |
   | Administrador | admin1    | Admin1234! |
   | Operador      | operador1 | Oper1234!  |

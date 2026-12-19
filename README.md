## Instalación y ejecución

1. Clonar el repositorio y entrar a la carpeta del proyecto:

   ```bash
   git clone [https://github.com/Fxstxngg/sistema_soporte_inacap.git](https://github.com/Fxstxngg/sistema_soporte_inacap.git)
   cd sistema_soporte_inacap
   ```

2. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Copiar la plantilla de configuración local (opcional; si no creas `.env`, se usan los valores por defecto):

   ```bash
   copy .env.example .env
   ```

4. Inicializar la base de datos con datos ficticios de prueba (opcional, `main.py` también lo ejecuta al iniciar):

   ```bash
   python -m database.init_db
   ```

5. Ejecutar la aplicación:

   ```bash
   python main.py
   ```

6. Ejecutar las pruebas automatizadas (QA):

   ```bash
   python -m unittest discover -s tests -v
   ```

7. Usuarios ficticios de prueba:

   | Perfil        | Usuario   | Contraseña |
   | ------------- | --------- | ---------- |
   | Administrador | admin1    | Admin1234! |
   | Operador      | operador1 | Oper1234!  |

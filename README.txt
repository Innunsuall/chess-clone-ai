CHESS CLONE AI 0.6 — PREPARADO PARA PUBLICAR

Qué incluye:
- Web adaptable a celular y PC.
- Partidas contra la IA.
- Backend Flask y python-chess.
- Si Stockfish está instalado y configurado, la IA lo usa con preferencias posicionales.
- Si no está disponible, utiliza un selector posicional de respaldo.
- Perfil de estilo heurístico inspirado en lo que definimos de tus partidas; no es un modelo entrenado ni una copia exacta de tu juego.

PUBLICAR GRATIS EN RENDER:
1. Crear una cuenta en https://render.com
2. Crear un repositorio público en https://github.com y subir TODOS los archivos de esta carpeta.
3. En Render: New + > Web Service.
4. Conectar el repositorio.
5. Render detectará render.yaml. Confirmar la creación del servicio.
6. Esperar el despliegue. Render mostrará una dirección similar a https://chess-clone-ai.onrender.com.
7. Compartir esa dirección con otras personas.

IMPORTANTE:
- No está publicado todavía: el dueño de la cuenta debe crear el servicio y autorizar el despliegue.
- El plan gratuito puede dormir por inactividad y tardar en despertar.
- La versión de respaldo no tiene la fuerza de Stockfish; se puede mejorar agregando un motor al alojamiento.
- El tablero carga bibliotecas y piezas desde CDNs, por lo que necesita internet.
- No subir claves, contraseñas ni datos privados al repositorio.

EJECUTAR LOCALMENTE:
Windows: pip install -r requirements.txt
Luego: python app.py
Abrir: http://127.0.0.1:5000

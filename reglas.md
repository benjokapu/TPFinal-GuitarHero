*🎸 TP Final Guitar Hero: cómo trabajar*

*La primera vez (solo una vez)*

⁠ bash
git clone https://github.com/benjokapu/TPFinal-GuitarHero.git
cd TPFinal-GuitarHero
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
 ⁠

Después, en VS Code: ⁠ Cmd + Shift + P ⁠ → *Python: Select Interpreter* → elegir ⁠ ./venv/bin/python ⁠.

*Cada vez que arrancás a codear*

1.⁠ ⁠Entrá a la carpeta del proyecto y bajá lo último:
   ⁠ bash
   git pull
    ⁠
2.⁠ ⁠Activá el entorno (tiene que aparecer ⁠ (venv) ⁠ en la terminal):
   ⁠ bash
   source venv/bin/activate
    ⁠
3.⁠ ⁠Si alguien cambió el ⁠ requirements.txt ⁠, actualizá las librerías:
   ⁠ bash
   pip install -r requirements.txt
    ⁠

*Cuando terminás*

⁠ bash
git add .
git commit -m "qué hiciste"
git pull
git push
 ⁠

*Reglas*

•⁠  ⁠Nunca uses ⁠ git push --force ⁠.
•⁠  ⁠Si instalás una librería nueva, agregala al ⁠ requirements.txt ⁠.
•⁠  ⁠No subas la carpeta ⁠ venv ⁠ (ya está en el ⁠ .gitignore ⁠).
•⁠  ⁠Si ⁠ git pull ⁠ tira un error o un conflicto, avisá antes de hacer cualquier otra cosa.

---

El ⁠ git pull ⁠ antes del ⁠ push ⁠ sirve para traerte los cambios que hayan subido los demás mientras vos trabajabas. Así evitan el problema de las historias divergentes que te pasó hoy.
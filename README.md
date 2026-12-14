# DRS-PROJEKAT
DRS - projekat tim 8, tema: Platforma za razmenu planinarskih staza i uspona

# Pokretanje projekta
Potrebni su Python i Node.js. Backend i frontend se pokreću u dva odvojena terminala.

# Backend (Flask)

```bash
cd backend
python -m pip install --user pipenv 
python -m pip install -r requirements.txt 
python -m pipenv install
python -m pipenv run flask --app main run --debug
<!-- samo poslednja i prva linija za svako naknadno pokretanje -->
```

# Frontend (React)

```bash
cd front
npm install 
npm run dev
<!-- samo poslednja i prva linija za svako naknadno pokretanje -->
```

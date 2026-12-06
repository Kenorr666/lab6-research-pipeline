# Research pipeline: моделювання сумісного руху поверхневих і підземних вод
Навчальний приклад лабораторної №6. Класифікація сценаріїв за синтетичним індикатором похибки. Оригінальний CSV лабораторної №5 не включено; це не польові вимірювання і не чисельна гідродинамічна модель. Відтворені лише тестові F1.

## Вимоги та запуск (PowerShell, з кореня проєкту)
Для повної вправи встановіть Python 3.9, Git, Docker Desktop. Усі команди нижче виконуються в корені розпакованої папки.
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python generate_data.py
python train.py
mlflow ui --backend-store-uri ./mlruns
```
Відкрийте http://127.0.0.1:5000; порівняйте три запуски, зробіть справжній скріншот. За зайнятого порту додайте `--port 5001`.
Локальний перевірений варіант без MLflow: Python 3.13.5, `python -m pip install -r requirements-local.txt`, `python train.py --no-mlflow`.

## Git + DVC
Папка містить локальну історію Git (не GitHub). Після розпакування встановіть власне ім'я та email для майбутніх комітів. Дані спочатку включено у ZIP для зручності, у Git вони поки не відстежуються. Для переведення під DVC:
```powershell
git config user.name "ВАШЕ ІМ'Я"
git config user.email "ВАШ EMAIL"
dvc init
git add .dvc .dvcignore
git commit -m "Initialize DVC"
dvc add data/experiment_data.csv
git add data/experiment_data.csv.dvc data/.gitignore
git commit -m "Track baseline data"
mkdir ..\lab6-dvc-storage
dvc remote add -d myremote ../lab6-dvc-storage
git add .dvc/config
git commit -m "Configure local DVC remote"
dvc push
```
Вправа зміни версії: у CSV додайте один валідний сценарій; `dvc add data/experiment_data.csv`; `git diff data/experiment_data.csv.dvc`; `git add data/experiment_data.csv.dvc`; `git commit -m "Update data"`; `dvc push`; `git checkout HEAD~1 -- data/experiment_data.csv.dvc`; `dvc checkout`; `git commit -m "Restore baseline"`. Перевірте `dvc status`. Для публічного відтворення налаштуйте доступне іншим DVC-сховище замість локального, на GitHub створіть власний репозиторій та виконайте `git remote add origin <URL>` і `git push -u origin main`.

## Docker
Після відновлення базової версії даних: `docker build -t research-pipeline .`; `docker run --rm research-pipeline`; `docker image ls research-pipeline`. За потреби збереження MLflow-логів назовні: `docker run --rm -v "${PWD}/mlruns:/app/mlruns" -v "${PWD}/results:/app/results" research-pipeline`. Образ та сумісність повного набору залежностей треба перевірити на машині з Docker. Результати в іншому середовищі можуть різнитися.

## Дані та результати
Джерело: generate_data.py, seed 42; опис і одиниці у data/dictionary.md. Версія даних за SHA-256 у results/run_info.json. Метрики у results/metrics.csv, реальний вивід локального запуску в results/terminal_log.txt. Тестовий поділ 80/20, stratify, seed 42; F1 weighted. Час навчання залежить від обладнання. Код MIT, синтетичні дані: запропонована CC0; підтвердити авторство перед публікацією. MLflow UI, DVC і Docker у середовищі підготовки не виконані.

## Контакти
ПІБ та email: заповнити перед публікацією.

## Середовище локальної перевірки
Python 3.13.5; NumPy 2.3.5; pandas 2.2.3; scikit-learn 1.8.0; Linux x86_64. Час виміряно тільки для model.fit(). Повторено той самий поділ; це перевірка repeatability, не статистична оцінка на різних seed.

## Автоматизований сценарій для Windows
Файл `finish_lab6.ps1` підготовлено для чистої розпакованої копії. Перед запуском встановіть Git, Python 3.9 і Docker Desktop; запустіть Docker Desktop, задайте власні Git name/email. У PowerShell виконайте `powershell -ExecutionPolicy Bypass -File .\finish_lab6.ps1`. Якщо Docker поки недоступний, додайте `-SkipDocker`. Сценарій не перевірено у Windows: він зупиняється при помилці, а не імітує успіх. Він не публікує нічого в GitHub. Виконайте ручні кроки з README для публікації й доступного DVC remote. Справжні знімки термінала локальної перевірки містяться в `evidence/`; вони не є знімками MLflow UI.
